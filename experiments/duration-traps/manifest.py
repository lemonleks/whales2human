"""Reconstruct our metadata-only inputs from a user's pinned S07 WAV directory."""
import hashlib
from pathlib import Path
import sys


def run(folder):
    sizes=[]
    digests=[]
    for i in range(1,1502):
        wav=folder/f"{i}.wav"
        sizes.append(wav.stat().st_size)
        with wav.open("rb") as stream:
            digests.append(hashlib.file_digest(stream,"sha256").digest())
    if hashlib.sha256(b"".join(digests)).hexdigest()!="69315b65931c9075e6c6fc0040f745825bfaf19fcbe0377202300ec74f7571ea":
        raise ValueError("Unexpected WAV collection")
    here=Path(__file__).resolve().parent
    def same(name,text):
        if (here/name).read_bytes()!=text.encode("ascii"):
            raise ValueError("Mismatch in "+name)
        print(name,"verified")
    same("sizes.txt","".join(str(n)+"\n" for n in sizes))
    same("mono_s07.tsv","id\tbytes\tsha256\n"+"".join(
        f"{i}\t{sizes[i-1]}\t{digests[i-1].hex()}\n" for i in range(1,363)))
    same("tail.sha256","".join(f"{digests[i-1].hex()}  {i}.wav\n" for i in range(1423,1502)))
    for s in (here/"pins_s07.tsv").read_text().splitlines():
        i,pin=s.split()
        assert digests[int(i)-1].hex()==pin
    print("pins_s07.tsv verified")


if __name__=="__main__":
    run(Path(sys.argv[1]))
