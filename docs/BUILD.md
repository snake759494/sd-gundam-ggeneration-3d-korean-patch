# 재빌드

## 준비물

- Python 3.11 이상, `pip install pillow numpy numba scipy`
- Git for Windows의 bash
- [3dstool](https://github.com/dnasdw/3dstool)의 `3dstool.exe` (`tools/3dstool/`에 둡니다)
- 오프닝 자막을 다시 만들 때: MOFLEX(Mobiclip)를 지원하는 FFmpeg (`tools/mobipeg/`)
- 원본 일본판 `.3ds`. MD5가 README 표의 값이어야 합니다.
- 글꼴(`docs/FONT_CREDITS.md`)

## 폴더 배치

```
상위 폴더/
  SD Gundam G Generation 3D (Japan).3ds
  NanumSquareNeo-*.ttf, SeoulHangang*.ttf
  저장소/
  _work/
    scripts/ (= tools/py)
    tr/      (= text)
```

`make_rom.sh`·`launch.sh` 안의 절대 경로는 자기 환경에 맞게 고칩니다.

## 순서 (`_work`에서, `PYTHONUTF8=1`)

```bash
mkdir -p scripts tr _view && cp ../저장소/tools/py/* scripts/ && cp ../저장소/text/*.txt tr/
T=tools/3dstool/3dstool.exe
# 1) 원본 풀기
$T -xvt07f cci p0.cxi p7.cfa "../SD Gundam G Generation 3D (Japan).3ds" --header ncsdheader.bin
$T -xvtf cxi p0.cxi --header ncchheader.bin --exh exh.bin --plain plain.bin --exefs exefs.bin --romfs romfs.bin
$T -xvtf romfs romfs.bin --romfs-dir romfs
$T -xvtfu exefs exefs.bin --exefs-dir exefs --header exefsheader.bin
# 2) 일본어 대조표와 사전
python scripts/ext.py && python scripts/dumptex.py
python scripts/names.py
python scripts/restore_dict.py ../저장소/text/dict
python scripts/chunks.py
python scripts/credit.py
# 3) 빌드
python scripts/movie.py 15 0      # 오프닝 자막
python scripts/imgbuild.py        # 그림 글자
bash scripts/make_rom.sh          # → ../SD Gundam G Generation 3D (Korean).3ds
```

튜토리얼 속 예시 화면은 한글판을 캡처한 `cap/*.png`를 씁니다. 이 그림은 저장소에 없으므로, 처음에는 빈 폴더 대신 자기 캡처(획득 화면, 레벨 업, 미션 목록 등)를 넣거나 `spec4.py`의 해당 항목을 빼고 빌드합니다.

## 배포 파일 만들기

```bash
xdelta3 -e -0 -S none -s "SD Gundam G Generation 3D (Japan).3ds" "SD Gundam G Generation 3D (Korean).3ds" SDGundam_GGeneration3D_3DS_KO_v1.0.xdelta
```
