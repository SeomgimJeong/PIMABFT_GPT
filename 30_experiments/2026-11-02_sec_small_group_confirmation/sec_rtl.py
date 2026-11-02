"""Matched SEC g2/g4 circuits; exact current-tool reuse or fresh synthesis."""
from __future__ import annotations
import json
from pathlib import Path
from sec_runtime import HERE, plan, rtl, save, sha, timing

PREVIOUS = HERE.parent/'runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/rtl'

def reuse(directory, g, pipelined, tool):
    old = PREVIOUS/f'g{g}_t1_{"pipelined" if pipelined else "shared"}'
    names = ['service.sv', 'spec.json', 'validation.json', 'calibration.json', 'synthesis.json', 'netlist.json', 'synthesis.log']
    if any(not (old/name).is_file() for name in names):
        return None
    load = lambda name:json.loads((old/name).read_text())
    source = sha(directory/'service.sv')
    if source != sha(old/'service.sv') or load('spec.json') != json.loads((directory/'spec.json').read_text()):
        return None
    area, check, cal = (load(name) for name in ('synthesis.json', 'validation.json', 'calibration.json'))
    # Historical SEC reuse had an unrecorded original executable/WASM identity.
    # A current-tool inventory written during that reuse cannot retroactively
    # certify the original netlist. Require a genuinely fresh measured synthesis.
    if area.get('status') != 'PASS_GENERIC' or area.get('new_synthesis_performed') is not True:
        return None
    if check['status'] != 'PASS' or cal['status'] != 'PASS_FUNCTIONAL_CYCLE_CALIBRATION':
        return None
    if any(x.get('source_sha256') != source for x in (area, check, cal)):
        return None
    prior = area.get('current_tool', {})
    for field in ('executable_sha256', 'WASM_sha256', 'full_version', 'synthesis_recipe'):
        if prior.get(field) != tool.get(field):
            return None
    if not prior.get('executable_sha256') or ('yowasp' in tool.get('executable', '') and not prior.get('WASM_sha256')):
        return None
    if area['tool_command'] != [tool['executable'], '-p', rtl.SYNTH_SCRIPT]:
        return None
    assert sha(old/'netlist.json') == area['netlist_sha256']
    net = load('netlist.json'); counts = {}
    def walk(name):
        for cell in net['modules'][name]['cells'].values():
            kind = cell['type']
            if kind == '$scopeinfo':
                continue
            if kind in net['modules']:
                walk(kind)
            else:
                counts[kind] = counts.get(kind, 0)+1
    walk('service_top')
    assert counts == area['generic_cell_histogram'] and sum(counts.values()) == area['generic_one_bit_cells']
    return dict(area, status='REUSED_EXACT_SV_SPEC_TOOL_AND_NETLIST', new_synthesis_performed=False,
        reuse_basis='regenerated SV and entire spec; exact fresh-synthesis recipe/executable/WASM/version; original netlist hash and recursive primitive recount',
        original_receipts={name:dict(path=str(old/name), sha256=sha(old/name)) for name in names},
        netlist_reference=str(old/'netlist.json'), wall_seconds_cap=None)

def run(root, config, profiles):
    root = Path(root); out = root/'rtl'; out.mkdir()
    exe, _, tool = rtl.tool_details()
    save(out/'tool_inventory.json', tool, exclusive=True)
    if not exe:
        raise RuntimeError('Yosys unavailable; explicit RTL failure retained; no fabricated area')
    assert all(p['t'] == 1 and p['code'] == 'SEC' for p in profiles)
    results, rows = [], []
    for g in config['g_candidates']:
        for pipelined in (True, False):
            directory = out/f'g{g}_t1_{"pipelined" if pipelined else "shared"}'
            # The qualified helper uses finite defaults for elapsed arithmetic;
            # sec_runtime removes its actual subprocess wall-clock timeouts.
            check = rtl.validate(directory, g, 1, 40, 16, pipelined)
            calibration = rtl.calibrate(directory)
            assert check['status'] == 'PASS' and calibration['status'] == 'PASS_FUNCTIONAL_CYCLE_CALIBRATION'
            area = reuse(directory, g, pipelined, tool)
            if area is None:
                area = rtl.synthesize(directory, timeout=None)
            assert area['status'] in ('PASS_GENERIC', 'REUSED_EXACT_SV_SPEC_TOOL_AND_NETLIST'), area
            save(directory/'synthesis.json', area)
            spec = json.loads((directory/'spec.json').read_text())
            for p in (p for p in profiles if p['g'] == g):
                assert spec['matrix_sha256'] == p['code_hash'] and spec['code_variant'] == p['code_variant']
                import codes
                assert max(codes.describe(g, 1)['root_role_bits']) <= 40
                rows.append(dict(profile_key=plan.digest(p), g=g, L=p['L'], t=1, code='SEC',
                    matrix_sha256=p['code_hash'], code_variant=p['code_variant'],
                    source_sha256=sha(directory/'service.sv'),
                    scenario_id='rtl_ring_pipelined_v1_q16' if pipelined else 'rtl_ring_shared_v1_q16',
                    status=area['status'], generic_one_bit_cells=area['generic_one_bit_cells'],
                    register_cells=area.get('register_cells'), component_cell_histograms=area.get('component_cell_histograms'),
                    style=spec['style'], transport_word_width=40, queue_entries=16,
                    area_match_status='MATCHED_DIGITAL_SERVICE_ONLY_EXTERNAL_PUM_INTERFACES_MODEL',
                    netlist_sha256=area['netlist_sha256'], source_path=str(directory),
                    new_synthesis_performed=area.get('new_synthesis_performed', True),
                    technology_corner='GENERIC_NO_PDK', cell_area_um2='UNAVAILABLE',
                    achieved_clock_MHz='UNAVAILABLE', joint_latency_area_certificate=False,
                    calibration_status=calibration['status']))
            results.append(dict(g=g, t=1, pipelined=pipelined, validation=check,
                                calibration=calibration, synthesis=area, path=str(directory)))
    assert len(results) == 2*len(config['g_candidates'])
    timing.write_csv(out/'area.csv', rows)
    receipt = dict(status='DONE_GENERIC', strength='SEC', results=results, area_rows=rows,
        wall_seconds_cap=None, aggregate_RAM_cap_bytes=None, new_MC_samples=0,
        physical_area='UNAVAILABLE_NO_PDK', achieved_frequency='UNAVAILABLE',
        reuse_policy='old reused-SEC netlists with unrecorded historical tool/WASM are resynthesized')
    save(out/'receipt.json', receipt, exclusive=True)
    return receipt
