# Excel Takim Hesaplama (Windows + macOS)

Kullaniciya verilecek paket yapisi:

```text
paket/
	bireysel/
	takim/
	excel_isleyici.exe   (Windows)
```

macOS icin ayni yapi kullanilir, sadece calistirilabilir dosya uzantisizdir:

```text
paket/
	bireysel/
	takim/
	excel_isleyici       (macOS)
```

Uygulama calisinca:
1. `bireysel/` klasorundeki Excel dosyalarini okur
2. Terminale C/F/O/P/Q gorunumu ve takim toplamlari yazar
3. `takim/` klasorune cikti dosyalarini olusturur

## Temel Kurulum (Gelistirme)

### Windows (PowerShell)

```powershell
cd c:\Users\USER\Desktop\okullararasi
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### macOS (Terminal)

```bash
cd /path/to/okullararasi
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Kullanici Tarafi (Tek Tik)

1. Bireysel Excel dosyalarini `bireysel/` klasorune koy.
2. Uygulamayi calistir (`excel_isleyici.exe` veya `excel_isleyici`).
3. Sonuclar `takim/` klasorunde olusur:
	- `okundu_yazildi_...xlsx`
	- `takim_toplamlari.xlsx`

## Paketleme (Standalone uygulama)

Tek bir dosya ile calisan uygulama icin `PyInstaller` kullanilir.

Onemli: Tek dosya ile iki isletim sistemi ayni anda desteklenmez.
Windows icin `.exe`, macOS icin ayri binary build alinmalidir.

### Windows build

```powershell
cd c:\Users\USER\Desktop\okullararasi
.\build_windows.ps1
```

Cikti:
- `package_windows\bireysel\`
- `package_windows\takim\`
- `package_windows\excel_isleyici.exe`

### macOS build

```bash
cd /path/to/okullararasi
chmod +x ./build_macos.sh
./build_macos.sh
```

Cikti:
- `./package_macos/bireysel/`
- `./package_macos/takim/`
- `./package_macos/excel_isleyici`

