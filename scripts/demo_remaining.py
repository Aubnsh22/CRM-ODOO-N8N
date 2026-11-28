"""Submit the other four reference leads through the real browser, handle Sara before expiry."""
import csv
import json
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from odoo_client import client
from setup import ROOT

events = []
stop = threading.Event()


def handle_sara():
    crm = client()
    while not stop.wait(0.5):
        records = crm('search_read', [[['email_from','=','sara@example.test'],['sd_submission_id','!=',False]]],
                      {'fields':['sd_handled'], 'limit':1})
        if records:
            crm('write', [[records[0]['id']], {'sd_handled':True}])
            events.append({'action':'Sara prise en charge', 'lead_id':records[0]['id'],
                           'at':datetime.now(timezone.utc).isoformat()})
            return


if __name__ == '__main__':
    crm = client()
    if crm('search_count', [[['email_from','=','sara@example.test']]]):
        raise SystemExit('Sara existe déjà : vérifier le lot avant de le rejouer.')
    thread = threading.Thread(target=handle_sara, daemon=True)
    thread.start()
    leads = list(csv.DictReader((ROOT/'tests/leads_test.csv').open(encoding='utf-8')))[1:]
    code = """async (page) => {
      const leads = LEADS;
      for (const lead of leads) {
        await page.goto('http://127.0.0.1:5678/form/smartdigital-demo');
        await page.getByRole('textbox',{name:'Nom complet *',exact:true}).fill(lead.full_name);
        await page.getByRole('textbox',{name:'E-mail *',exact:true}).fill(lead.email);
        await page.getByRole('textbox',{name:'Entreprise',exact:true}).fill(lead.company);
        await page.getByRole('combobox',{name:'Service demandé *',exact:true}).selectOption(lead.service);
        await page.getByRole('spinbutton').fill(lead.budget_mad);
        await page.getByRole('combobox',{name:'Urgence *',exact:true}).selectOption(lead.urgency);
        await page.getByRole('button',{name:'Envoyer ma demande'}).click();
        await page.screenshot({path:'evidence/captures/soumission_'+lead.full_name+'.png',fullPage:true});
      }
    }""".replace('LEADS', json.dumps(leads, ensure_ascii=False).replace('"', "'"))
    code = ' '.join(code.splitlines())
    subprocess.run([sys.executable,'scripts/browser.py','run-code',code],cwd=ROOT,check=True)
    thread.join(timeout=25)
    stop.set()
    (ROOT/'evidence/prise_en_charge_sara.json').write_text(json.dumps(events,indent=2,ensure_ascii=False),encoding='utf-8')
    if not events:
        raise SystemExit('Prise en charge Sara non confirmée.')
    print(json.dumps(events, ensure_ascii=False))
