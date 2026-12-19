"""Choisit le passage de la vidéo selon le moment voulu (éboulis, fusion, série, vague) à partir de info.json.
Usage : python3 moment.py <info.json> <moment> <durée> → affiche le début en secondes."""
import json, sys
info, moment, duree = json.load(open(sys.argv[1])), sys.argv[2], float(sys.argv[3])
span = info['span']
ev = info['events']
cible = {'power': lambda e: e['type'] == 'power',
         'merge': lambda e: e['type'] == 'merge' and (e.get('rank') or 0) >= 2,
         'combo': lambda e: e['type'] == 'combo',
         'wave': lambda e: e['type'] == 'wave' and (e.get('index') or 0) >= 1}.get(moment)
debut = 8.0  # sans moment fort : on saute l'installation, la horde est déjà là
if cible:
    hits = [e['t'] for e in ev if cible(e)]
    if hits: debut = hits[0] - 2.5  # le moment fort arrive juste après l'accroche
debut = max(1.0, min(debut, span - duree - 0.5))
print(round(debut, 2))
