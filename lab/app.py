#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
app.py — Ứng dụng lab mô phỏng "Elgg For SEED Labs" có LỖ HỔNG CỐ Ý.

⚠️  CHỈ DÙNG CHO HỌC TẬP — CHẠY TRÊN LOCALHOST VỚI TÀI KHOẢN GIẢ LẬP.
    Ứng dụng này cố tình KHÔNG mã hoá output của trường "Brief description"
    và "About me" để minh hoạ Stored XSS. Tuyệt đối không triển khai công khai,
    không dùng để tấn công hệ thống thật.

Chức năng mô phỏng (rút gọn theo Elgg/SEED Labs):
    - Đăng nhập / đăng xuất bằng cookie phiên.
    - Trang hồ sơ: /profile/<username> với Brief description + About me.
    - Sửa hồ sơ: /profile/<username>/edit  → POST /action/profile/edit
    - Kết bạn:    POST /action/friends/add
    - CSRF token giả lập giống Elgg: elgg.security.token.__elgg_token / __elgg_ts
    - API phục vụ demo: GET /lab/state, GET /lab/reset
    - Shortcut lab: GET /lab/login/<username>[?next=/profile/...] (chỉ để quay video)

CÁCH CHẠY:
    python3 lab/app.py                      # http://127.0.0.1:5000
    python3 lab/app.py --port 5050
    python3 lab/app.py --bind 0.0.0.0       # chỉ khi thật cần (VM cô lập)

Tài khoản demo (mật khẩu: seed):
    samy  — kẻ tấn công (guid 41)
    alice — nạn nhân     (guid 42)
    boby  — nạn nhân 2   (guid 43)
"""

import argparse
import html
import json
import re
import secrets
import sys
import threading
import time
from http import cookies
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

# ---------------------------------------------------------------------------
# Cấu hình
# ---------------------------------------------------------------------------
DEMO_PASSWORD = "seed"
SESSION_COOKIE = "ELGG_SESSION"
BRIEF_LIMIT = 250
ATTACKER_USERNAME = "samy"
ATTACKER_GUID = 41
MSV = "23001927"

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass


# ---------------------------------------------------------------------------
# Kho dữ liệu trong RAM (reset bằng /lab/reset hoặc khởi động lại)
# ---------------------------------------------------------------------------
class Store:
    def __init__(self):
        self.lock = threading.RLock()
        self.sessions = {}
        self.reset()

    def reset(self):
        with self.lock:
            self.sessions = {}
            self.users = {
                "samy": {
                    "guid": 41,
                    "username": "samy",
                    "name": "Samy",
                    "first": "Samy",
                    "last": "",
                    "brief": "",
                    "about": "I love JavaScript, DOM and creative profile pages.",
                    "friends": [],
                },
                "alice": {
                    "guid": 42,
                    "username": "alice",
                    "name": "Alice",
                    "first": "Alice",
                    "last": "",
                    "brief": "Sinh viên năm 3",
                    "about": "Xin chào, tôi là Alice.",
                    "friends": [],
                },
                "boby": {
                    "guid": 43,
                    "username": "boby",
                    "name": "Boby",
                    "first": "Boby",
                    "last": "",
                    "brief": "Fan MU",
                    "about": "Tôi thích bóng đá.",
                    "friends": [],
                },
            }

    # -- truy vấn ----------------------------------------------------------
    def get_user(self, username):
        with self.lock:
            user = self.users.get(username)
            return dict(user) if user else None

    def user_by_guid(self, guid):
        with self.lock:
            for user in self.users.values():
                if user["guid"] == guid:
                    return dict(user)
        return None

    def public_users(self):
        with self.lock:
            by_guid = {u["guid"]: u["username"] for u in self.users.values()}
            return [
                {
                    "guid": u["guid"],
                    "username": u["username"],
                    "name": u["name"],
                    "brief": u["brief"],
                    "about": u["about"],
                    "friends": [by_guid[f] for f in u["friends"] if f in by_guid],
                }
                for u in self.users.values()
            ]

    # -- phiên / CSRF ------------------------------------------------------
    def login(self, username):
        with self.lock:
            sid = secrets.token_urlsafe(16)
            self.sessions[sid] = {
                "username": username,
                "token": secrets.token_urlsafe(24),
                "ts": int(time.time()),
            }
            return sid, dict(self.sessions[sid])

    def session(self, sid):
        with self.lock:
            sess = self.sessions.get(sid)
            return dict(sess) if sess else None

    def logout(self, sid):
        with self.lock:
            self.sessions.pop(sid, None)

    # -- thao tác nghiệp vụ ------------------------------------------------
    def add_friend(self, username, friend_guid):
        with self.lock:
            me = self.users.get(username)
            target = None
            for u in self.users.values():
                if u["guid"] == friend_guid:
                    target = u
                    break
            if not me or not target or target["guid"] == me["guid"]:
                return False
            if target["guid"] not in me["friends"]:
                me["friends"].append(target["guid"])
            if me["guid"] not in target["friends"]:
                target["friends"].append(me["guid"])
            return True

    def update_profile(self, username, brief=None, about=None):
        with self.lock:
            user = self.users.get(username)
            if not user:
                return False
            if brief is not None:
                user["brief"] = brief
            if about is not None:
                user["about"] = about
            return True


STORE = Store()


# ---------------------------------------------------------------------------
# CSS + khung trang (cố gắng bám sát giao diện Elgg trong ảnh minh hoạ)
# ---------------------------------------------------------------------------
CSS = """
* { box-sizing: border-box; }
body {
  margin: 0; background: #f3f3f3; color: #333;
  font-family: "Segoe UI", Helvetica, Arial, sans-serif; font-size: 14px;
}
a { color: #2f7fad; text-decoration: none; }
a:hover { text-decoration: underline; }

.topbar { background: #2f8ab5; border-bottom: 1px solid #236f93; }
.topbar-inner {
  max-width: 1200px; margin: 0 auto; height: 52px; display: flex;
  align-items: center; gap: 22px; padding: 0 18px; color: #fff;
}
.logo { color: #fff; font-size: 20px; font-weight: 700; white-space: nowrap; }
.logo:hover { text-decoration: none; }
.topnav { display: flex; gap: 18px; }
.topnav a { color: #fff; font-size: 15px; }
.search { margin-left: auto; display: flex; align-items: center; }
.search input {
  width: 170px; padding: 7px 10px; border: 0; border-radius: 2px 0 0 2px;
  background: #3f9cc4; color: #fff; outline: none;
}
.search input::placeholder { color: #d9eef7; }
.search button {
  border: 0; background: #3f9cc4; color: #fff; padding: 6px 9px;
  border-radius: 0 2px 2px 0; cursor: pointer;
}
.mail { color: #fff; font-size: 18px; }
.account {
  position: relative; display: flex; align-items: center; gap: 8px;
  height: 52px;
}
.account-trigger {
  background: transparent; border: 0; color: #fff; font: inherit;
  cursor: pointer; display: flex; align-items: center; gap: 8px; padding: 0;
}
.account-trigger:focus-visible { outline: 2px solid #fff; outline-offset: 4px; }
.account img { width: 28px; height: 28px; border-radius: 50%; background: #fff; }
.account-menu {
  display: none; position: absolute; right: 0; top: 100%; background: #fff;
  border: 1px solid #ddd; min-width: 170px; box-shadow: 0 3px 10px rgba(0,0,0,.15);
  z-index: 50;
}
/* Mở bằng cả hover lẫn click; top:100% + account cao 52px nên không còn khe hở. */
.account:hover .account-menu,
.account.open .account-menu { display: block; }
.account-menu a { display: block; padding: 9px 12px; color: #333; }
.account-menu a:hover { background: #eef5f9; text-decoration: none; }

.page { max-width: 1200px; margin: 0 auto; padding: 22px 18px 60px; }
.profile-head { display: flex; align-items: center; gap: 16px; margin-bottom: 18px; }
.profile-head h1 { font-size: 30px; font-weight: 600; margin: 0; flex: 1; }
.btn {
  display: inline-block; background: #2f8ab5; color: #fff; border: 0;
  padding: 10px 16px; border-radius: 3px; font-size: 14px; cursor: pointer;
}
.btn:hover { background: #26779e; text-decoration: none; }
.btn.secondary { background: #6c7a86; }

.layout { display: grid; grid-template-columns: 218px 1fr; gap: 24px; align-items: start; }
.avatar-box { background: #fff; border: 1px solid #ddd; padding: 8px; }
.avatar-box img { width: 100%; display: block; }
.widget { list-style: none; margin: 10px 0 0; padding: 0; background: #fff; border: 1px solid #ddd; }
.widget li { border-bottom: 1px solid #eee; }
.widget li:last-child { border-bottom: 0; }
.widget a { display: block; padding: 12px 14px; color: #333; }
.widget a:hover { background: #f5f9fb; text-decoration: none; }

.card { background: #fff; border: 1px solid #ddd; min-height: 230px; padding: 20px 24px; }
.card-heading { color: #777; font-size: 13px; margin-bottom: 18px; }
.field-label { color: #777; font-size: 13px; margin: 18px 0 6px; }
.brief, .about { line-height: 1.55; white-space: pre-wrap; word-break: break-word; }
.brief { color: #333; }
.add-widgets { text-align: right; color: #2f7fad; margin-top: 16px; }

.form-card { background: #fff; border: 1px solid #ddd; padding: 24px; max-width: 760px; }
.form-card label { display: block; font-weight: 600; margin: 18px 0 6px; }
.form-card .hint { color: #888; font-weight: 400; }
.form-card textarea, .form-card input[type=text], .form-card input[type=password] {
  width: 100%; padding: 9px 10px; border: 1px solid #ccc; border-radius: 3px;
  font: inherit; resize: vertical;
}
.counter { color: #888; font-size: 12px; margin-top: 4px; }
.counter.over { color: #c0392b; }
.notice {
  max-width: 1200px; margin: 0 auto 14px; padding: 10px 14px; border-radius: 3px;
  background: #fff7dc; border: 1px solid #e7d48a; color: #6b5a11; font-size: 13px;
}
.notice.err { background: #fdecea; border-color: #e6b0aa; color: #a93226; }
.notice.ok { background: #eafaf1; border-color: #a9dfbf; color: #1e8449; }
.muted { color: #888; }

.user-list { display: flex; flex-direction: column; gap: 12px; }
.user-result {
  display: flex; align-items: center; gap: 16px; background: #fff;
  border: 1px solid #ddd; padding: 14px 18px;
}
.user-result img { width: 60px; height: 60px; border-radius: 50%; background: #eef3f6; }
.user-result h3 { margin: 0 0 2px; font-size: 17px; }
.user-result p { margin: 2px 0; }
.user-result .btn { margin-left: auto; white-space: nowrap; }
.search-head { display: flex; align-items: center; gap: 12px; margin-bottom: 16px; }
.search-head h1 { font-size: 26px; margin: 0; }

.login-wrap { max-width: 720px; margin: 60px auto; }
.login-card { background: #fff; border: 1px solid #ddd; padding: 28px; }
.login-card h2 { margin-top: 0; }
.users { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin: 22px 0; }
.user-card { border: 1px solid #ddd; text-align: center; padding: 14px; background: #fafafa; }
.user-card img { width: 72px; height: 72px; border-radius: 50%; }
.user-card h3 { margin: 8px 0 2px; font-size: 15px; }
.user-card p { margin: 0 0 10px; color: #888; font-size: 12px; }
.login-note { background: #eef6fb; border: 1px solid #c9dff0; padding: 10px 12px; color: #315a73; font-size: 13px; }
pre.state { background: #1e1e1e; color: #dcdcdc; padding: 16px; overflow: auto; border-radius: 4px; }
.footer { text-align: center; color: #999; font-size: 12px; margin-top: 30px; }
"""


ACCOUNT_JS = """
<script>
(function () {
  var account = document.querySelector('.account');
  var trigger = account && account.querySelector('.account-trigger');
  if (!trigger) return;
  function close() { account.classList.remove('open'); }
  trigger.addEventListener('click', function (event) {
    event.stopPropagation();
    account.classList.toggle('open');
  });
  document.addEventListener('click', function (event) {
    if (!account.contains(event.target)) close();
  });
  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape') close();
  });
})();
</script>
"""


def _nav(viewer):
    if viewer:
        account = f"""
        <div class="account">
          <button type="button" class="account-trigger" aria-haspopup="true">
            <img src="/avatar/{html.escape(viewer['username'])}.svg" alt="">
            {html.escape(viewer['name'])} <span>▾</span>
          </button>
          <div class="account-menu">
            <a href="/profile/{html.escape(viewer['username'])}">Trang cá nhân</a>
            <a href="/profile/{html.escape(viewer['username'])}/edit">Sửa hồ sơ</a>
            <a href="/lab/state">Xem trạng thái lab</a>
            <a href="/logout">Đăng xuất</a>
          </div>
        </div>"""
    else:
        account = '<div class="account"><a href="/login">Đăng nhập</a></div>'

    return f"""
    <header class="topbar">
      <div class="topbar-inner">
        <a class="logo" href="/">Elgg For SEED Labs</a>
        <nav class="topnav">
          <a href="#">Blogs</a><a href="#">Bookmarks</a><a href="#">Files</a>
          <a href="#">Groups</a><a href="/members">Members</a><a href="#">More ▾</a>
        </nav>
        <form class="search" method="get" action="/search">
          <input name="q" placeholder="Search" aria-label="Tìm người dùng">
          <button type="submit" title="Tìm kiếm">&#128269;</button>
        </form>
        <a class="mail" href="#" title="Messages">&#9993;</a>
        {account}
      </div>
    </header>"""


def page(title, body, viewer=None, elgg_js="", notice=""):
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>{CSS}</style>
{elgg_js}
</head>
<body>
{_nav(viewer)}
<div class="page">
{notice}
{body}
<div class="footer">Elgg For SEED Labs — môi trường lab cục bộ, dữ liệu giả lập.</div>
</div>
{ACCOUNT_JS}
</body>
</html>"""


# ---------------------------------------------------------------------------
# Avatar SVG (vẽ tối giản, không cần file ảnh ngoài)
# ---------------------------------------------------------------------------
def avatar_svg(username):
    palettes = {
        "alice": ("#f2c94c", "#f6d7b8", "#3b7fc4", "#1f2b6b"),
        "boby": ("#8d5a3b", "#e8b98f", "#2f8a4d", "#2b2b2b"),
        "samy": ("#2f2f2f", "#d6a580", "#b03a48", "#1b1b1b"),
    }
    hair, skin, shirt, eye = palettes.get(username, ("#555", "#e0b090", "#666", "#222"))
    initial = username[:1].upper() if username else "?"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" role="img" aria-label="{html.escape(username)}">
  <rect width="200" height="200" fill="#eef3f6"/>
  <circle cx="100" cy="92" r="78" fill="{hair}" opacity="0.18"/>
  <path d="M38 200 C40 150 68 132 100 132 C132 132 160 150 162 200 Z" fill="{shirt}"/>
  <rect x="86" y="108" width="28" height="34" rx="10" fill="{skin}"/>
  <ellipse cx="100" cy="70" rx="52" ry="54" fill="{hair}"/>
  <circle cx="100" cy="86" r="43" fill="{skin}"/>
  <path d="M57 74 C62 40 84 30 100 30 C116 30 138 40 143 74 C130 58 116 52 100 52 C84 52 70 58 57 74 Z" fill="{hair}"/>
  <circle cx="84" cy="88" r="4.2" fill="{eye}"/>
  <circle cx="116" cy="88" r="4.2" fill="{eye}"/>
  <path d="M90 106 Q100 113 110 106" stroke="#a24b45" stroke-width="3" fill="none" stroke-linecap="round"/>
  <circle cx="72" cy="101" r="6" fill="#ee9a9a" opacity="0.35"/>
  <circle cx="128" cy="101" r="6" fill="#ee9a9a" opacity="0.35"/>
  <text x="100" y="192" text-anchor="middle" font-family="Segoe UI, Arial" font-size="13" fill="#ffffff" opacity="0.85">{initial}</text>
</svg>"""


# ---------------------------------------------------------------------------
# Các khối HTML
# ---------------------------------------------------------------------------
def notice_box(message, kind=""):
    cls = "notice" + ((" " + kind) if kind else "")
    return f'<div class="{cls}">{message}</div>'


def elgg_config_script(viewer, sess):
    payload = {
        "session": {
            "user": {
                "guid": viewer["guid"],
                "username": viewer["username"],
                "name": viewer["name"],
            }
        },
        "security": {
            "token": {
                "__elgg_token": sess["token"],
                "__elgg_ts": sess["ts"],
            }
        },
        "config": {"wwwroot": "/", "site_url": "/"},
    }
    return "<script>var elgg = %s;</script>" % json.dumps(payload, ensure_ascii=False)


def render_profile(target, viewer, notice=""):
    own = target["username"] == viewer["username"]
    buttons = ""
    if own:
        buttons = f"""
        <button class="btn secondary" type="button">&#128247; Edit avatar</button>
        <a class="btn" href="/profile/{html.escape(target['username'])}/edit">&#9998; Edit profile</a>"""

    # CỐ TÌNH KHÔNG ESCAPE brief/about — đây chính là điểm tạo Stored XSS.
    body = f"""
    <div class="profile-head">
      <h1>{html.escape(target['name'])}</h1>
      {buttons}
    </div>
    <div class="layout">
      <aside>
        <div class="avatar-box">
          <img src="/avatar/{html.escape(target['username'])}.svg" alt="avatar">
        </div>
        <ul class="widget">
          <li><a href="#">Blogs</a></li>
          <li><a href="#">Bookmarks</a></li>
          <li><a href="#">Files</a></li>
          <li><a href="#">Pages</a></li>
          <li><a href="#">Wire post</a></li>
        </ul>
      </aside>
      <main>
        <div class="card">
          <div class="card-heading">Brief description</div>
          <div class="brief">{target['brief']}</div>
          <div class="field-label">About me</div>
          <div class="about">{target['about']}</div>
        </div>
        <div class="add-widgets">&#9881; Add widgets</div>
      </main>
    </div>"""
    return page(
        "%s : Elgg For SEED Labs" % target["name"],
        body,
        viewer=viewer,
        elgg_js=elgg_config_script(viewer, viewer["_session"]),
        notice=notice,
    )


def render_edit(user, sess, notice=""):
    body = f"""
    <div class="profile-head">
      <h1>Sửa hồ sơ — {html.escape(user['name'])}</h1>
      <a class="btn secondary" href="/profile/{html.escape(user['username'])}">Quay lại</a>
    </div>
    <form class="form-card" method="post" action="/action/profile/edit">
      <input type="hidden" name="__elgg_token" value="{html.escape(sess['token'])}">
      <input type="hidden" name="__elgg_ts" value="{sess['ts']}">

      <label for="briefdescription">Brief description
        <span class="hint">(tối đa {BRIEF_LIMIT} ký tự)</span></label>
      <textarea id="briefdescription" name="briefdescription" rows="4"
        maxlength="{BRIEF_LIMIT}">{html.escape(user['brief'])}</textarea>
      <div class="counter" id="counter">0/{BRIEF_LIMIT}</div>

      <label for="description">About me</label>
      <textarea id="description" name="description" rows="6">{html.escape(user['about'])}</textarea>

      <p class="muted" style="margin-top:18px">
        Ghi chú lab: nội dung hai trường này được hiển thị lại <b>nguyên văn</b>
        trên trang hồ sơ (không HTML-encode) — đây là lỗ hổng cố ý để học Stored XSS.
      </p>

      <button class="btn" type="submit">Save</button>
      <a class="btn secondary" href="/profile/{html.escape(user['username'])}">Cancel</a>
    </form>
    <script>
      (function () {{
        var t = document.getElementById('briefdescription');
        var c = document.getElementById('counter');
        function update() {{
          c.textContent = t.value.length + '/{BRIEF_LIMIT}';
          c.className = 'counter' + (t.value.length > {BRIEF_LIMIT} ? ' over' : '');
        }}
        t.addEventListener('input', update); update();
      }})();
    </script>"""
    return page(
        "Sửa hồ sơ : Elgg For SEED Labs",
        body,
        viewer=user,
        elgg_js=elgg_config_script(user, sess),
        notice=notice,
    )


def render_user_list(viewer, title, users, query="", notice=""):
    if users:
        cards = []
        for u in users:
            about = (u["about"] or "").strip()
            if len(about) > 140:
                about = about[:137] + "..."
            cards.append(f"""
            <div class="user-result">
              <img src="/avatar/{html.escape(u['username'])}.svg" alt="">
              <div>
                <h3><a href="/profile/{html.escape(u['username'])}">{html.escape(u['name'])}</a></h3>
                <p class="muted">@{html.escape(u['username'])} · guid {u['guid']}</p>
                <p>{html.escape(about)}</p>
              </div>
              <a class="btn" href="/profile/{html.escape(u['username'])}">Xem hồ sơ</a>
            </div>""")
        content = '<div class="user-list">%s</div>' % "".join(cards)
    else:
        content = notice_box(
            "Không tìm thấy người dùng nào khớp với “%s”." % html.escape(query), "err"
        )

    body = f"""
    <div class="search-head">
      <h1>{html.escape(title)}</h1>
      <a class="btn secondary" href="/members">Tất cả thành viên</a>
    </div>
    {content}
    <p class="muted" style="margin-top:16px">
      Gợi ý: có thể mở trực tiếp hồ sơ bằng URL
      <code>/profile/&lt;username&gt;</code>, ví dụ
      <a href="/profile/samy">/profile/samy</a>.
    </p>"""
    return page("%s : Elgg For SEED Labs" % title, body, viewer=viewer, notice=notice)


def render_login(notice=""):
    cards = []
    for name in ("samy", "alice", "boby"):
        u = STORE.get_user(name)
        role = "Kẻ tấn công" if name == ATTACKER_USERNAME else "Nạn nhân"
        cards.append(f"""
        <form class="user-card" method="post" action="/login">
          <img src="/avatar/{name}.svg" alt="{name}">
          <h3>{html.escape(u['name'])}</h3>
          <p>{role} · guid {u['guid']}</p>
          <input type="hidden" name="username" value="{name}">
          <input type="hidden" name="password" value="{DEMO_PASSWORD}">
          <button class="btn" type="submit">Đăng nhập</button>
        </form>""")
    body = f"""
    <div class="login-wrap">
      <div class="login-card">
        <h2>Elgg For SEED Labs</h2>
        <p class="muted">Môi trường lab cục bộ mô phỏng Stored XSS trên trường
           <b>Brief description</b>. Chọn tài khoản để vào:</p>
        <div class="users">{''.join(cards)}</div>
        <p class="login-note">Mật khẩu demo của mọi tài khoản: <b>{DEMO_PASSWORD}</b>.
           Dữ liệu chỉ nằm trong RAM và có thể đặt lại tại
           <a href="/lab/reset">/lab/reset</a>.</p>
      </div>
    </div>"""
    return page("Đăng nhập : Elgg For SEED Labs", body, viewer=None, notice=notice)


# ---------------------------------------------------------------------------
# HTTP handler
# ---------------------------------------------------------------------------
class LabHandler(BaseHTTPRequestHandler):
    server_version = "SeedLabElgg/1.0"

    # -- tiện ích ----------------------------------------------------------
    def send_html(self, code, body, extra_headers=None):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        for key, value in extra_headers or []:
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, code, obj):
        data = json.dumps(obj, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def send_svg(self, svg):
        data = svg.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "image/svg+xml; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def redirect(self, location, extra_headers=None):
        self.send_response(302)
        self.send_header("Location", location)
        for key, value in extra_headers or []:
            self.send_header(key, value)
        self.end_headers()

    def read_form(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        raw = self.rfile.read(length).decode("utf-8", "replace") if length else ""
        parsed = parse_qs(raw, keep_blank_values=True)
        return {k: v[0] for k, v in parsed.items()}

    def current_session(self):
        raw = self.headers.get("Cookie", "")
        jar = cookies.SimpleCookie(raw)
        morsel = jar.get(SESSION_COOKIE)
        if not morsel:
            return None, None
        sess = STORE.session(morsel.value)
        return morsel.value, sess

    def current_viewer(self):
        sid, sess = self.current_session()
        if not sess:
            return None, None, None
        user = STORE.get_user(sess["username"])
        if not user:
            return sid, None, sess
        user["_session"] = sess
        return sid, user, sess

    def require_viewer(self):
        sid, viewer, sess = self.current_viewer()
        if not viewer:
            self.redirect("/login")
            return None, None, None
        return sid, viewer, sess

    def log_message(self, fmt, *args):
        sys.stdout.write("[lab] %s - %s\n" % (self.address_string(), fmt % args))
        sys.stdout.flush()

    # -- GET ---------------------------------------------------------------
    def do_GET(self):
        path = urlparse(self.path).path

        if path == "/healthz":
            return self.send_json(200, {"ok": True})

        if path == "/login":
            _, viewer, _ = self.current_viewer()
            if viewer:
                return self.redirect("/profile/" + viewer["username"])
            return self.send_html(200, render_login())

        if path == "/logout":
            sid, _ = self.current_session()
            if sid:
                STORE.logout(sid)
            return self.redirect(
                "/login",
                extra_headers=[
                    (
                        "Set-Cookie",
                        "%s=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax"
                        % SESSION_COOKIE,
                    )
                ],
            )

        if path == "/lab/state":
            return self.send_json(200, {"msv": MSV, "users": STORE.public_users()})

        if path == "/lab/reset":
            STORE.reset()
            return self.redirect("/login")

        # Shortcut tiện cho việc quay video/kiểm thử: đăng nhập nhanh 1 tài khoản
        # giả lập trong lab. KHÔNG dùng cơ chế này ngoài môi trường học tập.
        m = re.fullmatch(r"/lab/login/([A-Za-z0-9_.-]+)", path)
        if m and STORE.get_user(m.group(1)):
            username = m.group(1)
            sid, _sess = STORE.login(username)
            query = parse_qs(urlparse(self.path).query)
            nxt = query.get("next", ["/profile/" + username])[0]
            if not nxt.startswith("/") or nxt.startswith("//"):
                nxt = "/profile/" + username
            return self.redirect(
                nxt,
                extra_headers=[
                    (
                        "Set-Cookie",
                        "%s=%s; Path=/; HttpOnly; SameSite=Lax" % (SESSION_COOKIE, sid),
                    )
                ],
            )

        if path in ("/search", "/members"):
            _, viewer, _ = self.require_viewer()
            if not viewer:
                return
            users = STORE.public_users()
            if path == "/search":
                query = parse_qs(urlparse(self.path).query).get("q", [""])[0].strip()
                if query:
                    needle = query.lower()
                    users = [
                        u
                        for u in users
                        if needle in u["username"].lower()
                        or needle in u["name"].lower()
                        or needle in (u["about"] or "").lower()
                    ]
                title = "Tìm kiếm: %s" % query if query else "Tìm kiếm thành viên"
            else:
                query = ""
                title = "Members"
            return self.send_html(200, render_user_list(viewer, title, users, query))

        m = re.fullmatch(r"/avatar/([A-Za-z0-9_.-]+)\.svg", path)
        if m:
            return self.send_svg(avatar_svg(m.group(1)))

        m = re.fullmatch(r"/profile/([A-Za-z0-9_.-]+)/edit", path)
        if m:
            _, viewer, sess = self.require_viewer()
            if not viewer:
                return
            if m.group(1) != viewer["username"]:
                return self.send_html(
                    403,
                    page(
                        "403",
                        notice_box("Chỉ được sửa hồ sơ của chính mình.", "err"),
                        viewer=viewer,
                    ),
                )
            return self.send_html(200, render_edit(viewer, sess))

        m = re.fullmatch(r"/profile/([A-Za-z0-9_.-]+)", path)
        if m:
            sid, viewer, sess = self.require_viewer()
            if not viewer:
                return
            target = STORE.get_user(m.group(1))
            if not target:
                return self.send_html(
                    404,
                    page(
                        "404",
                        notice_box("Không tìm thấy người dùng.", "err"),
                        viewer=viewer,
                    ),
                )
            return self.send_html(200, render_profile(target, viewer))

        if path == "/":
            _, viewer, _ = self.current_viewer()
            if viewer:
                return self.redirect("/profile/" + viewer["username"])
            return self.redirect("/login")

        self.send_html(404, page("404", notice_box("Không tìm thấy trang.", "err")))

    # -- POST --------------------------------------------------------------
    def do_POST(self):
        path = urlparse(self.path).path
        form = self.read_form()

        if path == "/login":
            username = form.get("username", "")
            password = form.get("password", "")
            user = STORE.get_user(username)
            if not user or password != DEMO_PASSWORD:
                return self.send_html(
                    401,
                    render_login(
                        notice=notice_box("Sai tài khoản hoặc mật khẩu demo.", "err")
                    ),
                )
            sid, _sess = STORE.login(username)
            return self.redirect(
                "/profile/" + username,
                extra_headers=[
                    (
                        "Set-Cookie",
                        "%s=%s; Path=/; HttpOnly; SameSite=Lax" % (SESSION_COOKIE, sid),
                    )
                ],
            )

        sid, viewer, sess = self.require_viewer()
        if not viewer:
            return

        # CSRF: ứng dụng thật (Elgg) yêu cầu token + timestamp.
        if form.get("__elgg_token") != sess["token"]:
            return self.send_html(
                403,
                page(
                    "403 CSRF",
                    notice_box(
                        "CSRF token sai hoặc thiếu. (Worm phải đọc token từ trang.)",
                        "err",
                    ),
                    viewer=viewer,
                ),
            )

        if path == "/action/friends/add":
            try:
                friend_guid = int(form.get("friend", "0"))
            except ValueError:
                friend_guid = 0
            ok = STORE.add_friend(viewer["username"], friend_guid)
            if not ok:
                return self.send_html(
                    400,
                    page(
                        "400",
                        notice_box("Không thể kết bạn (guid không hợp lệ).", "err"),
                        viewer=viewer,
                    ),
                )
            return self.send_html(
                200,
                page(
                    "Đã kết bạn",
                    notice_box("Đã gửi lời mời kết bạn (mô phỏng).", "ok"),
                    viewer=viewer,
                ),
            )

        if path == "/action/profile/edit":
            brief = form.get("briefdescription", "")
            about = form.get("description", "")
            if len(brief) > BRIEF_LIMIT:
                return self.send_html(
                    413,
                    page(
                        "Quá dài",
                        notice_box(
                            "Brief description vượt quá %d ký tự (nhận %d)."
                            % (BRIEF_LIMIT, len(brief)),
                            "err",
                        ),
                        viewer=viewer,
                    ),
                )
            STORE.update_profile(viewer["username"], brief=brief, about=about)
            return self.redirect("/profile/" + viewer["username"])

        self.send_html(
            404, page("404", notice_box("Không tìm thấy action.", "err"), viewer=viewer)
        )


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Elgg-like lab có lỗ hổng Stored XSS (localhost only)."
    )
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--bind", default="127.0.0.1")
    args = parser.parse_args(argv)

    httpd = ThreadingHTTPServer((args.bind, args.port), LabHandler)
    host = "localhost" if args.bind in ("0.0.0.0", "127.0.0.1") else args.bind
    print("=" * 72)
    print("  SEED-LIKE ELGG LAB — Stored XSS qua Brief description")
    print("  Địa chỉ:  http://%s:%d/" % (host, args.port))
    print("  Tài khoản: samy / alice / boby   (mật khẩu: %s)" % DEMO_PASSWORD)
    print("  MSV trong About me: %s" % MSV)
    print("  Đặt lại dữ liệu: http://%s:%d/lab/reset" % (host, args.port))
    print("  ⚠ Chỉ dùng cho học tập trên localhost với tài khoản giả lập.")
    print("=" * 72)
    sys.stdout.flush()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[lab] Đã dừng ứng dụng.")
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
