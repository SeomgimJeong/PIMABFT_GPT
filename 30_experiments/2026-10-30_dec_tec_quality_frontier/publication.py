"""Index original evidence; keep oversized raw vectors on the original server."""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):
            h.update(block)
    return h.hexdigest()


def package(run):
    run=Path(run).resolve()
    generated={'publication_checksums.json','publication_manifest.json','publication_summary.json','RAW_RECORDS.md','.gitignore'}
    files=[p for p in run.rglob('*') if p.is_file() and p.name not in generated]
    sizes={p:p.stat().st_size for p in files}
    total=sum(sizes.values())
    kept=total
    ignored=[]
    # Always retain every completed scalar quality/seed/cost record and job
    # result. Only dense replay vectors may be externalized, without deletion.
    for path in sorted((p for p in files if p.name=='trials.jsonl.gz'),key=lambda p:sizes[p],reverse=True):
        if kept<=90*1024**2: break
        ignored.append(path);kept-=sizes[path]
    if kept>95*1024**2:
        raise RuntimeError('Compact non-vector evidence exceeds publication budget; preserve it and split/archive explicitly')
    if ignored:
        (run/'.gitignore').write_text('# Original dense vectors remain on this server; hashes and exact replay metadata are published.\n'+
                                    '\n'.join('/'+str(p.relative_to(run)) for p in ignored)+'\n')
    ignored_set=set(ignored)
    index={str(p.relative_to(run)):dict(bytes=sizes[p],sha256=digest(p),published=p not in ignored_set) for p in sorted(files)}
    (run/'publication_checksums.json').write_text(json.dumps(index,indent=2)+'\n')
    (run/'publication_manifest.json').write_text(json.dumps(dict(
        generated_at=datetime.now().astimezone().isoformat(),raw_total_bytes=total,
        compact_evidence_bytes_before_index=kept,externalized_dense_records=len(ignored),
        originals_deleted=False,externalized_files=[str(p.relative_to(run)) for p in ignored],
        scalar_metrics_and_all_job_results_published=True,
        limits=dict(new_raw_bytes=5*1024**3,compact_bytes=100*1024**2)),indent=2)+'\n')
    lines=['# Raw records and reproduction','',
        'All original run files remain on this server. `publication_checksums.json` records every original file SHA256, size and publication flag.',
        'Per-trial scalar metrics, seeds, semantic stream hashes, all job summaries and negative outcomes are included in Git.',
        'Dense output/gold/residual vectors are losslessly compressed in `trials.jsonl.gz`; files exceeding the compact publication budget remain at the original server paths below.',
        'No raw file or prior run is deleted. Fixed namespaces, original per-trial seeds, compiler/source hashes and job.json reproduce the same trials; this is replay, not fresh sampling.','',
        'To replay one job using the frozen backend source/compiler, build via `src.backend.prepare`, load its saved `job.json`, and call `src.backend.run_job(job, NEW_OUTPUT_DIRECTORY)`. Never overwrite the archived output.',
        'The campaign `./run.sh` starts a new bounded invocation. Its auto-selected later profiles may vary only if input code/results change; use the saved frozen plans for exact job replay.','']
    if ignored:
        lines += ['| Server path | Bytes | SHA256 |','|---|---:|---|']
        lines += [f'| `{p}` | {sizes[p]} | `{index[str(p.relative_to(run))]["sha256"]}` |' for p in ignored]
    else:
        lines += ['All dense records fit in the compact publication budget and are included in this publication.']
    (run/'RAW_RECORDS.md').write_text('\n'.join(lines)+'\n')
    return dict(raw_total_bytes=total,compact_bytes=kept,externalized=len(ignored),indexed_files=len(index))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run',type=Path)
    args=parser.parse_args()
    print(json.dumps(package(args.run)))
