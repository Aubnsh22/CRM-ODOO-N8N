"""Assert the five-lead acceptance results and save supporting message contents."""
import csv
import json
import urllib.request
from pathlib import Path
from odoo_client import client
from n8n_local import session
from setup import ROOT

tests=list(csv.DictReader((ROOT/'tests/leads_test.csv').open(encoding='utf-8')))
crm=client()
leads=crm('search_read',[[['email_from','in',[t['email'] for t in tests]]]],{'fields':[
    'contact_name','email_from','type','sd_score','sd_category','sd_welcome_at','sd_notification_at',
    'sd_followup_at','sd_handled','sd_service','sd_budget','partner_name']})
assert len(leads)==5
for test in tests:
    lead=next(l for l in leads if l['email_from']==test['email'])
    assert lead['type']=='lead'
    assert lead['sd_score']==int(test['expected_score'])
    assert lead['sd_category']==test['expected_category']
    assert lead['sd_welcome_at'] and lead['sd_notification_at']
    assert bool(lead['sd_followup_at'])==(test['full_name']!='Sara')
messages=json.load(urllib.request.urlopen('http://127.0.0.1:8025/api/v1/messages?limit=200',timeout=10))['messages']
names=[t['full_name'] for t in tests]
addresses={t['email'] for t in tests}
selected=[]
for message in messages:
    recipients={r['Address'] for r in message['To']}
    if recipients & addresses or ('commercial@smartdigital.test' in recipients and any(message['Subject'].endswith('— '+n) for n in names)):
        selected.append(json.load(urllib.request.urlopen('http://127.0.0.1:8025/api/v1/message/'+message['ID'],timeout=10)))
assert len(selected)==14,len(selected)
api=session()
executions=api('/rest/executions?filter=%7B%22workflowId%22%3A%22smartdigital-demo%22%7D')['data']['results']
assert len(executions)==5 and all(e['status']=='success' for e in executions)
evidence={'leads':leads,'messages':selected,'executions':executions}
(ROOT/'evidence/recette_cinq_leads.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')
report='''# Rapport de recette

Recette effectuée le 27 novembre 2026 sur les services Docker réels du projet. Les cinq demandes ont été saisies dans le formulaire avec Playwright ; les créations n’ont pas été remplacées par une injection CRM directe.

## Lot principal : validé

| Lead | ID CRM | Score | Catégorie | Bienvenue | Notification | Relance |
|---|---:|---:|---|---|---|---|
'''
for test in tests:
    l=next(l for l in leads if l['email_from']==test['email'])
    report+=f"| {l['contact_name']} | {l['id']} | {l['sd_score']} | {l['sd_category']} | Oui | Oui | {'Oui' if l['sd_followup_at'] else 'Non : prise en charge'} |\n"
report+='''
Cinq exécutions réussies ; cinq bienvenues, cinq notifications et quatre relances, soit **14 messages** dans le lot principal. Les autres messages de Mailpit concernent les essais isolés. Les contenus et horodatages réels sont enregistrés dans `evidence/recette_cinq_leads.json`.

Sara a été marquée prise en charge via l’API Odoo pendant l’attente ; voir `evidence/prise_en_charge_sara.json`. Les exécutions du lot principal sont numérotées 1 à 5.

## Vérifications complémentaires

- Scoring : cinq profils de référence, budget exactement à 10 000 DH, entreprise vide et seuils 39/40 et 69/70 vérifiés par `node tests/test_scoring.cjs`.
- Persistance : une exécution isolée à deux minutes a été observée en état `waiting`, n8n a été redémarré, puis l’exécution a repris et s’est terminée avec succès ; voir `persistence_avant.json` et `persistence_apres.json`.
- Les attentes de moins de 65 secondes restent en mémoire dans cette version n8n. La démonstration à une minute vérifie la logique de relance ; la persistance a donc été contrôlée séparément.
- Les exports ont été importés dans n8n, sauvegardés puis réexportés depuis l’instance. Le final conserve trois jours et la copie une minute. L’observation réelle de 72 heures n’a pas été réalisée.
'''
robust=ROOT/'evidence/robustesse.json'
if robust.exists():
    for item in json.loads(robust.read_text(encoding='utf-8')):
        report+=f"- {item['test']} : {item['result']}.\n"
report+='''
## Mesure du temps humain

**Non mesurée.** Les données brutes attendent le chronométrage d’un opérateur. Aucun gain réel ni pourcentage n’est annoncé à partir de l’exemple du PDF.

## Limites

SMTP local : réception en capture prouvée, délivrabilité externe non évaluée. Pas de garantie SMTP exactement une fois en cas de panne entre acceptation et confirmation dans Odoo. Les reprises concurrentes d’une même demande sont à éviter. Les résultats sur cinq profils ne constituent pas une mesure de performance à grande échelle.
'''
(ROOT/'docs/rapport_tests.md').write_text(report,encoding='utf-8')
print('Recette validée : 5 leads conformes, 5 exécutions réussies, 14 messages dans le lot principal.')
