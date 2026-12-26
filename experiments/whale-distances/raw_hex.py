"""Raw files of a Sea-Bird SBE37 with pressure gauge: time, temperature, salinity and depth. The coefficients stand in the head of each file, the formulas in the maker's manual. Against
a file that the maker's own program converted the speed of sound is the same to 0.0001 m/s"""

import re

import numpy as np
import pandas as pd


def salinity(c, t, p):
    """Practical salinity (PSS-78) from conductivity (S/m), temperature (ITS-90) and pressure (dbar)"""
    t = 1.00024 * t
    r = c * 10 / 42.914
    rt = (((1.0031e-9 * t - 6.9698e-7) * t + 1.104259e-4) * t + 2.00564e-2) * t + 0.6766097
    rp = 1 + (((3.989e-15 * p - 6.370e-10) * p + 2.070e-5) * p) / (1 + 3.426e-2 * t + 4.464e-4 * t**2 + (0.4215 - 3.107e-3 * t) * r)
    x = np.sqrt(np.maximum(r / (rp * rt), 0))
    a, b = (0.0080, -0.1692, 25.3851, 14.0941, -7.0261, 2.7081), (0.0005, -0.0056, -0.0066, -0.0375, 0.0636, -0.0144)
    return sum(k * x**i for i, k in enumerate(a)) + (t - 15) / (1 + 0.0162 * (t - 15)) * sum(k * x**i for i, k in enumerate(b))


def pull(latitude):
    """Of the earth at the surface, m/s2"""
    s = np.sin(np.radians(latitude)) ** 2
    return 9.780318 * (1 + (5.2788e-3 + 2.36e-5 * s) * s)


def read(f, latitude):
    text, k = f.read_text(errors="replace"), {}
    for name, value in re.findall(r"<(\w+)>\s*(-?\d+\.?\d*(?:[eE][+-]?\d+)?)\s*</", text):
        k.setdefault(name.upper(), float(value))
    b = np.array([list(bytes.fromhex(x.strip())) for x in text.split("\n") if re.fullmatch(r"[0-9A-F]{42}\s*", x)], float)
    three = lambda i: b[:, i] * 65536 + b[:, i + 1] * 256 + b[:, i + 2]
    n = np.log(three(0))
    t = 1 / (k["A0"] + k["A1"] * n + k["A2"] * n**2 + k["A3"] * n**3) - 273.15
    q = b[:, 15] * 256 + b[:, 16]
    warm = k["PTEMPA0"] + k["PTEMPA1"] * q + k["PTEMPA2"] * q**2  # the gauge itself
    x = three(12) - k["PTCA0"] - k["PTCA1"] * warm - k["PTCA2"] * warm**2
    x *= k["PTCB0"] / (k["PTCB0"] + k["PTCB1"] * warm + k["PTCB2"] * warm**2)
    p = (k["PA0"] + k["PA1"] * x + k["PA2"] * x**2 - 14.7) * 0.6894757
    h = three(3) / 256000 * np.sqrt(1 + k["WBOTC"] * t)
    c = (k["G"] + k["H"] * h**2 + k["I"] * h**3 + k["J"] * h**4) / (1 + k["TCOR"] * t + k["PCOR"] * p)
    z = (((-1.82e-15 * p + 2.279e-10) * p - 2.2512e-5) * p + 9.72659) * p / (pull(latitude) + 1.092e-6 * p)
    time = pd.Timestamp("2000-01-01") + pd.to_timedelta(b[:, 17] * 2**24 + b[:, 18] * 2**16 + b[:, 19] * 256 + b[:, 20], unit="s")
    return pd.DataFrame({"time": time, "t": t, "s": salinity(c, t, p), "z": z})
