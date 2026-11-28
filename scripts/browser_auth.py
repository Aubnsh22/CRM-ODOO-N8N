"""Prepare browser state from local authenticated sessions without printing cookies/passwords."""
import http.cookiejar
import json
import urllib.request
from n8n_local import session
from setup import ROOT, env_values

api=session()
jar=http.cookiejar.CookieJar()
opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
request=urllib.request.Request('http://127.0.0.1:8069/web/session/authenticate',data=json.dumps({
    'jsonrpc':'2.0','method':'call','params':{'db':'smartdigital','login':'admin','password':env_values()['ODOO_ADMIN_PASSWORD']},'id':1}).encode(),headers={'Content-Type':'application/json'})
with opener.open(request,timeout=20) as r:
    response=json.load(r)
    assert response.get('result',{}).get('uid'), 'Échec authentification Odoo'
cookies=[]
for cookie in [*api.cookies,*jar]:
    cookies.append({'name':cookie.name,'value':cookie.value,'domain':cookie.domain,'path':cookie.path,
                    'expires':cookie.expires or -1,'httpOnly':True,'secure':False,'sameSite':'Lax'})
(ROOT/'.local/browser-state.json').write_text(json.dumps({'cookies':cookies,'origins':[]}))
print('État de connexion local enregistré dans .local/browser-state.json (non exporté).')
