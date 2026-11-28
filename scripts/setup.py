"""Generate local secrets without printing them. Does not overwrite an existing .env."""
from pathlib import Path
import json
import secrets

ROOT = Path(__file__).resolve().parents[1]


def env_values():
    return dict(line.split('=', 1) for line in (ROOT / '.env').read_text().splitlines()
                if line and not line.startswith('#'))


if __name__ == '__main__':
    for name in ['.local', 'workflows', 'evidence/captures', 'docs']:
        (ROOT / name).mkdir(parents=True, exist_ok=True)
    path = ROOT / '.env'
    if not path.exists():
        path.write_text(''.join(f'{key}={secrets.token_hex(24)}\n' for key in
                        ['POSTGRES_PASSWORD', 'N8N_ENCRYPTION_KEY', 'ODOO_ADMIN_PASSWORD', 'ODOO_TECH_PASSWORD']))
    env = env_values()
    credentials = [
        {'id': 'smartdigital-odoo', 'name': 'SmartDigital Odoo', 'type': 'odooApi',
         'data': {'url': 'http://odoo:8069', 'db': 'smartdigital',
                  'username': 'n8n@smartdigital.test', 'password': env['ODOO_TECH_PASSWORD']}},
        {'id': 'smartdigital-smtp', 'name': 'SmartDigital SMTP local', 'type': 'smtp',
         'data': {'host': 'mailpit', 'port': 1025, 'secure': False, 'disableStartTls': True}},
    ]
    (ROOT / '.local/credentials.json').write_text(json.dumps(credentials), encoding='utf-8')
    print('Configuration locale prête ; secrets dans .env et .local, exclus de Git.')
