#!/usr/bin/env bash
# Local control of the isolated GPU workspace. No password is stored here.
set -euo pipefail
WX_LOCAL_ROOT=${WX_LOCAL_ROOT:-/home/wjdtjarla4/PIM_ABFT/2026-11-04_real_int8_wx_capture}
config="$WX_LOCAL_ROOT/connection.json"
[[ -f "$config" ]] || { echo "Missing connection configuration: $config" >&2; exit 1; }
mapfile -t fields < <(python3 - "$config" <<'PY'
import json,sys
c=json.load(open(sys.argv[1]))
for k in ['host','port','user','remote_root','local_mount','control_socket']:
    print(c[k])
PY
)
host=${fields[0]}; port=${fields[1]}; account=${fields[2]}; remote_root=${fields[3]}; mount_root=${fields[4]}; socket=${fields[5]}
# These values become part of a remote command; reject shell metacharacters.
[[ "$remote_root" =~ ^/[A-Za-z0-9_./-]+$ ]] || exit 2
ssh_args=(-S "$socket" -p "$port" -o ServerAliveInterval=30 -o ServerAliveCountMax=3)
connect() {
  if ssh "${ssh_args[@]}" -O check "$account@$host" >/dev/null 2>&1; then return; fi
  mkdir -p "$(dirname -- "$socket")"
  chmod 700 "$(dirname -- "$socket")"
  ssh -M "${ssh_args[@]}" -o ControlPersist=8h -fN "$account@$host"
}
action=${1:-status}
shift || true
case "$action" in
  connect) connect ;;
  mount)
    connect
    if findmnt -rn -M "$mount_root" >/dev/null; then
      if timeout 5 stat "$mount_root/environment/runtime.env" >/dev/null 2>&1; then echo "Already mounted: $mount_root"; exit 0; fi
      fusermount -u "$mount_root"
    fi
    mkdir -p "$mount_root" "$WX_LOCAL_ROOT/logs"
    nohup setsid sshfs -f -p "$port" -o "ssh_command=ssh -S $socket" -o idmap=user -o reconnect -o dir_cache=no -o attr_timeout=1 -o entry_timeout=1 \
      -o ServerAliveInterval=30 -o ServerAliveCountMax=3 "$account@$host:$remote_root" "$mount_root" \
      >"$WX_LOCAL_ROOT/logs/sshfs.log" 2>&1 </dev/null &
    for _ in 1 2 3 4 5; do
      if findmnt -rn -M "$mount_root" >/dev/null && timeout 5 stat "$mount_root/environment/runtime.env" >/dev/null 2>&1; then echo "Mounted: $mount_root"; exit 0; fi
      sleep 1
    done
    echo "Mount failed; inspect $WX_LOCAL_ROOT/logs/sshfs.log" >&2; exit 1
    ;;
  status|run|run-decode|validate|shell)
    connect
    remote_command="bash '$remote_root/workspace/host_control.sh' '$action'"
    for arg in "$@"; do
      [[ "$arg" =~ ^[A-Za-z0-9_./-]+$ ]] || { echo 'Invalid argument' >&2; exit 2; }
      remote_command+=" '$arg'"
    done
    if [[ "$action" == status ]]; then exec ssh "${ssh_args[@]}" "$account@$host" "$remote_command"; fi
    exec ssh -t "${ssh_args[@]}" "$account@$host" "$remote_command"
    ;;
  *) echo 'Usage: remote.sh {connect|mount|status|run [full|pilot] [workers]|run-decode [full|pilot] [workers]|validate capture_directory|shell}' >&2; exit 2 ;;
esac
