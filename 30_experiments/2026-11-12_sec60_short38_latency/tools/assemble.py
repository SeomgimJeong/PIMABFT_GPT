#!/usr/bin/env python3
"""Assemble a fixed RTL candidate once; never copy sources for each run."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

REPO = Path(__file__).resolve().parents[3]
BASE = REPO/'source_code/PIM/pim_sec60_short38_rtl'
CANDIDATES = REPO/'source_code/PIM/pim_sec60_short38_latency_rtl'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name', required=True)
    p.add_argument('--frontend', default='baseline', choices=('baseline','csa_registered','csa_comb_final','csa_narrow_registered','csa_narrow_comb_final','early_normal_registered','narrow_early_normal_registered','early_normal_prefix_registered'))
    p.add_argument('--backend', required=True, choices=('merged_abs_multiples','direct_candidate','signed_direct_candidate','signed_direct_bypass','signed_multiples','signed_multiples_bypass','csa_direction_bypass','signed_direct_bypass_dc','signed_multiples_bypass_dc','csa_direction_bypass_dc','csa_direction_retime_bypass_dc'))
    p.add_argument('--state-index',action='store_true',help='isolate address-mux optimization; preserve error-recovery registers')
    p.add_argument('--state-response',action='store_true',help='select early response data by CHECK state, offvalid fields are unused')
    args = p.parse_args()
    out = CANDIDATES/'candidates'/args.name
    if out.exists():
        p.error('candidate exists; frozen source is preserved')
    out.mkdir(parents=True)
    top = (BASE/'sec60_fast_top.sv').read_text()
    top = top.replace('wire corrector_active = state_q == CORRECT;',
                      'wire corrector_active = state_q == CORRECT;\n    // Permit the candidate read at the corrector input acceptance edge.\n    wire corrector_launch = corrector_active || corrector_req;')
    top = top.replace('rst_n && corrector_active && corrector_raw_req_valid',
                      'rst_n && corrector_launch && corrector_raw_req_valid')
    top = top.replace('.raw_req_ready(corrector_active && raw_req_ready)',
                      '.raw_req_ready(corrector_launch && raw_req_ready)')
    fused = args.frontend in ('csa_comb_final','csa_narrow_comb_final')
    if fused:
        top = top.replace('wire immediate_valid = state_q == CHECK && syndrome_valid && simple_syndrome;',
                          "wire immediate_valid = 1'b0; // Normal responses are registered at C1.")
        top = top.replace('state_q <= rsp_ready ? IDLE : HOLD;', 'state_q <= HOLD;')
        top = top.replace('// At this edge the bypass response has either already\n                        // been consumed, or must be retained after valid drops.',
                          '// The combinational final syndrome is captured here.\n                        // Expose a registered normal response after this edge.')
    early_normal=args.frontend in ('early_normal_registered','narrow_early_normal_registered','early_normal_prefix_registered')
    if early_normal:
        top=top.replace('wire syndrome_valid, zero0, zero1;',
            'wire syndrome_valid, zero0, zero1;\n    reg registered_stage_owned;\n    wire early_valid, early_zero0, early_zero1;\n    wire signed [40:0] early_s0, early_s1;\n    wire early_simple = early_zero0 || early_zero1;')
        top=top.replace('wire corrector_req = state_q == CHECK && syndrome_valid && !simple_syndrome;',
            'wire corrector_req = state_q == CHECK && registered_stage_owned && syndrome_valid && !simple_syndrome;')
        top=top.replace('wire immediate_valid = state_q == CHECK && syndrome_valid && simple_syndrome;',
                        'wire immediate_valid = state_q == CHECK && early_valid && early_simple;')
        top=top.replace('wire [1:0] immediate_status = zero0 && zero1 ? PASS : CHECK_CANDIDATE;',
                        'wire [1:0] immediate_status = early_zero0 && early_zero1 ? PASS : CHECK_CANDIDATE;')
        top=top.replace('immediate_valid ? syndrome0 : syndrome0_q','immediate_valid ? early_s0 : syndrome0_q')
        top=top.replace('immediate_valid ? syndrome1 : syndrome1_q','immediate_valid ? early_s1 : syndrome1_q')
        top=top.replace('.out_zero0(zero0), .out_zero1(zero1));',
            '.out_zero0(zero0), .out_zero1(zero1),\n        .early_valid(early_valid), .early_s0(early_s0), .early_s1(early_s1),\n        .early_zero0(early_zero0), .early_zero1(early_zero1));')
        start=top.index('                CHECK: if (syndrome_valid) begin')
        end=top.index('                CORRECT: if (corrector_valid',start)
        top=top[:start]+'''                CHECK: begin
                    if (early_valid && early_simple) begin
                        // Normal response can retire at C1. If blocked, retain
                        // the same syndrome/status before the leaves overwrite.
                        syndrome0_q <= early_s0;
                        syndrome1_q <= early_s1;
                        held_status_q <= immediate_status;
                        state_q <= rsp_ready ? IDLE : HOLD;
                    end else if (registered_stage_owned && syndrome_valid && !simple_syndrome && corrector_ready) begin
                        // Fault handling retains the registered C1 syndrome.
                        // Explicit age qualification prevents a preceding
                        // group's registered stage from launching this child.
                        syndrome0_q <= syndrome0;
                        syndrome1_q <= syndrome1;
                        state_q <= CORRECT;
                    end
                end
'''+top[end:]
        top=top.replace("            held_status_q <= PASS;", "            held_status_q <= PASS;\n            registered_stage_owned <= 1'b0;")
        top=top.replace('        end else begin\n            case (state_q)',
            "        end else begin\n            if (state_q == CHECK) registered_stage_owned <= 1'b1;\n            case (state_q)")
        top=top.replace('                active_id_q <= req_id;',
            "                active_id_q <= req_id;\n                registered_stage_owned <= 1'b0;")
        if args.state_response:
            top=top.replace('immediate_valid ? early_s0 : syndrome0_q','state_q == CHECK ? early_s0 : syndrome0_q')
            top=top.replace('immediate_valid ? early_s1 : syndrome1_q','state_q == CHECK ? early_s1 : syndrome1_q')
    elif args.state_response:
        p.error('--state-response requires an early-normal frontend')
    top = '// Latency candidate '+args.name+'. Baseline interface and buffer ownership preserved.\n'+top
    # The inherited baseline header is a provenance note, not candidate latency.
    top = top.replace('// Leaves are captured at accepted edge C0; the normal verdict is visible at\n// C1. Healthy initiation interval is two cycles. A correctable DATA response\n// is visible at C5 with a one-cycle candidate read and no external stalls.',
                      '// Leaves are captured at accepted edge C0. Normal verdict remains C1,\n// healthy initiation interval remains two cycles. Corrected latency is measured\n// by the independent regression with one-cycle candidate memory service.')
    top = top.replace('// Fixed selection: parallel corrector, unsigned35 magnitudes/38-bit products,\n// EARLY_READ=1, MATCH_PIPE=0, REGISTER_ZERO=0, LEAF_CSA=0, SHORT_SUM=1.',
                      '// The new frontend/backend selection is fixed by this candidate directory.\n// Exact signed41 syndromes and the canonical max-8 mapping are unchanged.')
    if early_normal:
        top=top.replace('// Leaves are captured at accepted edge C0. Normal verdict remains C1,\n// healthy initiation interval remains two cycles. Corrected latency is measured\n// by the independent regression with one-cycle candidate memory service.',
            '// Leaves are captured at accepted edge C0. Normal response is combinational\n// during that cycle and retires at C1; healthy II is one cycle. Never interpret\n// first-valid cycle0 as zero physical delay. Faults use the registered syndrome.')
    (out/'sec60_fast_top.sv').write_text(top)
    frontend = (BASE if args.frontend=='baseline' else CANDIDATES/'frontend_candidates'/args.frontend)/'sec60_fast_syndrome.sv'
    backend = CANDIDATES/'backend_candidates'/args.backend/'sec60_parallel_corrector.sv'
    for source in (frontend,backend,BASE/'sec60_coeffs.vh'):
        shutil.copy2(source,out/source.name)
    if args.state_index:
        path=out/'sec60_parallel_corrector.sv'
        text=path.read_text()
        original='assign raw_req_index=early_request ? selected_index : patch_index;'
        assert original in text, 'unrecognized address mux spelling'
        text=text.replace(original,'// Index is meaningful only when raw_req_valid; keep valid logic off its mux.\n    assign raw_req_index=state_q==IDLE ? selected_index : patch_index;')
        path.write_text(text)
    meta = dict(name=args.name, frontend=args.frontend, backend=args.backend,
                state_only_address_mux=args.state_index,
                state_only_response_data_mux=args.state_response,
                early_normal_only_bypass=early_normal,
                normal_registered_even_when_frontend_comb=fused,
                files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir())})
    evidence = REPO/'30_experiments/2026-11-12_sec60_short38_latency/assemblies'
    evidence.mkdir(exist_ok=True)
    (evidence/(args.name+'.json')).write_text(json.dumps(meta,indent=2)+'\n')
    print(out)


if __name__=='__main__':
    main()
