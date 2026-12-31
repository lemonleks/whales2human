set -eu
d=$1
d=$(realpath "$d")
python3 -I find.py "$d/retag.csv" "$d/dialogues.csv" > found
cmp rows.csv found
for v in s01 sum clicks original; do
 mkdir -p "$v/data"
 ln -sf "$d"/*.mat "$d"/{dialogues,pairs}.csv "$v/data/"
 case "$v" in
 original) cp "$d/retag.csv" "$v/data/";;
 s01) python3 -I mend.py "$d/retag.csv" "$v/data/retag.csv" --s01 "$d/dialogues.csv";;
 sum) python3 -I mend.py "$d/retag.csv" "$v/data/retag.csv";;
 clicks) python3 -I mend.py "$d/retag.csv" "$v/data/retag.csv" --clicks;;
 esac
 h=$(sha256sum "$v/data/retag.csv"|cut -d' ' -f1)
 sed "s/17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856/$h/" run.py > "$v/run.py"
 cp *.json "$v/"
done
python3 rec.py
printf '%s\n' {s01,sum,clicks,original}/{motion,output,strict,retrospective} | xargs -P2 -I@ bash -c 'v=@; cd ${v%/*}; m=${v#*/}; python3 -I -u run.py data "$m" > "$m.log" 2>&1'
