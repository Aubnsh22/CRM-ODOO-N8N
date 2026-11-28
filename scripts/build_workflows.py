"""Build importable n8n workflows. Native Odoo v1 node intentionally targets Odoo 18 RPC."""
import json
from pathlib import Path
import uuid

ROOT = Path(__file__).resolve().parents[1]


def build(demo):
    nodes, connections = [], {}

    def node(name, kind, params, x, y=0, version=1, **extras):
        obj = dict(id=str(uuid.uuid5(uuid.NAMESPACE_URL, name)), name=name,
                   type='n8n-nodes-base.' + kind, typeVersion=version,
                   position=[x, y], parameters=params, **extras)
        nodes.append(obj)
        return name

    def link(a, b, output=0):
        mains = connections.setdefault(a, {'main': []})['main']
        while len(mains) <= output:
            mains.append([])
        mains[output].append(dict(node=b, type='main', index=0))

    def odoo(name, operation, fields=None, ident=None, x=0, y=0, **extras):
        params = dict(resource='custom', customResource='crm.lead', operation=operation)
        if fields:
            params['fieldsToCreateOrUpdate'] = {'fields': [dict(fieldName=k, fieldValue=v) for k, v in fields.items()]}
        if ident:
            params['customResourceId'] = ident
        if operation == 'get':
            params['options'] = {'fieldsList': ['name', 'contact_name', 'email_from', 'active', 'probability',
                'stage_id', 'sd_handled', 'sd_opt_out', 'sd_welcome_at', 'sd_notification_at',
                'sd_followup_at', 'sd_service', 'sd_score', 'sd_category', 'sd_budget', 'sd_urgent',
                'partner_name', 'sd_breakdown']}
        return node(name, 'odoo', params, x, y, credentials={'odooApi': {'id': 'smartdigital-odoo', 'name': 'SmartDigital Odoo'}}, **extras)

    def condition(name, expression, x, y=0):
        return node(name, 'if', {'conditions': {'options': {'caseSensitive': True, 'typeValidation': 'strict', 'version': 2},
             'conditions': [{'id': name, 'leftValue': '={{ ' + expression + ' }}', 'rightValue': '',
                             'operator': {'type': 'boolean', 'operation': 'true', 'singleValue': True}}],
             'combinator': 'and'}, 'options': {}}, x, y, version=2.2)

    def send(name, to, subject, text, x, y):
        return node(name, 'emailSend', dict(fromEmail='SmartDigital <contact@smartdigital.test>', toEmail=to,
            subject=subject, emailFormat='text', text=text, options={'appendAttribution': False}), x, y,
            version=2.1, credentials={'smtp': {'id': 'smartdigital-smtp', 'name': 'SmartDigital SMTP local'}})

    fields = [
        {'fieldLabel': 'Nom complet', 'requiredField': True},
        {'fieldLabel': 'E-mail', 'fieldType': 'email', 'requiredField': True},
        {'fieldLabel': 'Entreprise'},
        {'fieldLabel': 'Service demandé', 'fieldType': 'dropdown', 'fieldOptions': {'values': [
            {'option': v} for v in ['IA', 'Développement web', 'Application mobile', 'Conseil']]}, 'requiredField': True},
        {'fieldLabel': 'Budget estimé (DH)', 'fieldType': 'number', 'requiredField': True},
        {'fieldLabel': 'Urgence', 'fieldType': 'dropdown', 'fieldOptions': {'values': [
            {'option': v} for v in ['Urgent', 'Normal']]}, 'requiredField': True},
    ]
    node('Demande de devis', 'formTrigger', {'path': 'smartdigital-demo' if demo else 'smartdigital',
        'formTitle': 'Votre projet avec SmartDigital', 'formDescription': 'Décrivez votre besoin pour recevoir un accompagnement personnalisé.',
        'formFields': {'values': fields}, 'responseMode': 'onReceived',
        'options': {'buttonLabel': 'Envoyer ma demande'}}, 0, version=2.2,
        webhookId='smartdigital-demo' if demo else 'smartdigital')
    node('Valider et normaliser', 'code', {'jsCode': """
const f = $input.first().json;
const full_name = String(f['Nom complet'] ?? '').trim();
const email = String(f['E-mail'] ?? '').trim().toLowerCase();
const company = String(f['Entreprise'] ?? '').trim();
const service = String(f['Service demandé'] ?? '');
const raw = f['Budget estimé (DH)'];
const budget_mad = Number(raw);
const urgency = f['Urgence'];
if (!full_name || !/^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/.test(email)) throw new Error('Nom ou e-mail invalide');
if (raw === '' || raw == null || !Number.isFinite(budget_mad) || budget_mad < 0) throw new Error('Budget invalide');
if (!['IA','Développement web','Application mobile','Conseil'].includes(service)) throw new Error('Service invalide');
if (!['Urgent','Normal'].includes(urgency)) throw new Error('Urgence invalide');
if (!f.submittedAt) throw new Error('Horodatage de soumission absent');
return [{json:{submission_id: 'form-' + f.submittedAt + ':' + email, received_at: new Date(f.submittedAt).toISOString(),
full_name, email, company, service, budget_mad, urgent:urgency==='Urgent', source:'formulaire web'}}];
"""}, 240, version=2)
    create = dict(name="={{ $json.full_name + ' - ' + $json.service }}", type='lead', contact_name='={{ $json.full_name }}',
        email_from='={{ $json.email }}', partner_name='={{ $json.company }}', sd_submission_id='={{ $json.submission_id }}',
        sd_service='={{ $json.service }}', sd_budget='={{ $json.budget_mad }}', sd_urgent='={{ $json.urgent }}',
        sd_source='formulaire web', sd_received="={{ $json.received_at.replace('T',' ').slice(0,19) }}")
    odoo('Créer ou retrouver le lead', 'create', create, x=480)
    scoring = (ROOT / 'scripts/scoring.js').read_text(encoding='utf-8').split("if (typeof module")[0]
    scoring += "\nconst lead = $('Valider et normaliser').first().json; return [{json:{...lead, lead_id:$input.first().json.id, ...scoreLead(lead)}}];"
    node('Enrichir et scorer', 'code', {'jsCode': scoring}, 720, version=2)
    odoo('Sauvegarder la qualification', 'update', dict(sd_score='={{ $json.score }}', sd_category='={{ $json.category }}',
        sd_breakdown="={{ JSON.stringify({points:$json.breakdown, budget_category:$json.budget_mad>=10000?'≥ 10 000 DH':'< 10 000 DH', family:['IA','Développement web'].includes($json.service)?'IA / Développement':'Autres services'}) }}",
        priority="={{ $json.score>=70?'3':$json.score>=40?'2':'1' }}"), '={{ $json.lead_id }}', x=960)
    leadid = "={{ $('Créer ou retrouver le lead').first().json.id }}"
    odoo('Lire les envois existants', 'get', ident=leadid, x=1200)
    condition('Bienvenue nécessaire ?', '!$json.sd_welcome_at && !$json.sd_opt_out', 1440)
    send('Bienvenue personnalisée', '={{ $json.email_from }}', 'Bienvenue chez SmartDigital !',
        '={{ "Bonjour " + $json.contact_name + ",\\n\\nNous avons bien reçu votre demande concernant notre service " + $json.sd_service + ". Notre équipe vous contactera prochainement pour discuter de votre projet.\\n\\nCordialement,\\nL’équipe SmartDigital" }}', 1680, 0)
    now = "={{ $now.toUTC().toFormat('yyyy-MM-dd HH:mm:ss') }}"
    odoo('Confirmer la bienvenue', 'update', {'sd_welcome_at': now}, leadid, 1920)
    node('Attendre avant relance', 'wait', {'amount': 1 if demo else 3, 'unit': 'minutes' if demo else 'days'}, 2160, version=1.1,
         webhookId='smartdigital-wait-demo' if demo else 'smartdigital-wait')
    odoo('Relire le statut à échéance', 'get', ident=leadid, x=2400, alwaysOutputData=True)
    condition('Relancer ?', '!!$json.id && $json.active && !$json.sd_handled && !$json.sd_opt_out && $json.probability < 100 && !$json.sd_followup_at && !!$json.sd_welcome_at', 2640)
    send('Relance personnalisée', '={{ $json.email_from }}', 'Votre projet avec SmartDigital : faisons le point',
         '={{ "Bonjour " + $json.contact_name + ",\\n\\nNous revenons vers vous concernant votre demande : " + $json.sd_service + ". Souhaitez-vous échanger avec notre équipe pour préciser votre projet ?\\n\\nCordialement,\\nL’équipe SmartDigital" }}', 2880, 0)
    odoo('Confirmer la relance', 'update', {'sd_followup_at': now, 'sd_stop_reason': 'Relance envoyée'}, leadid, 3120)
    node('Fin sans relance', 'code', {'jsCode': "const l=$input.first().json; return [{json:{lead_id:l.id??null,reason:!l.id?'Fiche absente':l.sd_handled?'Pris en charge':l.sd_opt_out?'Opposition':!l.active?'Archivé':l.sd_followup_at?'Déjà relancé':'Fermé ou bienvenue absente'}}];"}, 2880, 240, version=2)
    condition('Notification nécessaire ?', '!$json.sd_notification_at', 1440, -320)
    send('Notifier les commerciaux', 'commercial@smartdigital.test', '={{ "["+$json.sd_category+"] Nouveau lead SmartDigital — "+$json.contact_name }}',
         '={{ "Nom : "+$json.contact_name+"\\nEntreprise : "+($json.partner_name||"Non renseignée")+"\\nE-mail : "+$json.email_from+"\\nService : "+$json.sd_service+"\\nBudget : "+$json.sd_budget+" DH\\nUrgent : "+$json.sd_urgent+"\\nScore : "+$json.sd_score+"/100\\nCatégorie : "+$json.sd_category+"\\nDétail : "+$json.sd_breakdown+"\\nFiche : http://localhost:8069/web#id="+$json.id+"&model=crm.lead&view_type=form" }}', 1680, -320)
    odoo('Confirmer la notification', 'update', {'sd_notification_at': now}, leadid, 1920, -320)
    # Notification failures use a separate error output; client follow-up continues.
    next(n for n in nodes if n['name'] == 'Notifier les commerciaux')['onError'] = 'continueErrorOutput'
    node('Erreur notification à reprendre', 'noOp', {}, 1920, -520)
    chain = ['Demande de devis', 'Valider et normaliser', 'Créer ou retrouver le lead', 'Enrichir et scorer',
             'Sauvegarder la qualification', 'Lire les envois existants', 'Bienvenue nécessaire ?',
             'Bienvenue personnalisée', 'Confirmer la bienvenue', 'Attendre avant relance',
             'Relire le statut à échéance', 'Relancer ?', 'Relance personnalisée', 'Confirmer la relance']
    for a,b in zip(chain, chain[1:]): link(a,b)
    link('Lire les envois existants', 'Notification nécessaire ?')
    link('Notification nécessaire ?', 'Notifier les commerciaux')
    link('Notifier les commerciaux', 'Confirmer la notification')
    link('Notifier les commerciaux', 'Erreur notification à reprendre', 1)
    link('Bienvenue nécessaire ?', 'Attendre avant relance', 1)
    link('Relancer ?', 'Fin sans relance', 1)
    return dict(id='smartdigital-demo' if demo else 'smartdigital-final', name='SmartDigital — Démonstration 1 minute' if demo else 'SmartDigital — Parcours client J+3',
        nodes=nodes, connections=connections, active=False, settings={'executionOrder': 'v1', 'timezone':'Africa/Casablanca', 'saveDataSuccessExecution':'all', 'saveDataErrorExecution':'all'}, pinData={})


if __name__ == '__main__':
    for demo in [False, True]:
        path = ROOT / 'workflows' / ('workflow_n8n_odoo_demo.json' if demo else 'workflow_n8n_odoo.json')
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(build(demo), ensure_ascii=False, indent=2), encoding='utf-8')
    print('Deux workflows générés.')
