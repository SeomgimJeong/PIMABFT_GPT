"""Check every published file and every lossless archive member without extraction."""
from pathlib import Path
import hashlib,json,tarfile
root=Path(__file__).resolve().parent
manifest=json.loads((root/'MANIFEST.json').read_text())
for path,expected in manifest['files'].items():
 assert hashlib.sha256((root/path).read_bytes()).hexdigest()==expected,path
arc=manifest['archive']
assert hashlib.sha256((root/arc['path']).read_bytes()).hexdigest()==arc['sha256']
with tarfile.open(root/arc['path'])as tf:
 assert set(tf.getnames())=={m['path']for m in arc['members']}
 for m in arc['members']:
  data=tf.extractfile(m['path']).read()
  assert len(data)==m['bytes'] and hashlib.sha256(data).hexdigest()==m['sha256'],m['path']
print(json.dumps({'status':'PASS','plain_files':len(manifest['files']),'archived_files':len(arc['members'])}))
