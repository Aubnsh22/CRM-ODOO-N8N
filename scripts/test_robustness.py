"""Isolated real-service tests; temporarily stops only project SMTP/Odoo, restores them in finally."""
import json
import subprocess
import sys
import time
import urllib.parse
import http.client
from n8n_local import session
from odoo_client import client
from setup import ROOT

api = session()
crm = client()
resume = '--resume' in sys.argv
results = json.loads((ROOT/'evidence/robustesse.json').read_text(encoding='utf-8')) if resume else []
workflow = json.loads((ROOT/'workflows/workflow_n8n_odoo_demo.json').read_text(encoding='utf-8'))
workflow.pop('id')
workflow['name'] = 'Validation isolée — robustesse'
for node in workflow['nodes']:
    if node['type'].endswith('.formTrigger'):
        node['parameters']['path'] = 'smartdigital-tests'
        node['webhookId'] = 'smartdigital-tests'
    if node['type'].endswith('.wait'):
        node['parameters'] = {'amount':12,'unit':'seconds'}
        node['webhookId'] = 'smartdigital-tests-wait'
saved = api('/rest/workflows',workflow,'POST')['data']
ident = saved['id']
api('/rest/workflows/'+ident+'/activate',{'versionId':saved['versionId']},'POST')


def docker(*args):
    subprocess.run(['docker','compose',*args],cwd=ROOT,check=True,stdout=subprocess.DEVNULL)


def submit(name, budget='5000'):
    code = "async (page) => { await page.goto('http://127.0.0.1:5678/form/smartdigital-tests'); await page.getByRole('textbox',{name:'Nom complet *',exact:true}).fill('Test NAME'); await page.getByRole('textbox',{name:'E-mail *',exact:true}).fill('NAME@example.test'); await page.getByRole('combobox',{name:'Service demandé *',exact:true}).selectOption('Conseil'); await page.getByRole('spinbutton').fill('BUDGET'); await page.getByRole('combobox',{name:'Urgence *',exact:true}).selectOption('Normal'); await page.getByRole('button',{name:'Envoyer ma demande'}).click(); }"
    code = code.replace('NAME',name).replace('BUDGET',budget)
    subprocess.run([sys.executable,'scripts/browser.py','run-code',code],cwd=ROOT,check=True,stdout=subprocess.DEVNULL)


def records(name):
    return crm('search_read',[[['email_from','=',name+'@example.test']]],
               {'fields':['sd_submission_id','sd_welcome_at','sd_notification_at','sd_followup_at'],
                'context':{'active_test':False}})


def until(fn, seconds=35):
    deadline=time.monotonic()+seconds
    while time.monotonic()<deadline:
        try:
            value=fn()
        except (OSError, http.client.HTTPException):
            value=None
        if value:return value
        time.sleep(0.5)
    raise AssertionError('Délai de vérification dépassé')


def executions():
    return api('/rest/executions?filter='+urllib.parse.quote(json.dumps({'workflowId':ident})))['data']['results']


try:
    for name, update in ([] if resume else [('gagne',{'probability':100}),('perdu',{'active':False}),('archive',{'active':False}),('opposition',{'sd_opt_out':True})]):
        submit(name)
        record=until(lambda:records(name))[0]
        crm('write',[[record['id']],update])
        execution=executions()[0]
        until(lambda:any(e['id']==execution['id'] and e['status']=='success' for e in executions()))
        assert not records(name)[0]['sd_followup_at']
        results.append({'test':name,'result':'OK','lead_id':record['id'],'execution_id':execution['id']})
    submit('supprime-suite')
    record=until(lambda:records('supprime-suite') and records('supprime-suite')[0]['sd_welcome_at'] and records('supprime-suite'))[0]
    execution=executions()[0]
    client(admin=True)('unlink',[[record['id']]])  # Admin only, this single purpose-created test record.
    until(lambda:any(e['id']==execution['id'] and e['status']=='success' for e in executions()))
    results.append({'test':'fiche supprimée avant échéance','result':'OK','execution_id':execution['id']})
    submit('budget-invalide','-1')
    execution=until(lambda:executions() and executions()[0]['status']=='error' and executions()[0])
    assert not records('budget-invalide')
    results.append({'test':'budget négatif refusé sans création','result':'OK','execution_id':execution['id']})
    ahmed=crm('search_read',[[['email_from','=','ahmed@example.test']]],{'fields':['sd_submission_id']})[0]
    same=crm('create',[{'name':'Reprise technique','type':'lead','sd_submission_id':ahmed['sd_submission_id']}])
    assert same==ahmed['id']
    results.append({'test':'reprise identifiant stable sans nouvelle fiche','result':'OK','lead_id':same})
    for service, name in [('mailpit','panne-smtp'),('odoo','panne-odoo')]:
        docker('stop',service)
        try:
            submit(name)
            execution=until(lambda:executions() and executions()[0]['status']=='error' and executions()[0])
        finally:
            docker('start',service)
        if service=='odoo':
            until(lambda:client()('search_count',[[]])>=0,seconds=50)
        else:
            time.sleep(2)
        api('/rest/executions/'+execution['id']+'/retry',{'loadWorkflow':True},'POST')
        until(lambda:records(name) and records(name)[0]['sd_followup_at'],seconds=50)
        assert len(records(name))==1
        if not records(name)[0]['sd_notification_at']:
            subprocess.run([sys.executable,'scripts/retry_notification.py','--lead-id',str(records(name)[0]['id'])],cwd=ROOT,check=True)
        results.append({'test':name+' puis reprise','result':'OK','failed_execution':execution['id'],
                        'lead_id':records(name)[0]['id'], 'notification_confirmed':bool(records(name)[0]['sd_notification_at'])})
finally:
    docker('start','mailpit','odoo')
    api('/rest/workflows/'+ident+'/deactivate',{},'POST')
    (ROOT/'evidence/robustesse.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(results,ensure_ascii=False,indent=2),flush=True)
