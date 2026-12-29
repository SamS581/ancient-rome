"""Reproduce the compact CC0 context marble map from the pinned source ZIP."""
import argparse,hashlib,io,json,zipfile
from pathlib import Path
from PIL import Image
p=argparse.ArgumentParser()
p.add_argument("archive",type=Path)
a=p.parse_args()
root=Path(__file__).resolve().parent/"assets"
manifest=json.loads((root/"context-materials.json").read_text())
assert hashlib.sha256(a.archive.read_bytes()).hexdigest()==manifest["archive_sha256"]
with zipfile.ZipFile(a.archive) as z:
 for name,info in manifest["derived"].items():
  src=z.read(info["source_member"])
  assert hashlib.sha256(src).hexdigest()==info["source_sha256"]
  img=Image.open(io.BytesIO(src)).convert("RGB")
  assert list(img.size)==info["dimensions"]
  out=io.BytesIO();img.save(out,format="JPEG",quality=91,optimize=True)
  data=out.getvalue()
  assert hashlib.sha256(data).hexdigest()==info["sha256"],"JPEG encoder differs from pinned derivative"
  (root/"material"/name).write_bytes(data)
print("Exact context marble derivative verified and regenerated.")
