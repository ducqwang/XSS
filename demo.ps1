<#
.SYNOPSIS
    demo.ps1 — PowerShell Script chạy chương trình Thực nghiệm Demo XSS Worm

.DESCRIPTION
    Script thực thi demo toàn diện 5 bước cho bài tập giữa kỳ An toàn máy tính:
    1. Kiểm tra môi trường & ranh giới an toàn
    2. Bypass giới hạn 250 ký tự (payload 47 ký tự)
    3. Khởi chạy HTTP Server exploit.py & chặn Path Traversal
    4. Mô phỏng 3 hành vi XSS Worm (node webroot/w.js)
    5. Kiểm thử tự động toàn diện 12/12 PASS (tests/run_all.py)

.EXAMPLE
    .\demo.ps1
    .\demo.ps1 -Auto
    .\demo.ps1 -Auto -Delay 2
    .\demo.ps1 -Step 2
    .\demo.ps1 -SaveLog
#>

[CmdletBinding()]
param(
    [switch]$Auto,
    [double]$Delay = 2.5,
    [ValidateSet(1, 2, 3, 4, 5)]
    [int]$Step = 0,
    [switch]$NoColor,
    [switch]$SaveLog
)

$ErrorActionPreference = "Stop"

# Ép mã hóa UTF-8 cho console
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -Path $scriptDir

$argsList = @("demo.py")

if ($Auto) {
    $argsList += "--auto"
    $argsList += "--delay"
    $argsList += "$Delay"
}

if ($Step -gt 0) {
    $argsList += "--step"
    $argsList += "$Step"
}

if ($NoColor) {
    $argsList += "--no-color"
}

if ($SaveLog) {
    $argsList += "--save-log"
}

Write-Host "🚀 Đang khởi chạy chương trình thực nghiệm Demo..." -ForegroundColor Cyan
python @argsList
exit $LASTEXITCODE
