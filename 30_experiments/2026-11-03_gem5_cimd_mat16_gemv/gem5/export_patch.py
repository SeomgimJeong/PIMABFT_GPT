#!/usr/bin/env python3
"""Freeze the complete pinned research delta and its per-file hashes."""
import argparse,hashlib,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
PIN='f430790813eaefdd092335f1a03c632cb6c53a85'
def digest(data):return hashlib.sha256(data).hexdigest()
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cache',type=Path,required=True);a=p.parse_args()
    sim=a.cache.resolve()
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=sim,text=True).strip()
    if head!=PIN:raise SystemExit('source pin mismatch')
    # Intent-to-add affects the external cache index only; no commit is made.
    new=['src/mem/'+name for name in ['piec_primitive.hh','piec_rowop.hh','piec_movement.hh','piec_checkpoint.hh','piec_checkpoint_state.hh','piec_event_counter.hh']]
    subprocess.run(['git','add','-N',*new],cwd=sim,check=True)
    patch=subprocess.check_output(['git','diff','--binary','--no-ext-diff','HEAD'],cwd=sim)
    files=subprocess.check_output(['git','diff','--name-only','HEAD'],cwd=sim,text=True).splitlines()
    hashes={name:digest((sim/name).read_bytes()) for name in files}
    target=HERE/'patches/0001-piec-mat16-research.patch';target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(patch)
    manifest=dict(schema='piec_native_patch_v1',source_pin=PIN,patch=target.name,sha256=digest(patch),files=hashes,
        fidelity='RESEARCH_EXTENSION_REQUIRES_NATIVE_CONTROLS',build_jobs=2,wall_cap_seconds=None)
    (target.parent/'manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    print(json.dumps(dict(patch_bytes=len(patch),patch_sha256=digest(patch),files=len(hashes))))
if __name__=='__main__':main()
