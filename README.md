# Palissade · publication du jour

Robot qui, chaque jour, filme une vraie partie de Palissade sur son site public, monte une vidéo verticale de 15 s et prépare les textes de chaque réseau.

- `plan.py` : sujet, mode, thème et légendes du jour, tirés de `legendes.json` (tour complet des sujets avant de répéter).
- `video/filmer.py` : joue une vraie partie dans Chromium et l'enregistre en 1080 × 1920.
- `video/moment.py` : choisit le passage fort (éboulis, fusion, série, vague).
- `video/monter.sh` + `video/texte.py` : accroche, carte de fin, vidéo finale.
- `.github/workflows/quotidien.yml` : tous les jours à 18 h 30 (Paris).

Règles : uniquement du vrai gameplay ; jamais le nom d'un autre jeu ni d'un éditeur ; un seul compte officiel par réseau, aucun faux engagement.
Aucun secret dans ce dépôt : les autorisations des réseaux sont des secrets chiffrés de GitHub Actions.
