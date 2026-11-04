#!/usr/bin/env bash
# Run on the GPU host; Docker credentials are requested interactively, never saved.
set -euo pipefail
WX_HOST_ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
source "$WX_HOST_ROOT/environment/runtime.env"
command_name=${1:-status}
shift || true
case "$command_name" in
  status)
    python3 - "$WX_REMOTE_ROOT" <<'PY'
import json,sys
from pathlib import Path
root=Path(sys.argv[1])
for p in sorted(list((root/'data').glob('pipeline_*/manifest.json'))+list((root/'data').glob('decode_pipeline_*/manifest.json'))):
    d=json.loads(p.read_text())
    print(p.parent.name, d.get('status'), d.get('scope'), d.get('phase','PREFILL_FORWARD'))
    for key,value in d.get('outputs',{}).items():
        q=root/'data'/Path(value).name/'completion.json'
        status=json.loads(q.read_text()).get('status') if q.exists() else 'PENDING'
        print(' ',key,value,status)
for p in sorted((root/'logs').glob('launch_*.exit'))[-5:]:
    print(p.name,'exit='+p.read_text().strip())
PY
    ;;
  run|run-decode)
    scope=${1:-full}; workers=${2:-6}
    [[ "$scope" == full || "$scope" == pilot ]] || { echo 'scope must be full or pilot' >&2; exit 2; }
    [[ "$workers" =~ ^[0-9]+$ ]] && (( workers>=1 && workers<=63 )) || { echo 'workers must be 1..63' >&2; exit 2; }
    stamp=$(date -u +%Y%m%dT%H%M%S_%NZ)
    launch="launch_$stamp"
    runner=run_capture.sh
    if [[ "$command_name" == run-decode ]]; then runner=run_decode.sh; launch="launch_decode_$stamp"; fi
    sudo docker exec -d --user "$WX_RUN_UID:$WX_RUN_GID" -e HOME=/data/.home "$WX_CONTAINER_NAME" \
      bash -c 'bash "/workspace/$4" --scope "$1" --workers "$2" >"/logs/$3.log" 2>&1; rc=$?; printf "%s\n" "$rc" >"/logs/$3.exit"; exit "$rc"' _ "$scope" "$workers" "$launch" "$runner"
    echo "Started detached $scope pipeline: $WX_REMOTE_ROOT/logs/$launch.log"
    echo "Exit status will be saved to $WX_REMOTE_ROOT/logs/$launch.exit"
    ;;
  validate)
    target=${1:?Pass capture directory name, for example capture_full_20261104T091709_350211Z}
    [[ "$target" =~ ^capture_(decode_)?(full|pilot)_[A-Za-z0-9_]+$ ]] || { echo 'Invalid capture directory name' >&2; exit 2; }
    [[ -d "$WX_REMOTE_ROOT/data/$target" ]] || { echo 'Capture directory not found' >&2; exit 2; }
    validator=validate_wx.py
    summarizer=summarize_wx.py
    if [[ "$target" == capture_decode_* ]]; then validator=validate_decode_wx.py; summarizer=none; fi
    sudo docker exec --user "$WX_RUN_UID:$WX_RUN_GID" -e HOME=/data/.home "$WX_CONTAINER_NAME" \
      bash -c 'export PATH=/opt/wx_env/bin:$PATH OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1; python "/workspace/scripts/$2" --input "/data/$1" --full --workers 6 && { [[ "$3" == none ]] || python "/workspace/scripts/$3" --input "/data/$1"; }' _ "$target" "$validator" "$summarizer"
    ;;
  shell)
    exec sudo docker exec -it --user "$WX_RUN_UID:$WX_RUN_GID" -e HOME=/data/.home -e PATH=/opt/wx_env/bin:/usr/local/nvidia/bin:/usr/local/cuda/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin "$WX_CONTAINER_NAME" bash
    ;;
  *) echo 'Usage: host_control.sh {status|run [full|pilot] [workers]|run-decode [full|pilot] [workers]|validate capture_directory|shell}' >&2; exit 2 ;;
esac
