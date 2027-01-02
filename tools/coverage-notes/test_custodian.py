"""Independent arithmetic, edge, omission and end-to-end checks on synthetic inputs."""
from decimal import Decimal
from pathlib import Path
import copy
import json
import math
import os
import random
import statistics
import subprocess
import sys
import tempfile
import unittest

P = Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import custodian as c
from make_example import fixture, flow_fixture


def only(key):
    d=fixture()
    d["studies"]=[b for b in d["studies"] if b["kind"]==key]
    return d


def vals(d):
    return c.report(d)["studies"][0]["metrics"]


class Recount(unittest.TestCase):
    def test_examples(self):
        for prefix, example in [("",fixture()),("flow_",flow_fixture())]:
            source = P/(prefix+"example.json")
            expected = json.loads((P/(prefix+"expected.json")).read_text())
            self.assertEqual(json.loads(source.read_text()), example)
            self.assertEqual(c.report(c.load(source)), expected)
            self.assertEqual(c.report(example), expected)

    def test_both_errors(self):
        r=vals(only("P3"))
        self.assertEqual(r["present"]["windows"],1000)
        self.assertEqual(r["absent"]["windows"],1000)
        self.assertEqual(r["present"]["jointly_wrong"],160)
        self.assertEqual(r["absent"]["jointly_wrong"],32)
        self.assertAlmostEqual(r["present"]["risk_both_given_decided"],160/920)
        self.assertAlmostEqual(r["present"]["risk_B_given_A_wrong_and_both_decided"],160/256)
        self.assertAlmostEqual(r["absent"]["risk_A_given_B_wrong_and_both_decided"],32/96)
        self.assertEqual(r["present"]["coverage_both"],.92)

    def test_no_decision(self):
        d=only("P3")
        for row in d["studies"][0]["groups"]:
            row["present"]=[[0,0,0],[0,0,0],[0,0,32]]
        x=vals(d)["present"]
        self.assertIsNone(x["risk_both_given_decided"])
        self.assertEqual(x["jointly_decided"],0)
        self.assertEqual(x["coverage_both"],0)

    def test_missing_class(self):
        d=only("P3")
        for row in d["studies"][0]["groups"]:
            row["present"]=[[0]*3 for _ in range(3)]
        self.assertFalse(c.report(d)["studies"])

    def test_geometry(self):
        r=vals(only("P4"))
        self.assertEqual([r[k] for k in ("trials","single","multiple","empty","inside")],
                         [600,504,80,16,552])
        self.assertEqual(r["histograms"]["position_m"]["counts"],[128,216,80,48,32,0])
        self.assertEqual(r["histograms"]["direction_deg"]["n"],504)
        self.assertEqual(r["histograms"]["clock_ms"]["n"],600)
        self.assertAlmostEqual(r["order"]["risk"],16/456)
        self.assertEqual(r["order"]["coverage"],.76)

    def test_clock_modes(self):
        d=only("P4")
        b=d["studies"][0]
        self.assertEqual(vals(d)["clock_mode"],"utc")
        del b["clock_mode"]
        self.assertEqual(vals(d)["clock_mode"],"utc")
        second=copy.deepcopy(b)
        for group in second["groups"]:group["group"]+=100
        second["clock_mode"]="pair"
        d["studies"].append(second)
        r=c.report(d)["studies"]
        self.assertEqual(sorted(x["metrics"]["clock_mode"] for x in r),["pair","utc"])
        self.assertEqual([x["metrics"]["histograms"]["clock_ms"]["n"] for x in r],[600,600])
        second["clock_mode"]="utc"
        with self.assertRaises(c.Invalid):c.report(d)
        for bad in ["other","",None,False,[],0]:
            second["clock_mode"]=bad
            with self.assertRaises(c.Invalid):c.report(d)

    def test_no_known_order(self):
        d=only("P4")
        b=d["studies"][0]
        b["with_order"]=False
        for r in b["groups"]: del r["order"]
        self.assertNotIn("order",vals(d))

    def test_selection_only(self):
        m=vals(flow_fixture())
        self.assertEqual(m["counts"]["retained"],200)
        self.assertEqual(m["counts"]["candidates"],360)
        self.assertEqual(m["eligible_groups"],16)
        self.assertNotIn("brier",m)
        self.assertNotIn("dives_all",m["counts"])

    def test_flow_can_report_no_matches(self):
        d=flow_fixture()
        for row in d["studies"][0]["groups"]:
            for f in ("retained","early_triples","surface_lost","early_windows","quiet"):
                row[f]=0
        self.assertEqual(vals(d)["eligible_groups"],0)

    def test_equal_weight_bootstrap(self):
        d=only("P5")
        metrics=vals(d)
        self.assertEqual(metrics["counts"]["n_sound"],400)
        self.assertEqual(metrics["counts"]["n_all"],600)
        a,b=[metrics["brier"][k] for k in ("M0_minus_M1_all","M1_minus_M2_sound")]
        # Formula independent of the program's summed squared errors.
        self.assertAlmostEqual(a["gain"],.015+.001*7.5)
        self.assertAlmostEqual(b["gain"],.01+.002*7.5)
        pooled=math.fsum((5+i)*(.01+.002*i) for i in range(16))/200
        self.assertGreater(abs(pooled-b["gain"]),.001)
        rng=random.Random(29122026)
        indices=[statistics.fmean(rng.choice(range(16)) for i in range(16)) for _ in range(5000)]
        cuts=statistics.quantiles(indices,n=40,method="inclusive")
        for x,t in zip((cuts[0],cuts[-1]),range(2)):
            self.assertAlmostEqual(a["descriptive_interval_95"][t],.015+.001*x)
            self.assertAlmostEqual(b["descriptive_interval_95"][t],.01+.002*x)

    def test_paired_difference_before_rounding(self):
        d = only("P5")
        for r in d["studies"][0]["groups"]:
            r["sse_1_all"] = Decimal("0.5") * r["n_all"]
            r["sse_0_all"] = Decimal("0.500000005000000001") * r["n_all"]
            r["sse_1_sound"] = Decimal("0.5") * r["n_sound"]
            r["sse_2_sound"] = Decimal("0.500000005000000001") * r["n_sound"]
        brier = vals(d)["brier"]
        self.assertEqual(brier["M0_minus_M1_all"]["gain"], 1e-8)
        self.assertEqual(brier["M1_minus_M2_sound"]["gain"], -1e-8)
        for contrast in brier.values():
            self.assertIsNone(contrast["descriptive_interval_95"])

    def test_degenerate_gain(self):
        d=only("P5")
        for r in d["studies"][0]["groups"]:r["sse_2_sound"]=r["sse_1_sound"]
        s=vals(d)["brier"]["M1_minus_M2_sound"]
        self.assertIsNone(s["descriptive_interval_95"])
        self.assertEqual(s["gain"],0)

    def test_permutation_and_private_labels(self):
        d=fixture()
        expected=c.report(d)
        d["studies"].reverse()
        for b in d["studies"]:
            b["groups"].reverse()
            for r in b["groups"]: r["group"]+=9821041
        self.assertEqual(expected,c.report(d))
        self.assertNotIn('"group":',json.dumps(expected))
        self.assertNotIn("9821",json.dumps(expected))


class SuppressionBoundaries(unittest.TestCase):
    """Use exactly 0..5 contributing groups, independently of event counts."""

    def check_target(self, kind, target, alter):
        for n in range(6):
            with self.subTest(kind=kind, target=target, groups=n):
                d = only(kind)
                for i, row in enumerate(d["studies"][0]["groups"]):
                    alter(row, i < n)
                output = c.report(d)
                self.assertEqual(len(output["studies"]), int(n in (0, 5)))

    def test_p3_joint_cells(self):
        for arm in ("present", "absent"):
            for i in range(3):
                for j in range(3):
                    def change(r, active):
                        r[arm][i][j] = 100 if active else 0
                    self.check_target("P3", (arm, i, j), change)

    def test_p4_bins_and_complements(self):
        for field, bins in (("position_m", 6), ("direction_deg", 6), ("clock_ms", 7)):
            for j in range(bins):
                def change(r, active):
                    total = sum(r[field])
                    r[field] = [0] * bins
                    r[field][j] = int(active)
                    r[field][(j + 1) % bins] = total - int(active)
                self.check_target("P4", (field, j), change)

        def unresolved(r, active):
            abstain = r["empty"] + int(active)
            correct = sum(r["order"]) - abstain - 1
            r["order"] = [correct, 1, abstain]

        def outside(r, active):
            r["inside"] = r["single"] + r["multiple"] - int(active)

        self.check_target("P4", "abstain minus empty", unresolved)
        self.check_target("P4", "resolved outside", outside)

    def test_p5_selection_and_outcomes(self):
        stages = ("candidates", "synced", "assigned", "covered", "quiet")
        for stage in stages[:-1]:
            def change(r, active):
                # Build back from quiet so every other loss stays positive.
                for j in range(3, -1, -1):
                    r[stages[j]] = r[stages[j+1]] + int(active or stages[j] != stage)
            self.check_target("P5", stage, change)

        for edge in (1, 3):
            def early(r, active):
                r["early_windows"] = edge * r["early_triples"] + (2 - edge) * int(active)
            self.check_target("P5", ("early", edge), early)

        for arm in ("sound", "quiet"):
            for complement in (False, True):
                def outcome(r, active):
                    bound = r["n_sound"] if arm == "sound" else r["retained"]
                    count = bound - int(active) if complement else int(active)
                    sound = count if arm == "sound" else 1
                    quiet = count if arm == "quiet" else 1
                    r["dives_sound"] = sound
                    r["dives_all"] = sound + quiet
                self.check_target("P5", (arm, complement), outcome)

        def no_retention(r, active):
            if active:
                r["surface_lost"] += r["retained"]
                for key in c.P5COUNTS[8:] + c.SSE:
                    r[key] = 0

        self.check_target("P5", "zero retention", no_retention)


class FailClosed(unittest.TestCase):
    def test_row_mutations(self):
        bad=[
            ("P3","timestamp","PRIVATE"),("P3","group",True),
            ("P3","present",[[4,1,1],[1,1,1],[0,1,-1]]),
            ("P3","absent",[[4,1,1],[1,1,1],[0,1,True]]),
            ("P3","absent",[[0,0],[1,0]]),
            ("P4","inside",30),("P4","empty",-1),("P4","multiple",None),
            ("P4","single",1.0),("P4","order",[30,0,0]),
            ("P4","clock_ms",[0]*6),("P4","position_m",[0]*6),
            ("P5","candidates",1),("P5","synced",200),("P5","quiet",20),
            ("P5","early_windows",20),("P5","early_triples",5),
            ("P5","n_all",12),("P5","n_sound",11),("P5","dives_sound",0),
            ("P5","sse_0_all",float("inf")),("P5","sse_1_all",1.),
            ("P5","sse_1_all",10.),("P5","sse_1_sound",float("nan")),
            ("P5","sse_2_sound",True),("P5","sse_2_sound",11),("P5","sse_2_sound",-1),
        ]
        for key,f,v in bad:
            with self.subTest(key=key,f=f,v=v):
                d=only(key)
                d["studies"][0]["groups"][0][f]=v
                with self.assertRaises(c.Invalid):c.report(d)

    def test_local_attestation(self):
        d=fixture()
        d["attest"]["independent_groups"]=False
        with self.assertRaises(c.Invalid):c.report(d)
        d=only("P3")
        d["studies"][0]["attest"]["reviewed_without_trigger"]=1
        with self.assertRaises(c.Invalid):c.report(d)
        for k,v in [("schema","old"),("purpose","PRIVATE"),("studies",[])]:
            d=fixture()
            d[k]=v
            with self.assertRaises(c.Invalid):c.report(d)

    def test_no_unvetted_code_or_condition(self):
        d=only("P4")
        d["studies"][0]["condition"]="PRIVATE"
        with self.assertRaises(c.Invalid):c.report(d)
        d=only("P5")
        d["studies"][0]["versions"]["M0"]="PRIVATE"
        with self.assertRaises(c.Invalid):c.report(d)

    def test_repeated_group_across_studies(self):
        d=fixture()
        d["studies"][1]["groups"][0]["group"]=100
        with self.assertRaises(c.Invalid):c.report(d)

    def test_repeated_slice(self):
        d=only("P3")
        b=copy.deepcopy(d["studies"][0])
        for r in b["groups"]:r["group"]+=100
        d["studies"].append(b)
        with self.assertRaises(c.Invalid):c.report(d)

    def test_thresholds(self):
        for key in ("P3","P4","P5"):
            d=only(key)
            rows=d["studies"][0]["groups"]
            del rows[10:]
            self.assertTrue(c.report(d)["studies"])
            rows.pop()
            self.assertFalse(c.report(d)["studies"])

    def test_no_complementary_total(self):
        d=fixture()
        r=d["studies"][0]["groups"]
        for row in r[:4]:row["absent"][2][0]=200
        # Even 800 events from only 4 groups require hiding the full P3 slice.
        self.assertEqual(c.report(d),c.report({**d,"studies":d["studies"][1:]}))
        r[4]["absent"][2][0]=1
        self.assertEqual(len(c.report(d)["studies"]),3)

    def test_small_complement(self):
        d=only("P4")
        for r in d["studies"][0]["groups"][1:]:
            r["inside"]=r["single"]+r["multiple"]
        self.assertFalse(c.report(d)["studies"])
        d=flow_fixture()
        for r in d["studies"][0]["groups"][1:]:
            r["covered"]=r["quiet"]
        self.assertFalse(c.report(d)["studies"])

    def test_scored_flow_rejected(self):
        d=flow_fixture()
        d["studies"][0]["groups"][0]["dives_all"]=0
        with self.assertRaises(c.Invalid):c.report(d)
        d=only("P5")
        d["studies"][0]["flow_only"]=True
        with self.assertRaises(c.Invalid):c.report(d)

    def test_zero_retention_changes_denominator(self):
        d=only("P5")
        for r in d["studies"][0]["groups"][:5]:
            r["surface_lost"]+=r["retained"]
            for field in c.P5COUNTS[8:]+c.SSE:r[field]=0
        result=vals(d)
        self.assertEqual(result["scored_groups"],11)
        self.assertAlmostEqual(result["brier"]["M0_minus_M1_all"]["gain"],.025)
        self.assertAlmostEqual(result["brier"]["M1_minus_M2_sound"]["gain"],.030)
        for r in d["studies"][0]["groups"][5:7]:
            r["surface_lost"]+=r["retained"]
            for field in c.P5COUNTS[8:]+c.SSE:r[field]=0
        self.assertFalse(c.report(d)["studies"])

    def test_different_methods_never_mixed(self):
        d=only("P3")
        b=copy.deepcopy(d["studies"][0])
        for r in b["groups"]:r["group"]+=100
        b["versions"]["detector_A"]="v0900"
        d["studies"].append(b)
        results=c.report(d)["studies"]
        self.assertEqual(len(results),2)
        self.assertTrue(all(x["metrics"]["present"]["windows"]==1000 for x in results))

    def test_sparse_gain(self):
        d=only("P5")
        for r in d["studies"][0]["groups"][2:]:
            r["sse_0_all"]=r["sse_1_all"]
        self.assertFalse(c.report(d)["studies"])

    def test_rounding_cannot_supply_extra_changed_groups(self):
        for field,ref in [("sse_0_all","sse_1_all"),("sse_2_sound","sse_1_sound")]:
            d=only("P5")
            rows=d["studies"][0]["groups"]
            original=copy.deepcopy(rows)
            for i,r in enumerate(rows[1:],1):
                r[field]=math.nextafter(r[ref],math.inf) if i<=4 else r[ref]
            self.assertFalse(c.report(d)["studies"])
            rows[1:5]=original[1:5]
            self.assertTrue(c.report(d)["studies"])

    def test_support_at_exact_per_window_change(self):
        for field, base, size in [
            ("sse_0_all", "sse_1_all", "n_all"),
            ("sse_2_sound", "sse_1_sound", "n_sound"),
        ]:
            d = only("P5")
            rows = d["studies"][0]["groups"]
            for row in rows:
                row[field] = Decimal(str(row[base])) + Decimal("1e-12") * row[size]
            # Every literal is different, no difference exceeds the threshold.
            self.assertTrue(c.report(d)["studies"])
            for i, row in enumerate(rows[:5], 1):
                row[field] += Decimal("1e-20")
                self.assertEqual(bool(c.report(d)["studies"]), i == 5)

    def test_support_at_exact_quiet_complement_threshold(self):
        d = only("P5")
        rows = d["studies"][0]["groups"]
        for r in rows:
            r["sse_1_all"] = Decimal(str(r["sse_1_sound"])) + r["retained"] * Decimal("0.999999999999")
        self.assertTrue(c.report(d)["studies"])
        rows[0]["sse_1_all"] -= Decimal("1e-20")
        self.assertFalse(c.report(d)["studies"])

    def test_loss_literals_before_float_rounding(self):
        d = only("P5")
        d["studies"][0]["groups"][0]["sse_0_all"] = "NUMBER"
        with tempfile.TemporaryDirectory() as td:
            f = Path(td)/"test.json"
            for token in ("15.000000000000000001", "-1e-400", "1e-999999999"):
                f.write_text(json.dumps(d).replace('"NUMBER"', token))
                with self.assertRaises(c.Invalid):
                    c.report(c.load(f))

    def test_rare_change_below_binary_resolution(self):
        d = only("P5")
        for r in d["studies"][0]["groups"]:
            r["sse_0_all"] = r["sse_1_all"]
        d["studies"][0]["groups"][0]["sse_0_all"] = "NUMBER"
        with tempfile.TemporaryDirectory() as td:
            f = Path(td)/"test.json"
            f.write_text(json.dumps(d).replace('"NUMBER"', "3.225000000000000001"))
            self.assertFalse(c.report(c.load(f))["studies"])

    def test_quiet_subset_cannot_exceed_its_size(self):
        for direction in (-1, 1):
            d = only("P5")
            for r in d["studies"][0]["groups"]:
                r["sse_1_sound"] = 0.2
                edge = 0.2 if direction < 0 else r["retained"] + 0.2
                r["sse_1_all"] = edge + direction * 1e-11
            with self.assertRaises(c.Invalid):
                c.report(d)

    def test_decimal_quiet_complement(self):
        d=only("P5")
        rows=d["studies"][0]["groups"]
        for r in rows:
            r["sse_1_sound"]=0.2
            r["sse_1_all"]=r["retained"]+0.2
        self.assertTrue(c.report(d)["studies"])
        rows[0]["sse_1_all"]-=0.5
        self.assertFalse(c.report(d)["studies"])

    def test_numerical_ties_have_no_bootstrap_gain(self):
        d=only("P5")
        for r in d["studies"][0]["groups"]:
            r["sse_0_all"]=math.nextafter(r["sse_1_all"],math.inf)
            r["sse_2_sound"]=math.nextafter(r["sse_1_sound"],0.0)
        for result in vals(d)["brier"].values():
            self.assertEqual(result["gain"],0.0)
            self.assertEqual(result["base"],result["extended"])
            self.assertIsNone(result["descriptive_interval_95"])

    def test_quiet_support_cannot_be_padded_with_tiny_complements(self):
        d=only("P5")
        for i,r in enumerate(d["studies"][0]["groups"]):
            r["sse_1_sound"]=0.2
            r["sse_1_all"]=r["retained"]+0.2-(0.5 if i==0 else 1e-13)
        self.assertFalse(c.report(d)["studies"])

    def test_cli_rejects_bad_json_and_silent_private_input(self):
        with tempfile.TemporaryDirectory() as td:
            a,b=Path(td)/"test",Path(td)/"draft"
            for bad in ['{"x":0,"x":1}','{"PRIVATE":null}','{"x":NaN}','[]','[']:
                a.write_text(bad)
                result=subprocess.run([sys.executable,"-I","-B",str(P/"custodian.py"),str(a),str(b)],
                                      capture_output=True)
                self.assertEqual(result.returncode,2)
                self.assertFalse(b.exists())
                self.assertNotIn(b"PRIVATE",result.stderr+result.stdout)

    def test_exclusive_draft(self):
        with tempfile.TemporaryDirectory() as td:
            b=Path(td)/"draft"
            cmd=[sys.executable,"-I","-B",str(P/"custodian.py"),str(P/"example.json"),str(b)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual((P/"expected.json").read_bytes(),b.read_bytes())
            if os.name=="posix":self.assertEqual(b.stat().st_mode & 0o077,0)
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,3)
            self.assertEqual((P/"expected.json").read_bytes(),b.read_bytes())


if __name__=="__main__":
    unittest.main(verbosity=2)
