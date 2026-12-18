"""Choisit la publication du jour (sujet, mode, thème, textes par réseau), de façon déterministe à partir de la date.
Usage : python3 plan.py [AAAA-MM-JJ] > plan.json"""
import datetime, hashlib, json, sys, random
from pathlib import Path

ICI = Path(__file__).parent
L = json.loads((ICI / 'legendes.json').read_text())


def plan(jour: str) -> dict:
    rng = random.Random(int(hashlib.sha256(jour.encode()).hexdigest(), 16))
    n = (datetime.date.fromisoformat(jour) - datetime.date(2026, 12, 18)).days
    sujets = L['sujets']
    sujet = sujets[n % len(sujets)]  # tour complet des sujets avant de répéter
    theme = sujet.get('theme') or rng.choice(['light', 'dark'])
    mode = {'survie': 'survie', 'niveau_dur': str(rng.choice([7, 8, 9])), 'niveau': str(rng.choice([2, 3, 4, 5, 6]))}[sujet['mode']]
    tags = rng.sample(L['hashtags'], 4)
    fin = rng.choice(L['fins_de_texte'])
    texte = f"{sujet['texte']} {fin}"
    return {
        'jour': jour, 'sujet': sujet['id'], 'mode': mode, 'theme': theme, 'moment': sujet['moment'],
        'accroche': sujet['accroche'], 'fin': L['fin'],
        'legende': f"{texte}\n\n{' '.join(tags)}",           # Instagram, Facebook, TikTok
        'titre_youtube': f"{sujet['accroche']} #Shorts",
        'description_youtube': f"{texte}\n\n{' '.join(tags)}",
    }


if __name__ == '__main__':
    jour = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().isoformat()
    print(json.dumps(plan(jour), ensure_ascii=False, indent=1))
