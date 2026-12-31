set -eu
python3 -I details.py
for v in S19 S01; do
 python3 -I export.py "$1" motion "$v" > "$v.log"
done
for mode in output strict retrospective; do
 python3 -I followup.py "$1" "$mode" S01mask > "$mode-mask.log"
 grep '^main ' "$mode-mask.log" | sed "s/^main/$mode/"
done > mask.txt
