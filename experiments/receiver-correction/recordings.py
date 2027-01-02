"""Verify the exact source subsets before reading worksheets or media."""
import hashlib
from pathlib import Path
import subprocess
import wave

import numpy as np

HERE = Path(__file__).resolve().parent
TAGS = {'a15': 'sw140a_Coda_15', 'a16': 'sw140a_Coda_16',
        'b19': 'sw140b_Coda_19', 'b21': 'sw140b_Coda_21'}
FILES = ('081356', '085452')


def checked(s04, s130):
    groups = [
        ('sensor-shape.sha256', Path(s04),
         [stem + ext for stem in TAGS.values() for ext in ('.xls', '.flac')]),
        ('ali-one-reference/inputs.sha256', Path(s130),
         ['20230504_' + f + ext for f in FILES
          for ext in ('_validated_clicks.csv', 'UTC_V12.wav')])]
    for manifest, directory, names in groups:
        table = (HERE.parent / manifest).read_text().splitlines()
        pins = {Path(p).name: h for h, p in (line.split() for line in table)}
        for name in names:
            with (directory / name).open('rb') as stream:
                if hashlib.file_digest(stream, 'sha256').hexdigest() != pins[name]:
                    raise ValueError(f'Input mismatch: {name}')
    return Path(s04), Path(s130)


def flac(path):
    # Decode only these pinned mono streams without remapping channels.
    probe = ['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries',
             'stream=sample_rate,channels', '-of', 'csv=p=0', str(path)]
    if subprocess.check_output(probe).strip() != b'60000,1':
        raise ValueError('Expected 60 kHz mono')
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-i', str(path), '-f', 'f64le', '-']
    return np.frombuffer(subprocess.check_output(cmd), '<f8')


def columns(path):
    with wave.open(str(path)) as audio:
        if audio.getparams()[:3] != (5, 2, 256000):
            raise ValueError('Expected five signed 16-bit channels at 256 kHz')
        # The pinned files have 44-byte PCM headers.
        matrix = np.memmap(path, '<i2', 'r', offset=44, shape=(audio.getnframes(), 5))
        return matrix[:, 0], matrix[:, 1]
