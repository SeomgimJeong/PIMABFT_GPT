#!/usr/bin/env python3
"""Copy the SEC60 manual-flow skeleton and connect the new MC-backed RTL.

Large completed results and old generated adapters are excluded. The source
remains maintained in this package; the local workspace uses relative links.
"""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT.parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destination', type=Path, default=BASE / 'Decoder_design/STEP2/SEC60_MC_BUFFER')
    parser.add_argument('--template', type=Path, default=BASE / 'Decoder_design/STEP2/SEC60')
    args = parser.parse_args()
    destination = args.destination.resolve()
    existing = destination.exists()
    if existing and not (destination / 'COPY_ORIGIN.json').is_file():
        raise SystemExit(f'Refusing to change an unrecognized existing workspace: {destination}')
    if existing:
        origin = json.loads((destination / 'COPY_ORIGIN.json').read_text())
        if not origin.get('canonical_source', '').endswith('/pim_sec60_mc_buffer_rtl'):
            raise SystemExit(f'Refusing to change a different source workspace: {destination}')
        template = origin.get('template')
    elif args.template.is_dir():
        shutil.copytree(args.template, destination, symlinks=True,
                        ignore=shutil.ignore_patterns('OUTPUT', 'LATEST*', '__pycache__', '*.svf', '*.log'))
        template = str(args.template.resolve())
    else:
        destination.mkdir(parents=True)
        template = None
    # Only the just-created copy is cleared. An installed workspace retains
    # its manual config, completed results and any added files on refresh.
    if not existing:
        for name in ('RTL', 'generated', 'SYN'):
            path = destination / name
            if path.is_symlink() or path.is_file():
                path.unlink()
            elif path.is_dir():
                shutil.rmtree(path)
    syn = destination / 'SYN'
    syn.mkdir(exist_ok=True)

    def connect(link, target, directory=False):
        relative = os.path.relpath(target, link.parent)
        if link.is_symlink():
            if os.readlink(link) == relative:
                return
            link.unlink()
        elif link.exists():
            raise SystemExit(f'Refusing to replace a manually created file/directory: {link}')
        link.symlink_to(relative, target_is_directory=directory)

    for name, target in [('RTL', ROOT / 'rtl'), ('generated', ROOT / 'generated')]:
        connect(destination / name, target, directory=True)
    for path in sorted((ROOT / 'dc').iterdir()):
        if path.is_file() and not path.name.startswith('.'):
            if path.name == 'config.tcl':
                if not (syn / path.name).exists():
                    shutil.copy2(path, syn / path.name)
            else:
                connect(syn / path.name, path)
    if not (destination / '.gitignore').exists():
        (destination / '.gitignore').write_text('SYN/OUTPUT/\nSYN/LATEST*\n**/__pycache__/\n')
    readme = (
        '# SEC60_MC_BUFFER — MC 버퍼 재사용 디코더\n\n'
        '기존 SEC60 flow의 별도 사본이다. 원본 SEC60과 완료 결과는 유지한다.\n'
        'RTL/generated는 저장소의 새 MC 디코더 소스를 참조한다. SYN/config.tcl은\n'
        '이 작업 폴더 전용 설정 사본이므로 클록/입출력 조건을 직접 바꿀 수 있다.\n\n'
        '```bash\ncd SYN\n./run.synthesis --check\n./run.synthesis\n'
        'less LATEST_COMPLETED/sec60_mc_top.area.rpt\n'
        'less LATEST_COMPLETED/sec60_mc_top.timing.rpt\n'
        './run.open  # X11/display 연결 필요\n```\n\n'
        '기본 조건은 UMC28 SSGWC 0.9V 125C, 5 ns, IO delay 0.1 ns,\n'
        '출력 부하 2 fF이다. `./run.synthesis --period 4`로 한 번만 바꿀 수 있다.\n'
        '각 실행은 SYN/OUTPUT의 새 폴더에 결과·SHA256·실제 설정을 저장한다.\n'
        'STA는 DC 내부의 배치배선 전 분석이며 PrimeTime signoff가 아니다.\n'
        'metrics.json의 NAND2 환산은 실제 라이브러리 STQ_ND2_1 면적을 사용한다.\n'
        'MC의 원본 데이터 버퍼 면적·포트·출력 경로는 이 디코더 면적에 포함되지 않는다.\n'
        '인터페이스 및 검증 범위는 연결된 소스 폴더의 README.md를 참조한다.\n')
    if not (destination / 'README.md').exists():
        (destination / 'README.md').write_text(readme)
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    if not existing:
        origin = {'created_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  'template': template,
                  'excluded_from_copy': ['OUTPUT', 'LATEST*', '__pycache__', '*.svf', '*.log']}
    origin.update(canonical_source=str(ROOT),
                  last_refreshed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  local_config_sha256=sha(syn / 'config.tcl'))
    (destination / 'COPY_ORIGIN.json').write_text(json.dumps(origin, indent=2) + '\n')
    print(destination)


if __name__ == '__main__':
    main()
