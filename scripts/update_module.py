import subprocess
from setup import ROOT

def run(*args):
    subprocess.run(['docker','compose',*args],cwd=ROOT,check=True)

run('stop','odoo')
try:
    run('run','--rm','odoo','odoo','-d','smartdigital','-u','smartdigital','--stop-after-init','--without-demo=all','--log-level=warn')
finally:
    run('start','odoo')
