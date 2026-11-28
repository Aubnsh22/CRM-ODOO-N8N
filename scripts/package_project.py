"""Package a reviewable hand-in with an explicit allowlist and a secret-content check."""
import ast
from pathlib import Path
import subprocess
import zipfile
from setup import ROOT, env_values

output=ROOT/'livrables/SmartDigital_n8n_Odoo.zip'
output.parent.mkdir(exist_ok=True)
status=subprocess.run(['docker','compose','ps'],cwd=ROOT,check=True,capture_output=True,text=True).stdout
(ROOT/'evidence/services.txt').write_text(status,encoding='utf-8')
files=[ROOT/name for name in ['README.md','PLAN_PROJET_N8N_ODOO.md','compose.yaml','.env.example','.gitignore',
                            'Projet_Automatisation_Parcours_Client_n8n_Odoo.pdf']]
for folder in ['workflows','odoo','scripts','tests','docs','evidence']:
    files.extend(p for p in (ROOT/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc')
secrets=[v.encode() for v in env_values().values() if len(v)>10]
for file in files:
    if file.suffix=='.py':ast.parse(file.read_text(encoding='utf-8'),filename=str(file))
    data=file.read_bytes()
    if any(secret in data for secret in secrets):
        raise RuntimeError('Secret détecté dans un fichier de remise : '+str(file.relative_to(ROOT)))
with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED) as archive:
    for file in files:archive.write(file,file.relative_to(ROOT).as_posix())
with zipfile.ZipFile(output) as archive:
    assert archive.testzip() is None
    assert not any(name.startswith('.local/') or name=='.env' for name in archive.namelist())
print(f'Archive vérifiée : {output.name}, {len(files)} fichiers, {output.stat().st_size} octets ; aucun secret local inclus.')
