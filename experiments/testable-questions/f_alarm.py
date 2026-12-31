"""Counts times when sperm whales were there and killer whales were heard or played. Opens no outcome: no column of what was heard after the alarm.

Usage: python3 -B f_alarm.py IN
"""

import pandas as pd
from inputs import path

# T-2734 readers.py writes a nonblank forecast exactly when that window counts.
# Retain its presence only. In particular neither heard_* column is read.
flags = ["expected_hour_after", "expected_2_hours_around"]
m = pd.read_csv(path("t2734-encounters.csv"), usecols=["certain_utc", "readers", "whale_minutes_3_hours_before", *flags], converters=dict.fromkeys(flags, bool), parse_dates=["certain_utc"])
after, around = (m[col] for col in flags)
assert m.certain_utc.is_unique and (after | around).all()
assert m.loc[after, "whale_minutes_3_hours_before"].gt(0).all()
both = m.readers.eq("KK")
print("Monterey, T-2734, screened alarms (not exposures at whales)")
print("Either window:", len(m), "; both blind image readers positive:", both.sum())
print("Hour after: prior train, coverage and background screen:", after.sum())
print("Also both readers positive:", (after & both).sum())
# The second screen also requires presence in [t-240,t-60) minutes, before
# the entire hour containing the five qualifying alarms, not just before t.
strict = after & both & around
print("Also passes the earlier baseline and two-hour screen:", strict.sum(), "on UTC dates:", m.loc[strict, "certain_utc"].dt.date.nunique())
print("Verification at the whale and equal coda audibility unknown; caller and join tracks missing.")
print("T-2734 controls lack the alarm. Matched no-coda exposures, distinct and fresh groups unknown.")

s = pd.read_csv(path("spermwhale_sonar_state_series.csv"), usecols=["tagid", "sfromtot", "experiment"]).sort_values(["tagid", "sfromtot"])
print("Norway, S23: tags:", s.tagid.nunique())
kw = s.experiment.eq("Killer whale sound PB")
starts = s.loc[kw & (~kw.shift(fill_value=False) | s.tagid.ne(s.tagid.shift())), "tagid"]
print("Killer-whale playback starts:", len(starts), "; tagged subjects:", starts.nunique(), "; deployment days:", starts.str[:-1].nunique())
print("Subjects also given noise (not the same threat):", s.loc[s.experiment.eq("Noise control PB") & s.tagid.isin(starts), "tagid"].nunique())
print("S23 coda and group records missing. Caller, matched, independent and fresh contrasts unknown.")
