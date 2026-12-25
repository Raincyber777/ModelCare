# 创建后端虚拟环境并安装依赖（Windows PowerShell）
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$backend = Join-Path $root 'backend'
$venv = Join-Path $backend '.venv'

if (-not (Test-Path $venv)) {
  Write-Host '→ 创建虚拟环境 backend/.venv'
  python -m venv $venv
}

$python = Join-Path $venv 'Scripts\python.exe'
Write-Host '→ 安装后端依赖'
& $python -m pip install --upgrade pip | Out-Null
& $python -m pip install -r (Join-Path $backend 'requirements.txt')

Write-Host '→ 执行数据库迁移'
& $python (Join-Path $backend 'manage.py') migrate

Write-Host '→ 写入演示数据'
& $python (Join-Path $backend 'manage.py') seed_demo

Write-Host '✓ 后端初始化完成，可运行 pnpm dev:backend'
