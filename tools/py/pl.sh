# pl.sh 출력이름 동작... : 동작 중 '!' 마다 화면 저장, 끝에 시트
cd "/d/3ds/sd건담_g제네레이션_3d/_work"; export PYTHONUTF8=1
o=$1; shift; n=0; a=(); L=()
for c in "$@"; do if [ "$c" = "!" ]; then k=q$n; a+=("s:$k"); L+=($k); n=$((n+1)); else a+=("$c"); fi; done
python scripts/rp.py "${a[@]}"; python scripts/sheet.py $o "${L[@]}"
