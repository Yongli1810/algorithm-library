$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
py -3.12 -m venv .venv
if ($LASTEXITCODE -ne 0) { throw 'Install Python 3.12 x64 first.' }
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
& .\.venv\Scripts\python.exe bootstrap.py
if ($LASTEXITCODE -ne 0) { throw 'Environment check failed.' }
& .\.venv\Scripts\python.exe verify_package.py
if ($LASTEXITCODE -ne 0) { throw 'Package integrity check failed.' }
