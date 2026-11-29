# Atomik, la science sans ordonnance.

Site statique des cours de physique-chimie (6e et 4e) : activités, TP, traces écrites,
cartes mentales, exercices, évaluations pour s'entraîner, corrections, et un espace
Découverte (simulations, expériences maison, quiz).

- Contenu : dossier `contenu/` (un `.yml` par niveau, thème et chapitre) et `decouverte/`.
- Construction : `python construire.py` → dossier `public/`.
- Publication automatique : `.gitlab-ci.yml` (Forge, principal) et `.github/workflows/pages.yml` (GitHub, miroir).
- Aucun traceur, aucune statistique, aucune ressource externe.

Mode d'emploi détaillé : voir `GUIDE.md`.
