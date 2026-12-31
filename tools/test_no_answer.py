"""Stdlib-only offline unit tests for tools/no_answer.py.

Usage:
    python3 -I tools/test_no_answer.py
    python3 -I tools/test_no_answer.py -v
"""
from __future__ import annotations

import csv
import hashlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))
import no_answer as na  # noqa: E402

TOOL_PATH = TOOLS_DIR / "no_answer.py"

RETAG_HEADER = [
    "Tag", "REC", "Bout", "Unit", "UnitNum", "Date", "TagOnTime", "Name",
    "TsTo", "Duration", "Whale", "Focal", "nClicks", "codaNUM2018", "Coda",
    "CI", "CB", "overlap_pair", "non_overlap_pair", "reverse_overlap_pair",
    "reverse_non_overlap_pair", "pair_category", "codas_history", "past_codas",
]
DIALOGUES_HEADER = ["REC", "TsTo", "Duration", "Whale", "nClicks"]
DOMINICA_HEADER = ["\ufeffcodaNUM2018", "Date", "Clan", "Unit", "UnitNum"]


def _format_csv(header: list[str], rows: list[list[str]], lineterminator: str = "\n", trailing: bool = True) -> bytes:
    buf = io.StringIO(newline="")
    writer = csv.writer(buf, lineterminator=lineterminator)
    writer.writerow(header)
    writer.writerows(rows)
    text = buf.getvalue()
    if not trailing:
        text = text.removesuffix(lineterminator)
    return text.encode("utf-8")


def _parse_csv(raw: bytes) -> tuple[list[str], list[list[str]]]:
    rows = list(csv.reader(io.StringIO(raw.decode("utf-8"), newline="")))
    return rows[0], rows[1:]


def _build_fixture_tables() -> tuple[bytes, bytes, bytes]:
    """Build consistent synthetic retag, dialogues, and DominicaCodas CSV bytes."""
    # Two families ("A" and "F"), two tags per family on distinct days (distinct tag[:5]).
    # sw061b has two exchanges (> 15 s apart):
    #   - Exchange 1: Whale 2 span = 16.8 s (>= 3*LEAST = 12 s, cyclic turn)
    #   - Exchange 2: Whale 3 span = 9.0 s (< 3*LEAST = 12 s, whole-voice shift)
    # sw072a (Family A), sw083a (Family F), sw094a (Family F) each have one exchange.
    tag_meta = {
        "sw061b": ("sw061b001", "A", "1", "2015-03-01", "10:00:00", "TagA1", "EC1"),
        "sw072a": ("sw072a001", "A", "1", "2015-03-12", "11:00:00", "TagA2", "EC1"),
        "sw083a": ("sw083a001", "F", "2", "2016-04-05", "12:00:00", "TagF1", "EC2"),
        "sw094a": ("sw094a001", "F", "2", "2016-04-16", "13:00:00", "TagF2", "EC2"),
    }
    specs = [
        # (tag, bout, tsto, dur, whale, focal, nclicks)
        # sw061b Exchange 1 (Family A)
        ("sw061b", "1", 100.0, 0.8, "1", "1.0", "5"),
        ("sw061b", "1", 101.2, 0.9, "2", "0.0", "4"),
        ("sw061b", "1", 104.5, 0.8, "1", "1.0", "5"),
        ("sw061b", "1", 105.8, 0.9, "2", "0.0", "4"),
        ("sw061b", "1", 110.0, 0.8, "1", "1.0", "5"),
        ("sw061b", "1", 111.5, 0.9, "2", "0.0", "4"),
        ("sw061b", "1", 118.0, 0.9, "2", "0.0", "4"),
        # sw061b Exchange 2 (Family A, short non-focal voice)
        ("sw061b", "2", 200.0, 0.8, "1", "1.0", "5"),
        ("sw061b", "2", 201.5, 0.7, "3", "0.0", "3"),
        ("sw061b", "2", 205.0, 0.8, "1", "1.0", "5"),
        ("sw061b", "2", 206.0, 0.7, "3", "0.0", "3"),
        ("sw061b", "2", 210.5, 0.7, "3", "0.0", "3"),
        # sw072a Exchange 3 (Family A)
        ("sw072a", "1", 50.0, 0.8, "1", "1.0", "5"),
        ("sw072a", "1", 51.0, 0.9, "2", "0.0", "4"),
        ("sw072a", "1", 56.0, 0.8, "1", "1.0", "5"),
        ("sw072a", "1", 58.0, 0.9, "2", "0.0", "4"),
        ("sw072a", "1", 66.0, 0.9, "2", "0.0", "4"),
        # sw083a Exchange 4 (Family F)
        ("sw083a", "1", 300.0, 0.8, "1", "1.0", "5"),
        ("sw083a", "1", 301.0, 0.9, "2", "0.0", "4"),
        ("sw083a", "1", 305.0, 0.8, "1", "1.0", "5"),
        ("sw083a", "1", 308.0, 0.9, "2", "0.0", "4"),
        ("sw083a", "1", 316.0, 0.9, "2", "0.0", "4"),
        # sw094a Exchange 5 (Family F)
        ("sw094a", "1", 400.0, 0.8, "1", "1.0", "5"),
        ("sw094a", "1", 401.5, 0.9, "2", "0.0", "4"),
        ("sw094a", "1", 406.0, 0.8, "1", "1.0", "5"),
        ("sw094a", "1", 409.0, 0.9, "2", "0.0", "4"),
        ("sw094a", "1", 417.5, 0.9, "2", "0.0", "4"),
    ]

    retag_rows: list[list[str]] = []
    dialogues_rows: list[list[str]] = []
    dominica_rows: list[list[str]] = []
    coda_counts: dict[tuple[str, str, str], int] = {}

    for idx, (tag, bout, tsto, dur, whale, focal, nclicks) in enumerate(specs, 1):
        rec, unit, unit_num, date, tag_on, name, clan = tag_meta[tag]
        coda_id = str(1000 + idx)
        key = (tag, bout, whale)
        coda_counts[key] = coda_counts.get(key, 0) + 1
        row = [
            tag, rec, bout, unit, unit_num, date, tag_on, name,
            f"{tsto:.4f}", f"{dur:.4f}", whale, focal, nclicks, coda_id, str(coda_counts[key]),
            "", "", "", "", "", "", "", "", "",
        ]
        retag_rows.append(row)
        # Matching S01 row (exact or tiny 0.01 s clock jitter, well within 0.06 s)
        dialogues_rows.append([rec, f"{tsto + 0.01:.4f}", f"{dur:.4f}", whale, nclicks])
        dominica_rows.append([coda_id, date, clan, unit, unit_num])

    # Add one S01-only coda in sw061b Exchange 1 for Whale 2 (no row in retag.csv)
    dialogues_rows.insert(7, ["sw061b001", f"{121.0:.4f}", "0.9000", "2", "4"])

    # Populate derived columns on retag_rows so --world none is byte-for-byte identical.
    col = {name: i for i, name in enumerate(RETAG_HEADER)}
    na.derived(retag_rows, col)

    return (
        _format_csv(RETAG_HEADER, retag_rows),
        _format_csv(DIALOGUES_HEADER, dialogues_rows),
        _format_csv(DOMINICA_HEADER, dominica_rows),
    )


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class NoAnswerFixtureMixin:
    """Shared helper to stage synthetic CSVs and patch SHA-256 pins for main()."""

    def stage_fixtures(self, tmpdir: Path) -> dict[str, Path]:
        retag_bytes, dialogues_bytes, dominica_bytes = _build_fixture_tables()
        paths = {
            "retag": tmpdir / "retag.csv",
            "dialogues": tmpdir / "sperm-whale-dialogues.csv",
            "dominica": tmpdir / "DominicaCodas.csv",
        }
        paths["retag"].write_bytes(retag_bytes)
        paths["dialogues"].write_bytes(dialogues_bytes)
        paths["dominica"].write_bytes(dominica_bytes)
        return paths

    def run_main_patched(self, argv: list[str], paths: dict[str, Path]) -> None:
        r_sha = _sha256(paths["retag"].read_bytes())
        d_sha = _sha256(paths["dialogues"].read_bytes())
        m_sha = _sha256(paths["dominica"].read_bytes())
        names = {
            r_sha: "retag.csv",
            d_sha: "sperm-whale-dialogues.csv",
            m_sha: "DominicaCodas.csv",
        }
        with mock.patch.multiple(
            na,
            RETAG=r_sha,
            DIALOGUES=d_sha,
            DOMINICA=m_sha,
            NAMES=names,
        ), mock.patch.object(sys, "argv", ["no_answer.py", *argv]):
            na.main()


class TestWorldNone(NoAnswerFixtureMixin, unittest.TestCase):
    def test_world_none_is_byte_for_byte_identical(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = self.stage_fixtures(root)
            out_dir = root / "out"
            self.run_main_patched(
                [str(out_dir), str(paths["retag"]), str(paths["dialogues"]), str(paths["dominica"]),
                 "--world", "none", "--tables", "1", "--first", "1"],
                paths,
            )
            run_dir = out_dir / "none01"
            self.assertEqual((run_dir / "retag.csv").read_bytes(), paths["retag"].read_bytes())
            self.assertEqual((run_dir / "sperm-whale-dialogues.csv").read_bytes(), paths["dialogues"].read_bytes())
            self.assertEqual((run_dir / "DominicaCodas.csv").read_bytes(), paths["dominica"].read_bytes())

    def test_write_preserves_crlf_and_no_trailing_newline(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            retag_bytes, _, _ = _build_fixture_tables()
            head, rows = _parse_csv(retag_bytes)
            crlf_no_nl = _format_csv(head, rows, lineterminator="\r\n", trailing=False)
            p = root / "retag_crlf.csv"
            p.write_bytes(crlf_no_nl)
            sha = _sha256(crlf_no_nl)
            loaded_head, loaded_rows, end = na.table(p, sha)
            self.assertEqual(end, ("\r\n", False))
            out_p = root / "sub" / "out.csv"
            na.write(out_p, loaded_head, loaded_rows, end)
            self.assertEqual(out_p.read_bytes(), crlf_no_nl)


class TestWorldTurned(NoAnswerFixtureMixin, unittest.TestCase):
    def test_turned_keeps_focal_untouched_and_moves_non_focal_within_exchange(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = self.stage_fixtures(root)
            out_dir = root / "out"
            self.run_main_patched(
                [str(out_dir), str(paths["retag"]), str(paths["dialogues"]), str(paths["dominica"]),
                 "--world", "turned", "--tables", "1", "--first", "1"],
                paths,
            )
            orig_head, orig_rows = _parse_csv(paths["retag"].read_bytes())
            new_head, new_rows = _parse_csv((out_dir / "turned01" / "retag.csv").read_bytes())
            self.assertEqual(orig_head, new_head)
            col = {name: i for i, name in enumerate(orig_head)}

            orig_by_id = {r[col["codaNUM2018"]]: r for r in orig_rows}
            new_by_id = {r[col["codaNUM2018"]]: r for r in new_rows}
            self.assertEqual(set(orig_by_id), set(new_by_id))

            non_focal_moved = 0
            for cid, orig_r in orig_by_id.items():
                new_r = new_by_id[cid]
                # Tag, REC, Bout, Unit, Date stay in the same exchange for turned world.
                for field in ("Tag", "REC", "Bout", "Unit", "Date", "Whale", "Focal"):
                    self.assertEqual(new_r[col[field]], orig_r[col[field]], f"field {field} changed for {cid}")
                if orig_r[col["Focal"]].startswith("1"):
                    # Tag-wearer calls remain strictly untouched in time.
                    self.assertEqual(new_r[col["TsTo"]], orig_r[col["TsTo"]])
                else:
                    if new_r[col["TsTo"]] != orig_r[col["TsTo"]]:
                        non_focal_moved += 1

            self.assertGreater(non_focal_moved, 0)

            # DominicaCodas.csv is unchanged in turned world because no coda changes tag.
            self.assertEqual(
                (out_dir / "turned01" / "DominicaCodas.csv").read_bytes(),
                paths["dominica"].read_bytes(),
            )

    def test_turned_single_voice_exchange_untouched(self) -> None:
        retag_bytes, _, _ = _build_fixture_tables()
        head, rows = _parse_csv(retag_bytes)
        col = {name: i for i, name in enumerate(head)}
        # Keep only Whale 2 from sw061b Exchange 1 -> single-voice exchange.
        solo_rows = [r for r in rows if r[col["Tag"]] == "sw061b" and r[col["Bout"]] == "1" and r[col["Whale"]] == "2"]
        retag = (head, solo_rows, ("\n", True))
        found = na.codas(retag, None)
        na.move(found, "turned", 1, na.families(retag))
        for c in found:
            self.assertEqual(c.new, c.at)

    def test_turn_long_and_short_voices(self) -> None:
        # Long voice (span >= 3*LEAST = 12.0 s) wraps cyclically inside [at[0], at[0] + round_).
        long_v = [na.Coda("sw061b", "r", t, 0.8, "2", "0", "1") for t in (100.0, 105.0, 110.0, 115.0)]
        rng = na.random.Random("turn-long")
        turned = na.turn(long_v, rng)
        self.assertEqual(len(turned), len(long_v))
        for orig, new in zip((c.at for c in long_v), turned):
            self.assertNotAlmostEqual(orig, new, places=4)
            self.assertGreaterEqual(new, 100.0)
            self.assertLess(new, 120.0)

        # Short voice (span < 3*LEAST = 12.0 s) shifts as a whole by [LEAST, JITTER].
        short_v = [na.Coda("sw061b", "r", t, 0.7, "3", "0", "2") for t in (200.0, 203.0, 206.0)]
        rng_short = na.random.Random("turn-short")
        shifted = na.turn(short_v, rng_short)
        deltas = [new - c.at for c, new in zip(short_v, shifted)]
        for d in deltas[1:]:
            self.assertAlmostEqual(d, deltas[0], places=6)
        self.assertGreaterEqual(abs(deltas[0]), na.LEAST)
        self.assertLessEqual(abs(deltas[0]), na.JITTER)


class TestWorldFamilyAndAll(NoAnswerFixtureMixin, unittest.TestCase):
    def _inspect_swap_world(self, world: str, seed: int = 1) -> tuple[list[na.Coda], dict[str, tuple[str, str, str, str]]]:
        retag_bytes, dialogues_bytes, dominica_bytes = _build_fixture_tables()
        retag = (*_parse_csv(retag_bytes), ("\n", True))
        dialogues = (*_parse_csv(dialogues_bytes), ("\n", True))
        dominica = (*_parse_csv(dominica_bytes), ("\n", True))
        found = na.codas(retag, dialogues)
        fam = na.families(retag)
        orig_by_tag = na.exchanges(found)
        orig_voices: list[tuple[dict, str, list[na.Coda]]] = []
        for tag_exchanges in orig_by_tag.values():
            for ex in tag_exchanges:
                for whale, vc in ex["voices"].items():
                    non_focal = [c for c in vc if c.focal != "1"]
                    if non_focal:
                        orig_voices.append((ex, whale, non_focal))

        na.move(found, world, seed, fam)

        # Verify focal calls are completely untouched.
        for c in found:
            if c.focal == "1":
                self.assertEqual(c.new, c.at)
                self.assertEqual(c.place["tag"], c.tag)
                self.assertEqual(c.name, c.whale)

        # Verify every non-focal voice moved to another exchange, within JITTER and MOST bounds.
        for orig_ex, whale, voice in orig_voices:
            # All codas in a voice move together to the same target exchange & whale slot.
            dest_places = {id(c.place) for c in voice}
            self.assertEqual(len(dest_places), 1, f"voice ({orig_ex['tag']}, {whale}) split across exchanges")
            dest_place = voice[0].place
            dest_name = voice[0].name
            self.assertFalse(dest_place["tag"] == orig_ex["tag"] and dest_place["bout"] == orig_ex["bout"])

            if world == "family":
                self.assertEqual(fam[dest_place["tag"]], fam[orig_ex["tag"]])

            # Check start within JITTER (6 s) of replaced voice's start.
            replaced = [c for c in dest_place["voices"][dest_name] if c.focal != "1"]
            orig_first = min(c.at for c in voice)
            new_first = min(c.new for c in voice)
            rep_first = min(c.at for c in replaced)
            self.assertLessEqual(abs(new_first - rep_first), na.JITTER + 1e-9)

            # Check stretch/compression factor within [1/MOST, MOST] (at most 50%).
            orig_span = max(c.at for c in voice) - orig_first
            new_span = max(c.new for c in voice) - new_first
            if orig_span > 0:
                ratio = new_span / orig_span
                self.assertGreaterEqual(ratio, 1.0 / na.MOST - 1e-9)
                self.assertLessEqual(ratio, na.MOST + 1e-9)

        # Verify DominicaCodas.csv date/unit/clan remapping for moved codas that changed tag.
        dom_head, dom_rows = na.days(retag, dominica, found)
        dcol = {name.lstrip("\ufeff"): i for i, name in enumerate(dom_head)}
        rcol = {name: i for i, name in enumerate(retag[0])}
        dom_by_id = {r[dcol["codaNUM2018"]]: (r[dcol["Date"]], r[dcol["Clan"]], r[dcol["Unit"]], r[dcol["UnitNum"]]) for r in dom_rows}
        orig_dom_by_id = {r[dcol["codaNUM2018"]]: (r[dcol["Date"]], r[dcol["Clan"]], r[dcol["Unit"]], r[dcol["UnitNum"]]) for r in dominica[1]}
        tag_dom = {}
        for r in retag[1]:
            cid = r[rcol["codaNUM2018"]]
            tag_dom.setdefault(r[rcol["Tag"]], orig_dom_by_id[cid])

        for c in found:
            if "retag" not in c.rows:
                continue
            cid = retag[1][c.rows["retag"]][rcol["codaNUM2018"]]
            if c.new != c.at and c.place["tag"] != c.tag:
                self.assertEqual(dom_by_id[cid], tag_dom[c.place["tag"]])
            else:
                self.assertEqual(dom_by_id[cid], orig_dom_by_id[cid])

        return found, dom_by_id

    def test_world_family_swaps_within_family_and_remaps_dominica(self) -> None:
        self._inspect_swap_world("family", seed=1)

    def test_world_all_allows_cross_family_swaps_and_remaps_dominica(self) -> None:
        retag_bytes, _, _ = _build_fixture_tables()
        retag = (*_parse_csv(retag_bytes), ("\n", True))
        fam = na.families(retag)
        saw_cross_family = False
        for seed in range(1, 15):
            found, _ = self._inspect_swap_world("all", seed=seed)
            if any(c.focal != "1" and fam[c.place["tag"]] != fam[c.tag] for c in found):
                saw_cross_family = True
                break
        self.assertTrue(saw_cross_family, "expected at least one cross-family swap under --world all")

    def test_same_day_tags_do_not_swap_with_each_other(self) -> None:
        # Two tags sharing tag[:5] ("sw061a" and "sw061b") in the same family, plus one other-day tag ("sw072a").
        retag_bytes, _, _ = _build_fixture_tables()
        head, rows = _parse_csv(retag_bytes)
        col = {name: i for i, name in enumerate(head)}
        # Rename sw083a -> sw061a and put it in Family A so sw061a and sw061b share prefix "sw061".
        mod_rows = []
        for r in rows:
            r = list(r)
            if r[col["Tag"]] == "sw083a":
                r[col["Tag"]] = "sw061a"
                r[col["REC"]] = "sw061a001"
                r[col["Unit"]] = "A"
                r[col["UnitNum"]] = "1"
            if r[col["Unit"]] == "A":
                mod_rows.append(r)
        retag = (head, mod_rows, ("\n", True))
        for seed in range(1, 10):
            found = na.codas(retag, None)
            na.move(found, "family", seed, na.families(retag))
            for c in found:
                if c.focal != "1" and c.place["tag"] != c.tag:
                    self.assertNotEqual(c.place["tag"][:5], c.tag[:5])


class TestDeterminismAndEdgeCases(NoAnswerFixtureMixin, unittest.TestCase):
    def test_determinism_under_tables_and_first(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = self.stage_fixtures(root)
            out1 = root / "out1"
            out2 = root / "out2"
            out_single = root / "out_single"

            self.run_main_patched(
                [str(out1), str(paths["retag"]), str(paths["dialogues"]), str(paths["dominica"]),
                 "--world", "family", "--tables", "2", "--first", "3"],
                paths,
            )
            self.run_main_patched(
                [str(out2), str(paths["retag"]), str(paths["dialogues"]), str(paths["dominica"]),
                 "--world", "family", "--tables", "2", "--first", "3"],
                paths,
            )
            self.run_main_patched(
                [str(out_single), str(paths["retag"]), str(paths["dialogues"]), str(paths["dominica"]),
                 "--world", "family", "--tables", "1", "--first", "4"],
                paths,
            )

            self.assertEqual(sorted(p.name for p in out1.iterdir()), ["family03", "family04"])
            for run_name in ("family03", "family04"):
                for fname in ("retag.csv", "sperm-whale-dialogues.csv", "DominicaCodas.csv"):
                    self.assertEqual(
                        (out1 / run_name / fname).read_bytes(),
                        (out2 / run_name / fname).read_bytes(),
                    )
            # --first 4 --tables 1 matches family04 from --first 3 --tables 2 byte-for-byte.
            for fname in ("retag.csv", "sperm-whale-dialogues.csv", "DominicaCodas.csv"):
                self.assertEqual(
                    (out1 / "family04" / fname).read_bytes(),
                    (out_single / "family04" / fname).read_bytes(),
                )
            # Different seeds produce different outputs.
            self.assertNotEqual(
                (out1 / "family03" / "retag.csv").read_bytes(),
                (out1 / "family04" / "retag.csv").read_bytes(),
            )

    def test_missing_optional_files_and_reversed_order(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = self.stage_fixtures(root)

            # Only retag.csv
            out_retag_only = root / "retag_only"
            self.run_main_patched(
                [str(out_retag_only), str(paths["retag"]), "--world", "family", "--tables", "1", "--first", "1"],
                paths,
            )
            self.assertEqual(sorted(p.name for p in (out_retag_only / "family01").iterdir()), ["retag.csv"])

            # retag.csv + DominicaCodas.csv only (no dialogues.csv)
            out_with_dom = root / "with_dom"
            self.run_main_patched(
                [str(out_with_dom), str(paths["retag"]), str(paths["dominica"]),
                 "--world", "family", "--tables", "1", "--first", "1"],
                paths,
            )
            self.assertEqual(
                sorted(p.name for p in (out_with_dom / "family01").iterdir()),
                ["DominicaCodas.csv", "retag.csv"],
            )

            # Reversed order: DominicaCodas.csv before sperm-whale-dialogues.csv
            out_rev = root / "reversed"
            self.run_main_patched(
                [str(out_rev), str(paths["retag"]), str(paths["dominica"]), str(paths["dialogues"]),
                 "--world", "family", "--tables", "1", "--first", "1"],
                paths,
            )
            self.assertEqual(
                sorted(p.name for p in (out_rev / "family01").iterdir()),
                ["DominicaCodas.csv", "retag.csv", "sperm-whale-dialogues.csv"],
            )

    def test_unknown_optional_file_exits_nonzero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = self.stage_fixtures(root)
            bogus = root / "bogus.csv"
            bogus.write_text("a,b\n1,2\n", encoding="utf-8")
            with self.assertRaises(SystemExit) as ctx:
                self.run_main_patched(
                    [str(root / "out"), str(paths["retag"]), str(bogus), "--world", "family", "--tables", "1"],
                    paths,
                )
            self.assertIn("Only the two published tables of S01", str(ctx.exception))

    def test_lone_voice_in_family_fallback_moves_to_other_exchange(self) -> None:
        # Family Z has a single tag with 2 exchanges, where Exchange 1 has a non-focal voice
        # and Exchange 2 has only the focal whale -> dealt() returns None and fallback places
        # the lone non-focal voice beside Exchange 2.
        retag_bytes, _, _ = _build_fixture_tables()
        head, rows = _parse_csv(retag_bytes)
        col = {name: i for i, name in enumerate(head)}
        subset = [
            list(r) for r in rows
            if r[col["Tag"]] == "sw061b" and (r[col["Bout"]] == "1" or r[col["Focal"]].startswith("1"))
        ]
        retag = (head, subset, ("\n", True))
        found = na.codas(retag, None)
        na.move(found, "family", 1, na.families(retag))

        moved = [c for c in found if c.focal != "1"]
        self.assertGreater(len(moved), 0)
        for c in moved:
            self.assertEqual(c.place["tag"], "sw061b")
            self.assertEqual(c.place["bout"], "2")
            self.assertNotEqual(c.new, c.at)

    def test_late_clock_offset_for_sw133a(self) -> None:
        retag_bytes, _, _ = _build_fixture_tables()
        head, rows = _parse_csv(retag_bytes)
        col = {name: i for i, name in enumerate(head)}
        # Build a minimal two-exchange sw133a table (sw133a has LATE offset 7446.336 s in S01).
        sw133a_rows = []
        sw133a_dlg = []
        for r in rows:
            if r[col["Tag"]] == "sw061b":
                nr = list(r)
                nr[col["Tag"]] = "sw133a"
                nr[col["REC"]] = "sw133a001"
                sw133a_rows.append(nr)
                t_s01 = float(nr[col["TsTo"]]) + na.LATE["sw133a"]
                sw133a_dlg.append(["sw133a001", f"{t_s01:.4f}", nr[col["Duration"]], nr[col["Whale"]], nr[col["nClicks"]]])
        retag = (head, sw133a_rows, ("\n", True))
        dialogues = (DIALOGUES_HEADER, sw133a_dlg, ("\n", True))

        found = na.codas(retag, dialogues)
        # Every retag coda should match its S01 counterpart after subtracting LATE["sw133a"].
        self.assertEqual(len(found), len(sw133a_rows))
        self.assertTrue(all("dialogues" in c.rows for c in found))

        na.move(found, "turned", 1, na.families(retag))
        out = na.tables(retag, dialogues, found)
        dcol = {name: i for i, name in enumerate(out["dialogues"][0])}
        # Moved S01 timestamps must have LATE["sw133a"] added back.
        for r in out["dialogues"][1]:
            self.assertGreater(float(r[dcol["TsTo"]]), na.LATE["sw133a"])


class TestCLISubprocessSmoke(unittest.TestCase):
    def _run_cli(self, args: list[str]) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-I", str(TOOL_PATH), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_help_flag_exits_zero(self) -> None:
        res = self._run_cli(["--help"])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("--world family", res.stdout)

    def test_invalid_world_exits_nonzero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            res = self._run_cli([tmp, str(Path(tmp) / "retag.csv"), "--world", "bogus"])
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("--world turned", res.stderr)

    def test_missing_args_exits_nonzero(self) -> None:
        res = self._run_cli(["only_one_arg"])
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("no_answer.py", res.stderr)

    def test_sha256_mismatch_exits_nonzero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fake_retag = Path(tmp) / "retag.csv"
            fake_retag.write_text("Tag,REC\nsw061b,sw061b001\n", encoding="utf-8")
            res = self._run_cli([str(Path(tmp) / "out"), str(fake_retag), "--world", "none", "--tables", "1"])
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("is not the published table", res.stderr)


if __name__ == "__main__":
    unittest.main()
