"""Prepare a separate 2-minute Wait test. Never changes the delivered 1-minute/3-day workflows."""
import json
import subprocess
import sys
import time
import urllib.parse
from n8n_local import session
from setup import ROOT

api = session()
local = ROOT / '.local/persistence.json'
if len(sys.argv) == 1 or sys.argv[1] == 'prepare':
    workflow = json.loads((ROOT/'workflows/workflow_n8n_odoo_demo.json').read_text(encoding='utf-8'))
    workflow.pop('id')
    workflow['name'] = 'Validation isolée — persistance 2 minutes'
    for node in workflow['nodes']:
        if node['type'].endswith('.formTrigger'):
            node['parameters']['path'] = 'smartdigital-persistence'
            node['webhookId'] = 'smartdigital-persistence'
        if node['type'].endswith('.wait'):
            node['parameters']['amount'] = 2
            node['webhookId'] = 'smartdigital-persistence-wait'
    saved = api('/rest/workflows',workflow,'POST')['data']
    ident = saved['id']
    local.write_text(json.dumps({'workflow_id':ident}))
    api('/rest/workflows/'+ident+'/activate',{'versionId':saved['versionId']},'POST')
    code = "async (page) => { await page.goto('http://127.0.0.1:5678/form/smartdigital-persistence'); await page.getByRole('textbox',{name:'Nom complet *',exact:true}).fill('Test Persistance'); await page.getByRole('textbox',{name:'E-mail *',exact:true}).fill('persistence@example.test'); await page.getByRole('combobox',{name:'Service demandé *',exact:true}).selectOption('Conseil'); await page.getByRole('spinbutton').fill('5000'); await page.getByRole('combobox',{name:'Urgence *',exact:true}).selectOption('Normal'); await page.getByRole('button',{name:'Envoyer ma demande'}).click(); }"
    subprocess.run([sys.executable,'scripts/browser.py','run-code',code],cwd=ROOT,check=True)
    for attempt in range(20):
        data = api('/rest/executions?filter='+urllib.parse.quote(json.dumps({'workflowId':ident})))['data']
        if data['results'] and data['results'][0]['status'] == 'waiting':
            break
        time.sleep(1)
    assert data['results'][0]['status'] == 'waiting',data
    (ROOT/'evidence/persistence_avant.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    subprocess.run(['docker','compose','restart','n8n'],cwd=ROOT,check=True)
    print('Exécution persistée en état waiting, puis conteneur n8n redémarré.')
else:
    ident=json.loads(local.read_text())['workflow_id']
    data=api('/rest/executions?filter='+urllib.parse.quote(json.dumps({'workflowId':ident})))['data']
    (ROOT/'evidence/persistence_apres.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    print([(r['id'],r['status']) for r in data['results']])
    if data['results'][0]['status']=='success':
        api('/rest/workflows/'+ident+'/deactivate',{},'POST')
        print('Reprise terminée, workflow de validation désactivé.')
