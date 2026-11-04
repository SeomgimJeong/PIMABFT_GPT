#!/usr/bin/env python3
"""Synthetic CONTROL-only native INT8 operator gate, separate from real captures."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import torch
from torch_int.nn.linear import W8A8B8O8Linear,W8A8BFP32OFP32Linear


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    torch.set_num_threads(4)
    x=(torch.arange(32*64,dtype=torch.int32).reshape(32,64)%65-32).to(torch.int8)
    w=torch.zeros((64,64),dtype=torch.int8)
    for i in range(64):w[i,(3*i+1)%64]=1;w[i,(3*i+2)%64]=-1
    gold=x.to(torch.int64)@w.to(torch.int64).T
    records=[]
    for cls in (W8A8B8O8Linear,W8A8BFP32OFP32Linear):
        module=cls(64,64).cuda().eval()
        with torch.no_grad():
            module.weight.copy_(w.cuda());module.bias.zero_();module.a.fill_(1)
            if hasattr(module,'b'):module.b.fill_(1)
            actual=module(x.cuda()).cpu()
        expected=gold.to(actual.dtype)
        assert torch.equal(actual,expected),(cls.__name__,(actual.to(torch.float32)-expected.to(torch.float32)).abs().max().item())
        records.append(dict(module_class=cls.__name__,weight_dtype=str(module.weight.dtype),input_dtype=str(x.dtype),
            output_dtype=str(actual.dtype),shape=list(actual.shape),exact_equal=True,scored_elements=actual.numel()))
    result=dict(status='PASS_NATIVE_INT8_OPERATOR_CONTROL',capture_kind='SYNTHETIC_CONTROL_NOT_MODEL_DATA',
        actual_model_forward=False,recorded_at=datetime.now(timezone.utc).isoformat(),
        torch_version=torch.__version__,torch_build_cuda=torch.version.cuda,
        GPU=torch.cuda.get_device_name(0),records=records)
    (a.out/'operator_smoke.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
