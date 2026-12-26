# The longer list for T-3198

[rows.py](rows.py) makes [rows.csv](rows.csv) from tables that are public. No sound is needed, and no listener is looked at.

```sh
python3 rows.py FIRST.csv company.csv,company-open.csv blake-whales.csv callers.csv.gz seconds.csv rows.csv with
```

| File | Where |
| --- | --- |
| `FIRST.csv` | `experiments/coda-answer/rows.csv` of [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) with 263 rows asked, version `67fa3b5d0a` |
| `company.csv`, `company-open.csv` | the calls of 2019 and 2020 and those of 2018, `experiments/blake-calls/` of [#3213](https://github.com/DenisSergeevitch/whales2human/pull/3213) |
| `blake-whales.csv`, `callers.csv.gz` | `experiments/coda-listeners/` of [#3099](https://github.com/DenisSergeevitch/whales2human/pull/3099) |
| `seconds.csv` | here: the length of the 255 recordings of [our table of clicks](https://github.com/lemonleks/whales2human/releases/tag/coda-clicks-2) |

[inputs.csv](inputs.csv) is that of T-3198 with the second version of that table.
