"""Download only the pinned public inputs. Supply an external folder."""
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path


def fetch(url, dest):
    subprocess.run(['curl', '-q', '-fsSL', '--proto', '=https', '--retry', '3',
                    '--connect-timeout', '30', '-o', str(dest), url], check=True)


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main(folder):
    if folder.is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError('Keep data outside the repository')
    (folder/'S06').mkdir(exist_ok=True, parents=True)
    host = 'https://elsevier.digitalcommonsdata.com'
    api = host + '/public-api/datasets/msvscjgtfp/files'
    source = ('https://raw.githubusercontent.com/TiagoAMarques/SpermWhaleCueRates/'
              'f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd')
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        meta = Path(tmp)/'catalog'
        fetch(source, meta)  # Treat the supplement as plain text only.
        if digest(meta) != '2929cb41582abad44f80519a83b73ff22c273213c111c467b42e6ab780910a35':
            raise ValueError('Unexpected download instructions')
        link, = re.findall(r'https://www\.dropbox\.com/scl/fi/\w+/clall\.txt\?rlkey=\w+&dl=0',
                           meta.read_text(encoding='utf8'))
        fetch(api+'?folder_id=root&version=2', meta)
        records = {f['filename']: f for f in json.loads(meta.read_bytes())}
        for line in Path(__file__).with_name('files.sha256').read_text().splitlines():
            pin, name = line.split()
            file = folder/name
            if not file.exists():
                url = link[:-1]+'1'
                if name != 'clall.txt':
                    record = records[file.name]
                    if record['content_details']['sha256_hash'] != pin:
                        raise ValueError(f'Unexpected v2 catalogue hash for {name}')
                    url = (host + '/public-files/datasets/msvscjgtfp/files/'
                           + record['id'] + '/file_downloaded')
                part = Path(tmp)/'part'
                fetch(url, part)
                if digest(part) != pin:
                    raise ValueError(f'Unexpected download for {name}')
                part.rename(file)
            elif digest(file) != pin:
                raise ValueError(f'Unexpected existing file: {name}')
            print('Verified', name, flush=True)


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
