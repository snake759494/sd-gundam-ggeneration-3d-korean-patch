#!/bin/bash
set -e -o pipefail
cd "D:/3ds/sd건담_g제네레이션_3d/_work"
export PYTHONUTF8=1
T=tools/3dstool/3dstool.exe
OUTROM="../SD Gundam G Generation 3D (Korean).3ds"
python -W ignore scripts/build.py
rm -rf _rb; mkdir -p _rb/romfs _rb/exefs
cp opening_kr.moflex _rb/romfs/3DS_Convert.moflex; cp romfs/date.txt _rb/romfs/
python -W ignore -c "import sys,pickle;sys.path.insert(0,'scripts');import mkcpk;mkcpk.patch(pickle.load(open('changes.pkl','rb')),'_rb/romfs/data.cpk')"
cp exefs/* _rb/exefs/; cp exefs_code_kr.bin _rb/exefs/code.bin
[ -d exefs_kr ] && cp exefs_kr/* _rb/exefs/
$T -cvtf${Z-z} exefs _rb/exefs.bin --exefs-dir _rb/exefs --header exefsheader.bin >/dev/null
$T -cvtf romfs _rb/romfs.bin --romfs-dir _rb/romfs >/dev/null
rm -f _rb/romfs/data.cpk
$T -cvtf cxi _rb/p0.cxi --not-encrypt --header ncchheader.bin --exh exh.bin --plain plain.bin --exefs _rb/exefs.bin --romfs _rb/romfs.bin >/dev/null
rm -f _rb/romfs.bin
$T -cvt07f cci _rb/p0.cxi p7.cfa "$OUTROM" --header ncsdheader.bin >/dev/null
rm -rf _rb
ls -la "$OUTROM"
