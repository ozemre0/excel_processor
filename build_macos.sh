#!/usr/bin/env bash
set -euo pipefail

if [ ! -x ".venv/bin/python" ]; then
  echo "Once .venv olusturun ve bagimliliklari kurun."
  exit 1
fi

.venv/bin/python -m pip install -r requirements-build.txt
.venv/bin/python -m PyInstaller --onefile --name excel_isleyici ./excel_isleyici.py

package_dir="./package_macos"
mkdir -p "$package_dir/bireysel" "$package_dir/takim"
cp ./dist/excel_isleyici "$package_dir/excel_isleyici"
chmod +x "$package_dir/excel_isleyici"

echo "Build tamamlandi."
echo "Paket klasoru: $package_dir"
echo "Icerik: bireysel/, takim/, excel_isleyici"
