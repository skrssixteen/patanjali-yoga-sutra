"""Compare data/*.txt sutras with the published text saved in ref/ (Sanskrit Wikisource)."""
import re, pathlib, difflib
R = pathlib.Path(__file__).resolve().parent
D = str.maketrans("०१२३४५६७८९","0123456789")
ref = {}
for f in (R/"ref").glob("*.txt"):
    pada = int(f.stem.translate(D))
    t = f.read_text("utf8").split("<poem>")[-1]
    t = re.sub(r"<[^>]*>|'''", "", t).replace("।।", "॥")
    for s, n in re.findall(r"([^॥]+?)॥\s*(?:[०-९]+\s*\.\s*)?([०-९]+)\s*॥", t):
        lines = [x.strip() for x in s.strip().split("\n") if x.strip() and "पादः" not in x]
        ref[pada, int(n.translate(D))] = " ".join(lines)
def norm(s):
    s = re.sub(r"[\s।.,;ऽ\u200c\u200d-]", "", s)
    for a, b in (("ङ्","ं"),("ञ्","ं"),("ण्","ं"),("न्","ं"),("म्","ं")): s = s.replace(a, b)
    return s
key = None
for f in sorted((R/"data").glob("*.txt")):
    for l in f.read_text("utf8").splitlines():
        if l.startswith("# "): key = tuple(map(int, l[2:].split(".")))
        elif l.startswith("sa|"):
            a, b = l[3:], ref.get(key)
            if b is None: print(key, "NOT IN REFERENCE")
            elif norm(a) != norm(b): print(key, "\n  book:", a, "\n  ref: ", b)
from collections import Counter
print("reference has", dict(Counter(p for p, _ in ref)))
