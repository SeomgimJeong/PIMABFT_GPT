#!/usr/bin/env python3
"""Synthetic native M=1 kernel controls; these are never model operands."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import numpy as np
import torch
from torch_int.nn.linear import W8A8B8O8Linear, W8A8BFP32OFP32Linear


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args();args.out.mkdir(parents=True,exist_ok=False)
    report=dict(schema='decode_native_control_v1',capture_kind='SYNTHETIC_CONTROL_NOT_MODEL_DATA',actual_model_forward=False,status='RUNNING',linear_cases=[],timestamp=datetime.now(timezone.utc).isoformat())
    try:
        for dimension in (64,4096):
            weight=np.zeros((dimension,dimension),dtype=np.int8)
            rows=np.arange(dimension);weight[rows,(rows*7+3)%dimension]=1;weight[rows,(rows*7+8)%dimension]=-1
            x=((np.arange(dimension)%5)-2).astype(np.int8).reshape(1,1,dimension)
            expected=x.reshape(1,dimension).astype(np.int64)@weight.astype(np.int64).T
            for cls in (W8A8B8O8Linear,W8A8BFP32OFP32Linear):
                layer=cls(dimension,dimension).cuda();layer.weight.copy_(torch.from_numpy(weight).cuda());layer.bias.zero_();layer.a.fill_(1)
                if hasattr(layer,'b'):layer.b.fill_(1)
                actual=layer(torch.from_numpy(x).cuda()).detach().cpu().numpy()
                assert actual.shape==(1,1,dimension)
                assert np.array_equal(actual.reshape(1,dimension).astype(np.int64),expected)
                report['linear_cases'].append(dict(class_name=cls.__name__,input_shape=list(x.shape),weight_shape=list(weight.shape),output_shape=list(actual.shape),compared_values=actual.size,exact_match=True))
                del layer
        from decode_adapter import alignment_control
        report['attention_alignment']=alignment_control(device='cuda:0')
        assert report['attention_alignment']['status']=='PASS_NATIVE_ATTENTION_ALIGNMENT_CONTROL'
        report['status']='PASS'
    except BaseException as error:
        report.update(status='FAILED',error=type(error).__name__+': '+str(error));raise
    finally:
        report['source_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        (args.out/'control.json').write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps(report,sort_keys=True),flush=True)


if __name__=='__main__':main()
