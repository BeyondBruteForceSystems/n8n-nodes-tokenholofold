"""Compare two sets of reviewer receipts against a predeclared list of cases. Python 3.9+."""
import argparse
import hashlib
import json
from pathlib import Path

def sha(value):
    raw=json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    return hashlib.sha256(raw).hexdigest()

def keyed(rows):
    out={}
    for row in rows:
        key=row['case_id']
        if not isinstance(key,str) or not key or key in out:
            raise ValueError('Each case needs one distinct nonempty ID per file')
        out[key]=row
    return out

def normal_result(result):
    if result.get('released') is True and isinstance(result.get('report'),dict):
        return {'released':True,'report':result['report']}
    if result.get('released') is False and 'proof' not in result and 'report' not in result:
        return {'released':False}
    raise ValueError('Incomplete result or a release on a denied request')

def same_binding(row,case):
    return all(row.get(field)==case[field] for field in ('input_sha256','permission_sha256')) and bool(row.get('execution_ref'))

def compare(cases,base,trial):
    cases,base,trial=keyed(cases),keyed(base),keyed(trial)
    if not cases or (set(base)|set(trial))-set(cases):
        raise ValueError('Expected a declared nonempty set of cases')
    matched=[]
    excluded=[]
    for key,case in cases.items():
        if not all(isinstance(case.get(f),str) and len(case[f])==64 and all(c in '0123456789abcdef' for c in case[f]) for f in ('input_sha256','permission_sha256')):
            raise ValueError('A case requires the input and permission digests')
        a,b=base.get(key),trial.get(key)
        if not a or not b:
            excluded.append({'case':key,'reason':'missing arm'})
            continue
        if not all(same_binding(row,case) for row in (a,b)):
            excluded.append({'case':key,'reason':'input, authority or execution receipt differs'})
            continue
        try:
            outputs=[normal_result(row['result']) for row in (a,b)]
        except (KeyError,ValueError,TypeError):
            outputs=[]
        if outputs!=[case['expected'],case['expected']]:
            excluded.append({'case':key,'reason':'outcome differs from the expected decision or file report'})
            continue
        if case['expected']['released']:
            proof=b['result'].get('proof')
            if not isinstance(proof,dict) or proof.get('report')!='sha256:'+sha(case['expected']['report']) or not proof.get('context') or not proof.get('authority'):
                excluded.append({'case':key,'reason':'missing bound TokenHoloFold report proof'})
                continue
        matched.append((a,b))
    metrics={}
    for field in ('provider_calls','input_tokens','output_tokens','elapsed_ms','all_in_cost_micro_gbp'):
        totals=[0,0]
        measured=0
        for pair in matched:
            values=[x.get(field) for x in pair]
            if not all(type(v) is int and v>=0 for v in values):
                continue
            if field=='all_in_cost_micro_gbp' and not all(x.get('cost_evidence_ref') for x in pair):
                continue
            if field=='elapsed_ms' and not (pair[0].get('timing_scope') and pair[0]['timing_scope']==pair[1].get('timing_scope')):
                continue
            for i in range(2):totals[i]+=values[i]
            measured+=1
        full=measured==len(cases)
        metrics[field]={'pairs_measured':measured,'baseline_on_measured_pairs':totals[0] if measured else None,
            'trial_on_measured_pairs':totals[1] if measured else None,
            'difference_on_measured_pairs':totals[0]-totals[1] if measured else None,
            'full_trial_difference':totals[0]-totals[1] if full else None}
    return {'declared_cases':len(cases),'matched_outcomes':len(matched),'excluded':excluded,'metrics':metrics,
        'bbf_trial_fee_gbp':0,'automatic_charge':False}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('cases','usual_workflow','tokenholofold'):p.add_argument(name,type=Path)
    args=p.parse_args()
    print(json.dumps(compare(*(json.loads(x.read_bytes()) for x in (args.cases,args.usual_workflow,args.tokenholofold))),indent=2))
