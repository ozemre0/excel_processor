$ErrorActionPreference = "Stop"

if (!(Test-Path ".venv\Scripts\python.exe")) {
    Write-Error "Once .venv olusturun ve bagimliliklari kurun."
}

& ".venv\Scripts\python.exe" -m pip install -r .\requirements-build.txt
& ".venv\Scripts\python.exe" -m PyInstaller --onefile --name excel_isleyici .\excel_isleyici.py

$packageDir = ".\package_windows"
New-Item -ItemType Directory -Path $packageDir -Force | Out-Null
New-Item -ItemType Directory -Path "$packageDir\bireysel" -Force | Out-Null
New-Item -ItemType Directory -Path "$packageDir\takim" -Force | Out-Null
Copy-Item ".\dist\excel_isleyici.exe" "$packageDir\excel_isleyici.exe" -Force

Write-Host "Build tamamlandi."
Write-Host "Paket klasoru: $packageDir"
Write-Host "Icerik: bireysel/, takim/, excel_isleyici.exe"
