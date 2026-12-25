# 启动 Django 开发服务器（127.0.0.1:8000）
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$backend = Join-Path $root 'backend'
$python = Join-Path $backend '.venv\Scripts\python.exe'

if (-not (Test-Path $python)) {
  Write-Host '未找到虚拟环境，请先执行: pnpm setup:backend' -ForegroundColor Yellow
  exit 1
}

& $python (Join-Path $backend 'manage.py') runserver 127.0.0.1:8000
