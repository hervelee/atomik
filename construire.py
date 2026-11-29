#!/usr/bin/env python3
"""
Générateur du site « Atomik ».

Lit le dossier contenu/ (niveaux → thèmes → chapitres, un fichier .yml par dossier)
et le dossier decouverte/, puis fabrique le site statique dans public/.

RÈGLE DE SÉCURITÉ : seuls les fichiers explicitement listés dans un .yml ET visibles
sont copiés dans public/. Une correction non activée n'est jamais copiée.

Utilisation :
    python construire.py                      # construit public/ avec la date du jour
    python construire.py --date 2027-01-15    # simule une autre date (pour tester)
    python construire.py --brouillons         # montre aussi les expériences « à valider » (aperçu local uniquement)
"""
import argparse
import datetime as dt
import json
import os
import re
import shutil
import sys

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

RACINE = os.path.dirname(os.path.abspath(__file__))
CONTENU = os.path.join(RACINE, 'contenu')
DECOUVERTE = os.path.join(RACINE, 'decouverte')
MODELES = os.path.join(RACINE, 'modeles')
ASSETS = os.path.join(RACINE, 'assets')
SORTIE = os.path.join(RACINE, 'public')

# Ordre d'affichage des rubriques, nom affiché et icône.
RUBRIQUES = [
    ('activites', 'Activités', 'activites'),
    ('tp', 'TP', 'tp'),
    ('a_retenir', 'À retenir', 'a_retenir'),
    ('cartes_mentales', 'Cartes mentales', 'cartes_mentales'),
    ('exercices', 'Exercices', 'exercices'),
    ('evaluations', "S'entraîner", 'evaluations'),
    ('corrections', 'Corrections', 'corrections'),
]
CLES_RUBRIQUES = {r[0] for r in RUBRIQUES}
CLES_ENTETE = {'titre', 'sous_titre', 'numero', 'ordre', 'problematique', 'couleur', 'description', 'masquer'}

avertissements = []
erreurs = []


def avertir(msg):
    avertissements.append(msg)


def erreur(msg):
    erreurs.append(msg)


def lire_yaml(chemin):
    try:
        with open(chemin, encoding='utf-8') as f:
            return yaml.safe_load(f) or {}
    except yaml.YAMLError as e:
        erreur(f"{rel(chemin)} : erreur de syntaxe YAML\n      {e}")
        return {}


def rel(chemin):
    return os.path.relpath(chemin, RACINE).replace('\\', '/')


def lire_date(valeur, ou):
    if isinstance(valeur, dt.date):
        return valeur
    try:
        return dt.date.fromisoformat(str(valeur).strip())
    except ValueError:
        erreur(f"{ou} : date « {valeur} » invalide (format attendu AAAA-MM-JJ)")
        return None


def est_visible(doc, rubrique, aujourdhui, ou):
    """Une correction est masquée par défaut ; les autres documents sont visibles par défaut."""
    if 'visible' in doc:
        v = doc['visible']
        if not isinstance(v, bool):
            erreur(f"{ou} : « visible » doit valoir true ou false (trouvé : {v!r})")
            return False
        return v
    if 'visible_a_partir_de' in doc:
        d = lire_date(doc['visible_a_partir_de'], ou)
        return d is not None and d <= aujourdhui
    return rubrique != 'corrections'


def taille_lisible(octets):
    if octets < 1024 * 1024:
        return f"{max(1, round(octets / 1024))} Ko"
    return f"{octets / 1024 / 1024:.1f} Mo".replace('.', ',')


class Construction:
    def __init__(self, aujourdhui, brouillons):
        self.aujourdhui = aujourdhui
        self.brouillons = brouillons
        self.copies = []          # (source, destination)
        self.masques = []         # corrections non publiées, pour le rapport
        self.programmes = []      # corrections à date future
        self.env = Environment(loader=FileSystemLoader(MODELES), autoescape=select_autoescape(['html']),
                               trim_blocks=True, lstrip_blocks=True)

    # ------------------------------------------------------------------ contenu
    def charger_documents(self, dossier, conf, url):
        """Retourne la liste des rubriques non vides avec leurs documents visibles."""
        fichier_conf = rel(os.path.join(dossier, self.nom_conf(dossier)))
        for cle in conf:
            if cle not in CLES_RUBRIQUES and cle not in CLES_ENTETE:
                avertir(f"{fichier_conf} : clé « {cle} » inconnue, ignorée")
        listes = set()
        rubriques = []
        for cle, nom, icone in RUBRIQUES:
            docs = []
            for i, doc in enumerate(conf.get(cle) or []):
                ou = f"{fichier_conf} › {cle} › n°{i + 1}"
                if not isinstance(doc, dict) or 'titre' not in doc:
                    erreur(f"{ou} : chaque document doit avoir au moins « titre » et « fichier » (ou « lien »)")
                    continue
                if 'fichier' in doc:
                    listes.add(doc['fichier'])
                visible = est_visible(doc, cle, self.aujourdhui, ou)
                if not visible:
                    if 'fichier' in doc:
                        d = doc.get('visible_a_partir_de')
                        self.masques.append(f"{url}{doc['fichier']}" + (f" (publiée le {d})" if d else ''))
                    continue
                item = {'titre': doc['titre'], 'description': doc.get('description')}
                if 'lien' in doc:
                    item.update(url=doc['lien'], externe=True)
                elif 'fichier' in doc:
                    nomf = str(doc['fichier'])
                    if '/' in nomf or '\\' in nomf or nomf.startswith('.'):
                        erreur(f"{ou} : « {nomf} » doit être un simple nom de fichier placé dans le dossier")
                        continue
                    src = os.path.join(dossier, nomf)
                    if not os.path.isfile(src):
                        erreur(f"{ou} : fichier « {nomf} » introuvable dans {rel(dossier)}/")
                        continue
                    self.copies.append((src, os.path.join(SORTIE, url, nomf)))
                    ext = os.path.splitext(nomf)[1].lstrip('.').upper() or 'FICHIER'
                    item.update(url=nomf, format=ext, taille=taille_lisible(os.path.getsize(src)))
                else:
                    erreur(f"{ou} : il manque « fichier » (ou « lien »)")
                    continue
                if cle == 'corrections' and 'visible_a_partir_de' in doc:
                    self.programmes.append(f"{url}{doc.get('fichier')} (depuis le {doc['visible_a_partir_de']})")
                docs.append(item)
            if docs:
                rubriques.append({'cle': cle, 'nom': nom, 'icone': icone, 'docs': docs})
        # Fichiers présents mais non listés : jamais publiés, on le signale.
        for f in sorted(os.listdir(dossier)):
            p = os.path.join(dossier, f)
            if os.path.isfile(p) and not f.endswith('.yml') and f not in listes:
                avertir(f"{rel(p)} : présent mais non listé dans le .yml → NON publié")
        return rubriques

    @staticmethod
    def nom_conf(dossier):
        for n in ('chapitre.yml', 'theme.yml', 'niveau.yml', 'section.yml'):
            if os.path.isfile(os.path.join(dossier, n)):
                return n
        return '?.yml'

    @staticmethod
    def sous_dossiers(dossier, nom_conf):
        res = []
        for d in sorted(os.listdir(dossier)):
            p = os.path.join(dossier, d)
            if os.path.isdir(p) and os.path.isfile(os.path.join(p, nom_conf)):
                res.append((d, p))
            elif os.path.isdir(p) and Construction.nom_conf(p) == '?.yml':
                avertir(f"{rel(p)}/ : pas de {nom_conf}, dossier ignoré")
        return res

    def charger(self):
        niveaux = []
        for nom, chemin in self.sous_dossiers(CONTENU, 'niveau.yml'):
            conf = lire_yaml(os.path.join(chemin, 'niveau.yml'))
            if conf.get('masquer'):
                continue
            url_n = f"{nom}/"
            niveau = {'slug': nom, 'url': url_n, 'titre': conf.get('titre', nom), 'sous_titre': conf.get('sous_titre'),
                      'couleur': conf.get('couleur', 'n6'), 'ordre': conf.get('ordre', 99),
                      'rubriques': self.charger_documents(chemin, conf, url_n), 'themes': []}
            for tnom, tchemin in self.sous_dossiers(chemin, 'theme.yml'):
                tconf = lire_yaml(os.path.join(tchemin, 'theme.yml'))
                if tconf.get('masquer'):
                    continue
                url_t = f"{url_n}{tnom}/"
                theme = {'slug': tnom, 'titre': tconf.get('titre', tnom), 'numero': tconf.get('numero'),
                         'ordre': tconf.get('ordre', 99), 'rubriques': self.charger_documents(tchemin, tconf, url_t),
                         'chapitres': []}
                for cnom, cchemin in self.sous_dossiers(tchemin, 'chapitre.yml'):
                    cconf = lire_yaml(os.path.join(cchemin, 'chapitre.yml'))
                    if cconf.get('masquer'):
                        continue
                    url_c = f"{url_t}{cnom}/"
                    chap = {'slug': cnom, 'url': url_c, 'titre': cconf.get('titre', cnom), 'numero': cconf.get('numero'),
                            'ordre': cconf.get('ordre', 99), 'problematique': cconf.get('problematique'),
                            'rubriques': self.charger_documents(cchemin, cconf, url_c)}
                    if chap['rubriques']:          # un chapitre vide ne s'affiche pas
                        theme['chapitres'].append(chap)
                theme['chapitres'].sort(key=lambda c: (c['ordre'], c['slug']))
                niveau['themes'].append(theme)
            niveau['themes'].sort(key=lambda t: (t['ordre'], t['slug']))
            niveaux.append(niveau)
        niveaux.sort(key=lambda n: (n['ordre'], n['slug']))

        sections = []
        for nom, chemin in self.sous_dossiers(CONTENU, 'section.yml'):
            conf = lire_yaml(os.path.join(chemin, 'section.yml'))
            if conf.get('masquer'):
                continue
            url_s = f"{nom}/"
            sections.append({'slug': nom, 'url': url_s, 'titre': conf.get('titre', nom), 'sous_titre': conf.get('sous_titre'),
                             'rubriques': self.charger_documents(chemin, conf, url_s)})
        return niveaux, sections

    # --------------------------------------------------------------- découverte
    def charger_decouverte(self):
        sims = lire_yaml(os.path.join(DECOUVERTE, 'simulations-videos.yml')) if os.path.isfile(
            os.path.join(DECOUVERTE, 'simulations-videos.yml')) else {}
        groupes = []
        for g in sims.get('themes') or []:
            liens = []
            for l in g.get('liens') or []:
                if not l.get('url', '').startswith('https://'):
                    erreur(f"decouverte/simulations-videos.yml : lien « {l.get('titre')} » sans adresse https://")
                    continue
                dom = re.sub(r'^https://([^/]+).*$', r'\1', l['url'])
                liens.append({**l, 'domaine': dom, 'type': l.get('type', 'simulation')})
            if liens:
                groupes.append({'titre': g.get('titre'), 'liens': liens})

        exps = []
        chemin_exp = os.path.join(DECOUVERTE, 'experiences')
        if os.path.isdir(chemin_exp):
            for f in sorted(os.listdir(chemin_exp)):
                if not f.endswith('.yml'):
                    continue
                e = lire_yaml(os.path.join(chemin_exp, f))
                ou = f"decouverte/experiences/{f}"
                manque = [k for k in ('titre', 'materiel', 'etapes', 'observation', 'explication', 'securite') if not e.get(k)]
                if manque:
                    erreur(f"{ou} : il manque {', '.join(manque)}")
                    continue
                validee = e.get('validee') is True
                if not validee and not self.brouillons:
                    avertir(f"{ou} : pas encore validée (validee: true) → NON publiée")
                    continue
                exps.append({**e, 'slug': f[:-4], 'brouillon': not validee})

        quiz = []
        chemin_quiz = os.path.join(DECOUVERTE, 'quiz')
        if os.path.isdir(chemin_quiz):
            for f in sorted(os.listdir(chemin_quiz)):
                if not f.endswith('.yml'):
                    continue
                q = lire_yaml(os.path.join(chemin_quiz, f))
                ou = f"decouverte/quiz/{f}"
                if q.get('masquer'):
                    continue
                questions = []
                for i, qu in enumerate(q.get('questions') or []):
                    choix = [str(c) for c in (qu.get('choix') or [])]
                    rep = str(qu.get('reponse', ''))
                    if not qu.get('question') or len(choix) < 2:
                        erreur(f"{ou} › question {i + 1} : il faut « question » et au moins deux « choix »")
                        continue
                    if rep not in choix:
                        erreur(f"{ou} › question {i + 1} : la réponse « {rep} » ne fait pas partie des choix")
                        continue
                    questions.append({'question': qu['question'], 'choix': choix, 'reponse': choix.index(rep),
                                      'explication': qu.get('explication', '')})
                if questions:
                    quiz.append({'slug': f[:-4], 'titre': q.get('titre', f[:-4]), 'niveau': q.get('niveau'),
                                 'theme': q.get('theme'), 'description': q.get('description'), 'questions': questions})
        return groupes, exps, quiz

    # ------------------------------------------------------------------- rendu
    def ecrire(self, url, modele, **ctx):
        profondeur = url.count('/')
        ctx.update(racine='../' * profondeur, page_url=url, site=self.site, niveaux_nav=self.niveaux_nav,
                   date_construction=self.aujourdhui)
        html = self.env.get_template(modele).render(**ctx)
        chemin = os.path.join(SORTIE, url, 'index.html')
        os.makedirs(os.path.dirname(chemin), exist_ok=True)
        with open(chemin, 'w', encoding='utf-8', newline='\n') as f:
            f.write(html)

    def lancer(self):
        self.site = lire_yaml(os.path.join(CONTENU, 'site.yml'))
        niveaux, sections = self.charger()
        groupes, exps, quiz = self.charger_decouverte()
        if erreurs:
            return False
        self.niveaux_nav = [{'titre': n['titre'], 'url': n['url'], 'couleur': n['couleur']} for n in niveaux]

        if os.path.isdir(SORTIE):
            shutil.rmtree(SORTIE)
        os.makedirs(SORTIE)
        shutil.copytree(ASSETS, os.path.join(SORTIE, 'assets'))

        self.ecrire('', 'accueil.html', niveaux=niveaux, sections=sections,
                    nb_decouverte=(sum(len(g['liens']) for g in groupes), len(exps), len(quiz)))
        for n in niveaux:
            self.ecrire(n['url'], 'niveau.html', niveau=n, fil=[(n['titre'], None)])
            for t in n['themes']:
                for c in t['chapitres']:
                    fil = [(n['titre'], n['url']), (c['titre'], None)]
                    self.ecrire(c['url'], 'chapitre.html', niveau=n, theme=t, chapitre=c, fil=fil)
                # Les documents communs à un thème (fiche de révision…) sont listés sur la page du niveau.
        for s in sections:
            self.ecrire(s['url'], 'section.html', section=s, fil=[(s['titre'], None)])

        onglets = [('simulations', 'Simulations et vidéos', 'simulation'), ('experiences', 'Expériences maison', 'experience'),
                   ('quiz', 'Défis et quiz', 'quiz')]
        base_fil = [('Découverte', 'decouverte/')]
        self.ecrire('decouverte/', 'decouverte.html', onglets=onglets, onglet=None, fil=[('Découverte', None)],
                    nb=(sum(len(g['liens']) for g in groupes), len(exps), len(quiz)))
        self.ecrire('decouverte/simulations/', 'simulations.html', onglets=onglets, onglet='simulations', groupes=groupes,
                    fil=base_fil + [('Simulations et vidéos', None)])
        self.ecrire('decouverte/experiences/', 'experiences.html', onglets=onglets, onglet='experiences', experiences=exps,
                    fil=base_fil + [('Expériences maison', None)])
        self.ecrire('decouverte/quiz/', 'quiz-liste.html', onglets=onglets, onglet='quiz', quiz=quiz,
                    fil=base_fil + [('Défis et quiz', None)])
        for q in quiz:
            self.ecrire(f"decouverte/quiz/{q['slug']}/", 'quiz.html', onglets=onglets, onglet='quiz', quiz=q,
                        quiz_json=json.dumps(q['questions'], ensure_ascii=False).replace('</', '<\\/'),
                        fil=base_fil + [('Défis et quiz', 'decouverte/quiz/'), (q['titre'], None)])

        self.ecrire_404()
        for src, dst in self.copies:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
        return True

    def ecrire_404(self):
        # GitLab et GitHub servent 404.html depuis la racine : liens absolus impossibles, on reste simple.
        html = self.env.get_template('404.html').render(site=self.site)
        with open(os.path.join(SORTIE, '404.html'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(html)


def main():
    ap = argparse.ArgumentParser(description='Construit le site dans public/')
    ap.add_argument('--date', help='date à utiliser pour les corrections programmées (AAAA-MM-JJ)')
    ap.add_argument('--brouillons', action='store_true', help='affiche les expériences non validées (aperçu local)')
    ap.add_argument('--controle-depot-public', action='store_true',
                    help="échoue si un document masqué existe (à lancer avant d'envoyer vers un dépôt PUBLIC)")
    a = ap.parse_args()
    aujourdhui = dt.date.fromisoformat(a.date) if a.date else dt.date.today()

    if a.controle_depot_public:
        c = Construction(aujourdhui, False)
        c.site = {}
        c.charger()
        if c.masques:
            print("✗ ENVOI BLOQUÉ : ce dépôt est public, et ces documents masqués y seraient téléchargeables :")
            for m in c.masques:
                print(f"     • {m}")
            sys.exit(1)
        print("✓ Aucun document masqué : envoi possible vers un dépôt public.")
        return

    c = Construction(aujourdhui, a.brouillons)
    ok = c.lancer()
    for m in avertissements:
        print(f"  ⚠  {m}")
    if not ok:
        print("\n✗ Le site N'A PAS été construit. Corrige ces erreurs :")
        for m in erreurs:
            print(f"  ✗  {m}")
        sys.exit(1)
    print(f"\n✓ Site construit dans public/ (date utilisée : {aujourdhui.isoformat()})")
    print(f"  {len(c.copies)} documents publiés")
    if c.programmes:
        print("  Corrections publiées grâce à leur date :")
        for m in c.programmes:
            print(f"     • {m}")
    if c.masques:
        print(f"  {len(c.masques)} document(s) masqué(s), NON copié(s) :")
        for m in c.masques:
            print(f"     • {m}")
    if a.brouillons:
        print("  ⚠  Mode --brouillons : ne publie pas ce dossier tel quel.")


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    main()
