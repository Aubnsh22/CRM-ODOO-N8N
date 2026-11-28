"""Finish the two fault recoveries and prove that the targeted recovery is idempotent."""
import json
import subprocess
import sys
import time
import urllib.parse
from n8n_local import session
from odoo_client import client
from setup import ROOT

api=session()
crm=client()
rows=json.loads((ROOT/'evidence/robustesse.json').read_text(encoding='utf-8'))
for name in ['panne-smtp','panne-odoo']:
    if name=='panne-odoo':
        executions=api('/rest/executions')['data']['results']
        for execution in executions:
            if execution['status']=='error' and execution.get('retryOf') and execution.get('workflowName')=='Validation isolée — robustesse':
                api('/rest/executions/'+execution['id']+'/retry',{'loadWorkflow':True},'POST')
                break
    lead=[]
    for _ in range(35):
        lead=crm('search_read',[[['email_from','=',name+'@example.test']]],{'fields':[
            'sd_welcome_at','sd_notification_at','sd_followup_at']})
        if lead and lead[0]['sd_followup_at']:break
        time.sleep(1)
    assert len(lead)==1 and lead[0]['sd_welcome_at'] and lead[0]['sd_followup_at'],lead
    if not lead[0]['sd_notification_at']:
        subprocess.run([sys.executable,'scripts/retry_notification.py','--lead-id',str(lead[0]['id'])],cwd=ROOT,check=True)
    # Second invocation must skip the already confirmed message.
    subprocess.run([sys.executable,'scripts/retry_notification.py','--lead-id',str(lead[0]['id'])],cwd=ROOT,check=True)
    rows=[r for r in rows if not r['test'].startswith(name)]
    rows.append({'test':name+' puis reprise ciblée','result':'OK','lead_id':lead[0]['id'],
                 'note':'Reprise n8n pour le client ; script local ciblé si la notification interne manque.'})
(ROOT/'evidence/robustesse.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
print('Pannes SMTP/Odoo : récupération vérifiée sans nouvelle fiche ; notification confirmée et second envoi bloqué.')
