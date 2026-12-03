cd "D:/3ds/sd건담_g제네레이션_3d/_work"
ROM="$(cygpath -w "${1:-../SD Gundam G Generation 3D (Japan).3ds}")"
powershell -NoProfile -Command "Start-Process -WindowStyle Minimized -FilePath 'tools\azahar\azahar-windows-msvc-2127.0.1\azahar.exe' -ArgumentList '\"$ROM\"'"
sleep 8
python -c "import ctypes,sys;sys.path.insert(0,'scripts');import emu;ctypes.windll.user32.ShowWindow(emu.find_main(),4)"
