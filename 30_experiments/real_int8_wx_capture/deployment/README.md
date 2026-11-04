# Controller and GPU-server connection configuration

These examples reproduce the existing dedicated workspace. They contain no
passwords. `connection.example.json` describes the controller's SSH/SSHFS link;
`runtime.env.example` describes the dedicated Compose/container paths and GPU.

Existing controller root:
`/home/wjdtjarla4/PIM_ABFT/2026-11-04_real_int8_wx_capture`.
GPU host: `wjdtjarla4@tera.skku.edu`, SSH port `1394`.
The root has the same absolute path on the GPU host, but these are different
filesystems. The controller's `server/` mount exposes the GPU-host root.

## Existing environment

From the repository's `30_experiments/real_int8_wx_capture` directory:

```bash
./remote.sh connect
./remote.sh mount
./remote.sh status
./run.sh full
# Historical prefill pipeline: ./run_prefill.sh full
```

`./run.sh full` starts a new actual decode capture in the existing dedicated
container and detaches it. Wait for any existing GPU capture before starting
another. The current default controller location can be changed by exporting
`WX_LOCAL_ROOT`; prepare its `connection.json` accordingly.

## Recreate the controller link

Use this only when the controller files are absent. Edit copied example paths
for a new checkout/account. Do not replace another workspace's configuration.

```bash
WX_CODE_ROOT="$PWD"
WX_CONTROL_ROOT=/home/wjdtjarla4/PIM_ABFT/2026-11-04_real_int8_wx_capture
mkdir -p "$WX_CONTROL_ROOT/control" "$WX_CONTROL_ROOT/server" "$WX_CONTROL_ROOT/logs"
chmod 700 "$WX_CONTROL_ROOT/control"
cp -n deployment/connection.example.json "$WX_CONTROL_ROOT/connection.json"
ln -s "$WX_CODE_ROOT" "$WX_CONTROL_ROOT/source"
ln -s source/remote.sh "$WX_CONTROL_ROOT/remote.sh"
ln -s source/run.sh "$WX_CONTROL_ROOT/run.sh"
ln -s source/run_prefill.sh "$WX_CONTROL_ROOT/run_prefill.sh"
./remote.sh connect
./remote.sh mount
```

An existing matching symlink need not be recreated. SSH authentication is
interactive when needed, and `sudo docker` can request authentication on the
GPU host. SSHFS runs in a detached process/session. No credentials are stored in
the examples, connection file, launcher or evidence.

## Recreate a dedicated GPU container

Use a new root/project/container name when creating an additional environment.
Prepare its `workspace`, `models`, `data`, `logs`, `environment` directories on
the GPU server; copy this code into `workspace` excluding caches, `vendor`, and
`__pycache__`. Put the edited `runtime.env.example` in
`environment/runtime.env` and `compose.yaml` in `environment/compose.yaml`.
Make the data/model directories writable by the intended runtime UID/GID.

On the GPU host, with the chosen root as the working directory:

```bash
sudo docker compose --env-file environment/runtime.env \
  -f environment/compose.yaml config
sudo docker compose --env-file environment/runtime.env \
  -f environment/compose.yaml up -d capture
# Substitute the new container name if creating an additional environment.
sudo docker exec wjdtjarla4_wx_opt67b_20261104 bash /workspace/bootstrap.sh
```

The pinned image, Python/Conda lock, source commits and native architecture
settings are documented in `../README.md`. The actual successful environment
records are in the published metadata archive under `environment/`.
`host_control.sh` runs captures as `WX_RUN_UID:WX_RUN_GID` with HOME inside the
dedicated data directory. It uses no privileged mode or host driver changes.
