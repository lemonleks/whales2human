"""Instrument the pinned parent replay to print each maximum and ID 120 threshold."""

import hashlib
import sys
from pathlib import Path

p = Path(sys.argv[1]) / "rotations.py"
if (
    hashlib.sha256(p.read_bytes()).hexdigest()
    != "a9f17c462fe96ad80e9707ddc2c025ea418051b7c13cf8c40a3bc1eb6520225b"
):
    raise ValueError("unexpected parent")
s = p.read_text().replace(
    "    return maxima",
    """    hits=int(np.sum(np.asarray(maxima)>=actual[119]-1e-10))
    print("ID120",label,actual[119],hits)
    if hits!=999:raise ValueError(label)
    for i,value in enumerate(maxima,1):print(label,i,value)
    return maxima""",
)
exec(compile(s, str(p), "exec"), {"__file__": str(p), "__name__": "__main__"})  # noqa: S102 - pinned research script checked above
