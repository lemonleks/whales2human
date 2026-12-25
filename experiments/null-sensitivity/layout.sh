# After S01, S06, S19A, S58B, S429C and s160w are in data/ (names in inputs.sha256): the places the ten programs look in.
(cd data && sha256sum -c ../experiments/null-sensitivity/inputs.sha256) || exit 1
cd data; R=S19A/dswp-2014-2016-retagged-maor-2025.csv; mkdir -p flat retagged Assayag s06
cp -n $R S19A/sw103a.csv; cp -n $R retag.csv; cp -n $R Assayag/roles.csv; cp -n $R retagged/; cp -n $R flat/
for f in S06/*.mat; do ln -sf ../$f flat/; done
ln -sf S429C/clall.txt clall.txt
[ -d ../rev ] || git -C .. worktree add ../rev e058ae1f2    # recipient_pitch.py needs the input list of that day
