# mvx.sh 시트이름 동작... : pl.sh 와 같되 버튼마다 자동 대기
o=$1; shift; a=(); for c in "$@"; do a+=("$c"); case $c in A|B|X|Y|SELECT|START) a+=(w1.6);; '!'|w*|save*|load*) ;; *) a+=(w0.5);; esac; done
bash scripts/pl.sh $o "${a[@]}"
