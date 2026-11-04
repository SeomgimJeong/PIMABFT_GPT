#!/usr/bin/env bash
set -euo pipefail
cd /workspace
export PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
export MAX_JOBS=4 CUDA_HOME=/usr/local/cuda TORCH_CUDA_ARCH_LIST=8.6
if [[ ! -x /opt/wx_env/bin/python ]]; then
  if [[ -f /workspace/conda_explicit.txt ]]; then
    /opt/conda/bin/conda create -p /opt/wx_env --file /workspace/conda_explicit.txt -y
  elif [[ -f /wx_environment/conda_explicit.txt ]]; then
    /opt/conda/bin/conda create -p /opt/wx_env --file /wx_environment/conda_explicit.txt -y
  else
    /opt/conda/bin/conda create -p /opt/wx_env --override-channels -c conda-forge python=3.8 pip=24.0 -y
  fi
fi
export PATH=/opt/wx_env/bin:$PATH
python -c 'import sys,ssl; assert sys.version_info[:2]==(3,8),sys.version'
if ! command -v git >/dev/null; then
  # Build tools are installed only inside this new container. CUDA's old apt
  # repository is not needed for git; keep the already verified CUDA toolchain.
  apt-get update -o Dir::Etc::sourcelist=sources.list -o Dir::Etc::sourceparts=- -o APT::Get::List-Cleanup=0
  DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends git
fi
python -m pip install pip==24.0 setuptools==68.2.2 wheel==0.41.3
python -m pip install 'torch==1.12.1+cu113' --extra-index-url https://download.pytorch.org/whl/cu113
if [[ -f requirements.lock.txt ]]; then
  python -m pip install -r requirements.lock.txt --extra-index-url https://download.pytorch.org/whl/cu113
else
  python -m pip install -r requirements.candidate.txt
fi
python -c 'import torch; assert torch.__version__.startswith("1.12.1"),torch.__version__; assert torch.version.cuda=="11.3"; assert torch.cuda.is_available(); print("TORCH_GPU_READY",torch.cuda.get_device_name(0),torch.cuda.get_device_capability(0))'
mkdir -p vendor
checkout() {
  local name="$1" url="$2" revision="$3"
  if [[ ! -d "vendor/$name/.git" ]]; then
    if [[ -e "vendor/$name" ]]; then echo "Preserve non-Git directory vendor/$name" >&2; exit 1; fi
    git init "vendor/$name"
    git -C "vendor/$name" remote add origin "$url"
    git -C "vendor/$name" fetch --depth 1 origin "$revision"
    git -C "vendor/$name" checkout --detach FETCH_HEAD
  fi
  [[ "$(git -C "vendor/$name" rev-parse HEAD)" == "$revision" ]]
}
checkout smoothquant https://github.com/mit-han-lab/smoothquant.git c61476d728e42ae0d8a35e7e78494edcac3237b5
checkout torch-int https://github.com/Guangxuan-Xiao/torch-int.git 65266db1eadba5ca78941b789803929e6e6c6856
cd vendor/torch-int
git config submodule.submodules/cutlass.url https://github.com/NVIDIA/cutlass.git
git submodule update --init --depth 1 submodules/cutlass
[[ "$(git -C submodules/cutlass rev-parse HEAD)" == c975e2ccbb2dbf13024568b37ffa3498ed0b3aed ]]
export CPATH="${CPATH-}" C_INCLUDE_PATH="${C_INCLUDE_PATH-}" CPLUS_INCLUDE_PATH="${CPLUS_INCLUDE_PATH-}" LD_LIBRARY_PATH="${LD_LIBRARY_PATH-}"
source environment.sh
# CUTLASS is used through its pinned headers. Building every example is not
# required for these CUDA extensions and changes no arithmetic implementation.
python -m pip install --no-deps -e .
cd /workspace/vendor/smoothquant
python -m pip install --no-deps -e .
cd /workspace
python -m pip check
python -m pip freeze > /wx_environment/requirements.actual.txt
/opt/conda/bin/conda list -p /opt/wx_env --explicit > /wx_environment/conda_explicit.txt
python scripts/probe_environment.py --out /wx_environment/environment.json
echo WX_BOOTSTRAP_COMPLETE
