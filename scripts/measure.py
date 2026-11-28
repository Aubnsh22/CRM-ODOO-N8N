"""Report observed human time only when both complete batches have measurements."""
import csv
from decimal import Decimal
from pathlib import Path

root = Path(__file__).resolve().parents[1]
rows = list(csv.DictReader((root / 'evidence/mesures_temps.csv').open(encoding='utf-8')))
expected = {'Ahmed', 'Sara', 'Youssef', 'Salma', 'Omar'}
if not rows:
    print('Non mesuré : renseigner les temps humains observés dans evidence/mesures_temps.csv.')
    raise SystemExit(0)
totals = {}
for mode in ['manuel', 'automatise']:
    selected = [r for r in rows if r['mode'] == mode]
    if {r['lead'] for r in selected} != expected:
        raise SystemExit('Mesures incomplètes pour le mode ' + mode)
    if any(not r['operateur'] or not r['date'] or Decimal(r['duree_secondes']) < 0 for r in selected):
        raise SystemExit('Chaque durée doit être positive ou nulle, datée et attribuée à un opérateur.')
    totals[mode] = sum(Decimal(r['duree_secondes']) for r in selected)
if totals['manuel'] <= 0:
    raise SystemExit('La durée manuelle doit être supérieure à zéro.')
gain = totals['manuel'] - totals['automatise']
result = f"Manuel : {totals['manuel']} s ; automatisé : {totals['automatise']} s ; gain : {gain} s ({100*gain/totals['manuel']:.2f} %)."
print(result)
(root / 'evidence/resultat_mesure.txt').write_text(result + '\n', encoding='utf-8')
