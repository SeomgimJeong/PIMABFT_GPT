#!/usr/bin/env python3
"""Verify recalculated workbook caches against every generated CSV value."""
import csv
import hashlib
import json
import math
from pathlib import Path

from openpyxl import load_workbook

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'output/spreadsheet'


def main():
    f=OUT/'PIM_all_results.xlsx'
    values=load_workbook(f,data_only=True,read_only=True)
    formulas=load_workbook(f,data_only=False,read_only=True)
    cells=count=0
    for sheet,source,expected in [('ErrorRates','retry_error_rates.csv',1008),('L2Quality','retry_l2_quality.csv',1008),
                                  ('RetryCosts','retry_costs.csv',1008),('PriorMeans','prior_mean_l2.csv',1728)]:
        with (OUT/source).open() as stream:
            reader=csv.DictReader(stream); fields=reader.fieldnames;rows=list(reader)
        ws=values[sheet];fs=formulas[sheet]
        assert len(rows)==expected and ws.max_row==expected+1,(sheet,len(rows),ws.max_row)
        assert [c.value for c in next(ws.iter_rows())]==fields
        for row,saved,formula_row in zip(rows,ws.iter_rows(min_row=2),fs.iter_rows(min_row=2)):
            for key,c,fc in zip(fields,saved,formula_row):
                wanted=row[key]; actual=c.value
                assert c.data_type!='e',(sheet,c.coordinate,actual)
                if wanted=='':assert actual in ('',None),(sheet,c.coordinate,wanted,actual)
                else:
                    try:number=float(wanted)
                    except ValueError:assert str(actual)==wanted,(sheet,c.coordinate,wanted,actual)
                    else:
                        assert math.isclose(float(actual),number,rel_tol=3e-12,abs_tol=1e-22),(sheet,c.coordinate,wanted,actual)
                if fc.data_type=='f':
                    assert actual is not None,(sheet,c.coordinate,'uncached formula')
                    count+=1
                cells+=1
    assert count>=15000,count
    receipt=dict(status='PASS',workbook_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
                 worksheet_count=len(values.sheetnames),compared_values=cells,cached_formulas_verified=count,
                 current_rows_per_metric=1008,prior_mean_rows=1728,
                 missing_retry_mean_L2='NOT_RECORDED',formula_errors=0)
    (OUT/'WORKBOOK_VERIFICATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))


if __name__=='__main__':main()
