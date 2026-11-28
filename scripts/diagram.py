"""Produce editable Mermaid and standalone SVG of the implemented journey."""
from html import escape
from pathlib import Path

root=Path(__file__).resolve().parents[1]
mermaid='''flowchart TD
  A[Formulaire SmartDigital] --> B[Valider et normaliser]
  B --> C[Créer ou retrouver un lead Odoo]
  B -->|Invalide| X[Erreur sans création]
  C --> D[Enrichir et scorer]
  D --> E[Sauvegarder et lire les envois]
  E --> F{Bienvenue déjà confirmée ?}
  E --> G{Notification déjà confirmée ?}
  G -->|Non| H[Notification commerciale puis confirmation]
  H -->|Erreur SMTP| Y[Erreur interne à reprendre]
  F -->|Non, contact autorisé| I[Bienvenue puis confirmation]
  F -->|Oui ou opposition| J[Attente J+3]
  I --> J
  J --> K[Relire Odoo à échéance]
  K --> L{Active, non traitée, non gagnée, contact autorisé, bienvenue confirmée, non relancée ?}
  L -->|Oui| M[Relance personnalisée puis confirmation]
  L -->|Non ou absente| N[Fin avec raison, aucun envoi]
'''
(root/'docs/parcours_client.mmd').write_text(mermaid,encoding='utf-8')
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="1420" viewBox="0 0 1120 1420" font-family="Arial,sans-serif" font-size="16" fill="#172b49">',
     '<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0,0 L8,3 L0,6" fill="#66758b"/></marker></defs>',
     '<rect width="1120" height="1420" fill="#f5f7fb"/>',
     '<style>text{font-family:Arial,sans-serif;fill:#172b49}.title{font-size:30px;font-weight:700}.small{font-size:16px;fill:#53657d}.box{fill:white;stroke:#b6c5d9;stroke-width:1.5}.label{font-size:19px;font-weight:600}.line{fill:none;stroke:#66758b;stroke-width:2;marker-end:url(#arrow)}</style>',
     '<text x="560" y="55" text-anchor="middle" font-size="30" font-weight="700">SmartDigital · Parcours client automatisé</text>',
     '<text x="560" y="86" text-anchor="middle" class="small">n8n + Odoo CRM + SMTP de test</text>']

def box(x,y,w,title,sub='',color=None):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="76" rx="12" fill="{color or "white"}" stroke="#b6c5d9" stroke-width="1.5"/>')
    svg.append(f'<text x="{x+w/2}" y="{y+31}" text-anchor="middle" font-size="19" font-weight="600">{escape(title)}</text>')
    svg.append(f'<text x="{x+w/2}" y="{y+56}" text-anchor="middle" class="small">{escape(sub)}</text>')

def line(path,label=None,x=0,y=0):
    svg.append(f'<path d="{path}" fill="none" stroke="#66758b" stroke-width="2" marker-end="url(#arrow)"/>')
    if label:svg.append(f'<text x="{x}" y="{y}" class="small">{escape(label)}</text>')

stages=[('1 · Formulaire web','Nom, e-mail, entreprise, service, budget, urgence'),
        ('2 · Valider et normaliser','Identifiant de soumission stable'),
        ('3 · Créer ou retrouver le lead','crm.lead · type = lead · contrainte unique'),
        ('4 · Enrichir et scorer','Budget + urgence + service + entreprise'),
        ('5 · Enregistrer dans Odoo','Score, catégorie, priorité et suivi des envois')]
for i,(title,sub) in enumerate(stages):
    y=125+i*108
    box(280,y,560,title,sub)
    if i<4:line(f'M560 {y+76} V{y+108}')
line('M280 271 H75 V347','Invalide',83,290)
box(20,348,230,'Erreur explicite','Aucune fiche créée','#fff0ef')
line('M560 633 V663 H280 V693')
line('M560 663 H840 V693')
box(30,693,500,'6A · Notification commerciale','Si non confirmée ; échec isolé à reprendre')
box(590,693,500,'6B · Bienvenue personnalisée','Si non confirmée et contact autorisé')
line('M840 769 V820')
box(590,820,500,'7 · Attendre J+3','Copie de démonstration : 1 minute','#eaf1ff')
line('M840 896 V930')
box(590,930,500,'8 · Relire le statut CRM','Consulter les données actuelles dans Odoo')
line('M840 1006 V1040')
box(590,1040,500,'9 · Vérifier l’éligibilité','Ouvert, non traité, non relancé, contact autorisé','#fff5dd')
line('M590 1078 H280 V1180','Non / absent',315,1065)
line('M840 1116 V1180','Oui',858,1150)
box(30,1180,500,'Fin sans relance','Raison conservée dans l’exécution','#eef6ed')
box(590,1180,500,'Relance personnalisée','Enregistrer ensuite la date de succès','#eef6ed')
svg.extend(['<text x="560" y="1320" text-anchor="middle" class="small">Scores : Chaud 70–100 · Tiède 40–69 · Froid 0–39</text>',
            '<text x="560" y="1350" text-anchor="middle" class="small">Une lecture CRM en échec bloque la relance. SMTP capturé localement, sans envoi externe.</text>', '</svg>'])
(root/'docs/parcours_client.svg').write_text('\n'.join(svg),encoding='utf-8')
print('Schéma Mermaid et SVG générés.')
