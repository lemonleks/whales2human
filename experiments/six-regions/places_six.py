"""The recorders of this test in the form that the earlier programs ask for. Import it before any of them."""
import csv, pathlib, sys

sys.modules["coverage"] = None                      # an earlier folder had a program of that name, and numba would take it for the package
HERE = pathlib.Path(__file__).resolve().parent; UP = HERE.parent
for q in ("engine-filter", "california-four"): sys.path.insert(1, str(UP / q))
import places_here

NEW = {r["deployment"]: dict(r, hydrophone=r["deployment"]) for r in csv.DictReader(open(HERE / "recorders.csv"))}
places_here.places.islands.RECORDERS.update(NEW); places_here.places.region.MIC.update({r["place"]: float(r["mic_m"]) for r in NEW.values()})

if __name__ == "__main__": import runpy; program = pathlib.Path(sys.argv[1]).resolve(); sys.argv = [str(program), *sys.argv[2:]]; sys.path.insert(1, str(program.parent)); runpy.run_path(str(program), run_name="__main__")      # an earlier program with these recorders
