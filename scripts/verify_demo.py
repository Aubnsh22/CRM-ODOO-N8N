import json
import urllib.request
from setup import ROOT
from odoo_client import client
from n8n_local import session


if __name__ == '__main__':
    call = client()
    fields = ['contact_name','email_from','type','sd_submission_id','sd_score','sd_category','sd_service',
              'sd_handled','sd_welcome_at','sd_notification_at','sd_followup_at','sd_budget']
    leads = call('search_read', [[['sd_submission_id','!=',False]]], {'fields':fields})
    messages = json.load(urllib.request.urlopen('http://127.0.0.1:8025/api/v1/messages', timeout=10))
    api = session()
    executions = api('/rest/executions?filter=%7B%22workflowId%22%3A%22smartdigital-demo%22%7D')
    result = {'leads':leads,'mailpit':messages,'executions':executions}
    (ROOT / 'evidence/resultats_demo.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'leads':leads,'messages':messages.get('total'), 'executions':executions},ensure_ascii=False)[:7500])
