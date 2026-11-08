"""Declared per-MAT halves, L12 8+4 leaves and online tile-order frontier."""
from __future__ import annotations
from dataclasses import dataclass
from collections import Counter
import json
from pathlib import Path
from piec_fixture import SOURCE_BITS,object_hash

@dataclass(frozen=True)
class Node:
    start:int
    terms:int
    checked:bool
    children:tuple=()

def build(N=4096,L=4):
    if N<1 or L not in (1,2,4,8,12):raise ValueError('positive N and L1/2/4/8/12 required')
    nodes={}
    def leaf(start):
        key=(start,1);nodes[key]=Node(start,1,False);return key
    def merge(a,b,checked):
        assert a[0]+a[1]==b[0]
        key=(a[0],a[1]+b[1]);assert key not in nodes
        nodes[key]=Node(*key,checked,(a,b));return key
    def reduce(values,checked):
        while len(values)>1:
            values=[merge(values[i],values[i+1],checked) if i+1<len(values) else values[i]
                    for i in range(0,len(values),2)]
        return values[0]
    H=120 if L==12 else 128;T=H*2;tile_roots=[]
    for start in range(0,N,T):
        halves=[]
        for half in range(start,min(start+T,N),H):
            end=min(half+H,N);blocks=[]
            for k in range(half,end,L):
                stop=min(k+L,end);root=reduce([leaf(j) for j in range(k,stop)],False)
                old=nodes[root];nodes[root]=Node(old.start,old.terms,True,old.children)
                blocks.append(root)
            halves.append(reduce(blocks,True))
        tile_roots.append(reduce(halves,True))
    frontier={};peak=0
    for root in tile_roots:
        order=0
        while order in frontier:
            root=merge(frontier.pop(order),root,True);order+=1
        frontier[order]=root;peak=max(peak,len(frontier))
    roots=[frontier[o] for o in sorted(frontier,reverse=True)];root=roots[0]
    for right in roots[1:]:root=merge(root,right,True)
    assert root==(0,N) and len(nodes)==2*N-1
    return nodes,root,peak

def manifest(N=4096,M=4096,L=4):
    nodes,root,peak=build(N,L);checked=[]
    for key in sorted(nodes):
        n=nodes[key]
        if n.checked:
            # First-check nodes hide their below-L primitive children from the
            # checkpoint graph, but those children remain in arithmetic_graph.
            first=not any(nodes[c].checked for c in n.children)
            checked.append(dict(start=n.start,terms=n.terms,children=[] if first else list(n.children)))
    groups=(M+3)//4;arithmetic=[dict(start=n.start,terms=n.terms,checked=n.checked,children=list(n.children)) for n in (nodes[k] for k in sorted(nodes))]
    payload=groups*sum(sum(b+8+(n['terms']-1).bit_length() for b in SOURCE_BITS) for n in checked)
    return dict(schema='piec_lowered_logical_DAG_v1',scope='REFERENCE_GRAPH_NOT_NATIVE_COMMAND_EXECUTION',
        M=M,N=N,L=L,root=list(root),arithmetic_nodes_per_stream=len(nodes),
        scalar_product_leaves_per_stream=N,arithmetic_binary_adds_per_stream=N-1,
        checkpoint_nodes_per_group=len(checked),checkpoint_nodes_entire_GEMV=groups*len(checked),
        graph_shape_sha256=object_hash(checked),arithmetic_graph_sha256=object_hash(arithmetic),
        logical_capture_bits=payload,checked_span_histogram=dict(Counter(n['terms'] for n in checked)),
        retained_tile_frontier_peak=peak,temporal_order='equal tile counts, oldest-to-newest final fold',
        L12_first_leaf_arithmetic='adjacent pairwise12=>8+4; final4 tail checked' if L==12 else None,
        checkpoint_graph=checked,arithmetic_graph=arithmetic)

def validate_dags(root):
    reference=json.loads((Path(root)/'validation/static_preflight.json').read_text())
    results=[]
    for L in (4,8,12):
        value=manifest(L=L);expected=next(x for x in reference['variants'] if x['L']==L)['checkpoint_DAG']
        assert value['graph_shape_sha256']==expected['graph_shape_sha256']
        assert value['checkpoint_nodes_entire_GEMV']==expected['checkpoint_nodes_per_GEMV']
        assert value['logical_capture_bits']==expected['logical_capture_bits']
        # Reconstruct one tuple numerically from every arithmetic leaf and ADD;
        # compare separately with direct integer dot, never inject the gold.
        nodes,key,_=build(4096,L);values={}
        from piec_fixture import K
        for k in sorted(nodes,key=lambda x:x[1]):
            n=nodes[k]
            if not n.children:
                x=(7*n.start+3)%256-128;W=[(17*j+13*n.start+11)%256-128 for j in range(4)]
                R=[sum(a*b for a,b in zip(row,W)) for row in K];v=tuple(a*x for a in W+R)
            else:v=tuple(a+b for a,b in zip(values[n.children[0]],values[n.children[1]]))
            assert all(-(1<<(b+8+(n.terms-1).bit_length()-1))<=a<(1<<(b+8+(n.terms-1).bit_length()-1)) for a,b in zip(v,SOURCE_BITS))
            if n.checked:assert list(v[4:])==[sum(a*b for a,b in zip(row,v[:4])) for row in K]
            values[k]=v
        golden=tuple(sum(((17*j+13*k+11)%256-128)*((7*k+3)%256-128) for k in range(4096)) for j in range(4))
        assert values[key][:4]==golden
        for N in (1,3,4,5,12,16,17,127,128,129,239,240,241,3001,4095):
            tiny,root_key,_=build(N,L);assert root_key==(0,N) and len(tiny)==2*N-1
            leaves=sorted(k[0] for k,n in tiny.items() if not n.children);assert leaves==list(range(N))
        results.append({k:v for k,v in value.items() if k not in ('checkpoint_graph','arithmetic_graph')})
    return dict(status='PASS_INDEPENDENT_FULL_ARITHMETIC_AND_CHECKPOINT_DAGS',native_gem5=False,
                monte_carlo=False,plans=results,tail_shapes_tested_per_L=15)
