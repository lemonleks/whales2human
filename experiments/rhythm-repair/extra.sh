set -eu
for v in s01 original clicks;do
 h=$(sha256sum "$v/data/retag.csv"|cut -d' ' -f1)
 sed -e "s/17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856/$h/" -e '421,499d' followup.py > "$v/followup.py"
 (cd "$v"; python3 -I -u followup.py data motion S19 > extra.log)
done
