"""Run the candidate in an isolated n8n profile against a disposable, external trial."""
import base64
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time
import urllib.request

IMAGE='n8nio/n8n@sha256:928aece384343f401b41254deb749773ac0eae50a2b9cbd54b130833746d0894'
TARBALL_SHA='07c2f371d399ae5680082bd21ea074a2f869b8d090ea1349e36cf2c327b0d95f'
def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':')).encode()
def run():
    cfg=json.loads(os.environ.pop('THF_QA_SESSION'))
    packed=base64.b64decode(os.environ.pop('THF_QA_PACKAGE'),validate=True)
    assert hashlib.sha256(packed).hexdigest()==TARBALL_SHA
    origin=cfg['origin']
    assert origin.startswith('https://')
    def api(path,data=None):
        req=urllib.request.Request(origin+path,data=canonical(data) if data else None,
            headers={'Authorization':'Bearer '+cfg['key'],'Content-Type':'application/json'})
        with urllib.request.urlopen(req,timeout=30) as r:return json.load(r)
    before=api('/v1/statement')
    assert before['completed_checks'] in (0,3)
    with tempfile.TemporaryDirectory() as tmp:
        area=Path(tmp)
        package=area/'connector.tgz'
        package.write_bytes(packed)
        nodes=area/'profile/.n8n/nodes'
        nodes.mkdir(parents=True)
        subprocess.run(['npm','install','--prefix',str(nodes),'--ignore-scripts','--legacy-peer-deps','--no-fund','--no-audit',str(package)],check=True)
        cred=area/'credential.json'
        cred.write_text(json.dumps([{'id':'thf-external-test','name':'Temporary reviewer test','type':'tokenHoloFoldApi','data':{'serviceOrigin':origin,'apiKey':cfg['key']}}]))
        job=json.loads(Path('examples/release-checks.json').read_bytes())
        job['id']='ThfExternalTrial1'
        for node in job['nodes'][1:]:
            node['credentials']={'tokenHoloFoldApi':{'id':'thf-external-test','name':'Temporary reviewer test'}}
        (area/'workflow.json').write_text(json.dumps(job))
        envs=['N8N_USER_FOLDER=/trial/profile','N8N_DIAGNOSTICS_ENABLED=false','N8N_VERSION_NOTIFICATIONS_ENABLED=false','N8N_TEMPLATES_ENABLED=false','N8N_LICENSE_AUTO_RENEW_ENABLED=false','HOME=/trial']
        command=['docker','run','--rm','--user',f'{os.getuid()}:{os.getgid()}','-v',f'{area}:/trial']
        for value in envs:command+=['-e',value]
        def n8n(*args):
            res=subprocess.run(command+[IMAGE,*args],cwd=area,capture_output=True,text=True,timeout=180)
            if res.returncode:
                raise RuntimeError((res.stdout+' '+res.stderr).replace(cfg['key'],'[redacted]')[-1800:])
            return res.stdout
        n8n('import:credentials','--input','/trial/credential.json')
        cred.unlink()
        n8n('import:workflow','--input','/trial/workflow.json')
        start=time.monotonic()
        stdout=n8n('execute','--id',job['id'],'--rawOutput')
        elapsed=time.monotonic()-start
        data=json.JSONDecoder().raw_decode(stdout[stdout.index('{'):])[0]['data']['resultData']
        if data.get('error'):raise ValueError(str(data['error'].get('message','workflow error')).replace(cfg['key'],'[redacted]'))
        rows=[data['runData'][n['name']][0]['data']['main'][0][0]['json'] for n in job['nodes'][1:]]
        for row in rows[:3]:
            assert hashlib.sha256(canonical(row)).hexdigest()==cfg['expected'][row['job_id']],row['source']
        assert rows[0]['report']['status']=='PASS' and rows[0]['report']['checked']==30
        assert rows[1]['report']['changed']==['assets/release-15.json','docs/release-10.txt'] and rows[1]['report']['missing']==['assets/release-24.json']
        assert rows[2]['released'] is False and 'proof' not in rows[2] and 'report' not in rows[2]
        assert api('/v1/checks',{'job_id':rows[0]['job_id'],'source':'original'})==rows[0]
        stmt=api('/v1/statement')
        assert stmt==rows[3] and stmt['completed_checks']==3 and stmt['trial_ends']-stmt['trial_started']==604800
        assert stmt['verified_customer_savings_gbp'] is None and stmt['bbf_fee_gbp']==0 and not stmt['automatic_charge']
        out={'runner':os.environ.get('RUNNER_OS'),'n8n_image':IMAGE,'n8n_version':n8n('--version').strip(),'package_sha256':TARBALL_SHA,'passed_checks':3,'native_answers_and_proofs_equal':True,'checked_files':30,'changed':2,'missing':1,'withdrawn_held':True,'retry_counted_once':True,'recorded_provider_calls':sum(row['provider_calls'] for row in rows[:3]),'customer_savings_gbp':None,'fee_gbp':stmt['bbf_fee_gbp'],'n8n_execution_including_cli_startup_ms':round(elapsed*1000),'run_id':os.environ.get('GITHUB_RUN_ID')}
        print('THF_RESULT '+json.dumps(out,sort_keys=True))
if __name__=='__main__':run()
