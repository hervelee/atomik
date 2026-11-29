# Mode d'emploi d'Atomik

*Atomik, la science sans ordonnance.*: le site de physique-chimie (6e et 4e).

| | Adresse |
|---|---|
| **Site principal (Forge)** | https://atomik-sciences.forge.apps.education.fr/atomik/ |
| **Miroir de secours (GitHub)** | https://hervelee.github.io/atomik/ |
| Projet sur la Forge (privé) | https://forge.apps.education.fr/atomik-sciences/atomik |
| Dépôt GitHub | https://github.com/hervelee/atomik |
| Dossier sur votre ordinateur | `Documents\site-physique-chimie` |

---

## 0. Le principe en 30 secondes

- **Tout le contenu est dans le dossier `contenu\`** : un dossier par niveau, puis par thème, puis par chapitre.
- **Chaque dossier contient un petit fichier `.yml`** (un fichier texte) qui liste les documents à afficher.
- **Un PDF n'est publié que s'il est écrit dans le `.yml`.** Un fichier posé dans le dossier mais absent du `.yml` n'est **jamais** mis en ligne. C'est voulu : rien ne fuit par erreur.
- Une **rubrique vide** (Activités, TP, À retenir, Cartes mentales, Exercices, S'entraîner, Corrections) **ne s'affiche pas**.
- Une fois vos modifications faites, vous demandez à Claude de **publier** (voir § 8).

```
contenu\
├─ site.yml                      ← nom du site, slogan, année
├─ methodes\section.yml          ← page « Méthodes » (6e et 4e)
├─ 6e\
│  ├─ niveau.yml                 ← titre, couleur, « Mon programme de l'année »
│  ├─ t1-matiere\
│  │  ├─ theme.yml               ← titre du thème + documents de tout le thème
│  │  ├─ ch1-etats-de-la-matiere\
│  │  │  ├─ chapitre.yml         ← titre, problématique, liste des documents
│  │  │  └─ *.pdf
│  │  ├─ ch2-les-melanges\ …
│  │  └─ ch3-separer-un-melange\ …
│  ├─ t2-mouvements\theme.yml    ← thème sans chapitre = affiché « Bientôt en ligne »
│  └─ …
└─ 4e\ …
decouverte\
├─ simulations-videos.yml        ← onglet « Simulations et vidéos »
├─ experiences\*.yml             ← onglet « Expériences maison » (un fichier par expérience)
└─ quiz\*.yml                    ← onglet « Défis et quiz » (un fichier par quiz)
```

### Pour modifier un fichier `.yml`
Clic droit sur le fichier, puis **Ouvrir avec**, puis **Bloc-notes**. Trois règles à respecter :
1. **Les espaces comptent.** Les lignes `- titre:` commencent par **2 espaces**, et `fichier:` / `visible:` par **4 espaces**. N'utilisez jamais la touche Tab.
2. Mettez les titres **entre guillemets droits** `"…"`, surtout s'ils contiennent `:` ou `'`.
3. Une ligne qui commence par `#` est un commentaire : elle est ignorée.

En cas d'erreur, rien n'est cassé : la construction **s'arrête**, l'ancien site reste en ligne, et le message indique le fichier et la ligne en cause.

---

## 1. Ajouter un document dans un chapitre existant

1. **Copiez** le PDF dans le dossier du chapitre, par exemple `contenu\6e\t1-matiere\ch3-separer-un-melange\`.
   Donnez-lui un nom **sans espace ni accent** : `activite-5-evaporation.pdf` plutôt que `Activité 5 évaporation.pdf`.
2. Ouvrez `chapitre.yml` et ajoutez **deux lignes** sous la bonne rubrique :

```yaml
activites:
  - titre: "Activité 4 – Récupérer un solide dissous"
    fichier: activite-4-solide-dissous.pdf
  - titre: "Activité 5 – L'évaporation"          # ← nouveau
    fichier: activite-5-evaporation.pdf           # ← nouveau
```

Les rubriques possibles, dans l'ordre d'affichage :

| Clé dans le `.yml` | Affiché sur le site |
|---|---|
| `activites` | Activités |
| `tp` | TP |
| `a_retenir` | À retenir (traces écrites) |
| `cartes_mentales` | Cartes mentales |
| `exercices` | Exercices |
| `evaluations` | S'entraîner (évaluations) |
| `corrections` | Corrections (**masquées par défaut**, voir § 3) |

Si la rubrique n'existe pas encore dans le fichier, ajoutez-la : le nom suivi de `:`, puis les documents en dessous.

**Options facultatives** d'un document :
```yaml
  - titre: "Exercices – version adaptée"
    fichier: exercices-adaptes.pdf
    description: "Les mêmes exercices, avec plus d'aide"   # petite ligne grise sous le titre
  - titre: "Une vidéo sur Tube"
    lien: "https://tube-sciences-technologies.apps.education.fr/w/…"   # un lien à la place d'un fichier
```

**Pour retirer un document du site**, supprimez ses deux lignes, ou ajoutez `visible: false` (le PDF reste alors dans votre dossier).

---

## 2. Ajouter un chapitre

1. Dans le dossier du thème, créez un dossier nommé `ch4-un-nom-court`, par exemple `contenu\6e\t1-matiere\ch4-melange-et-transformation\`.
2. Copiez-y vos PDF.
3. Créez-y un fichier `chapitre.yml` :

```yaml
titre: "Quand un mélange transforme la matière"
numero: 4
ordre: 4                     # position dans la liste du thème
problematique: "Que se passe-t-il quand on mélange certaines substances ?"

activites:
  - titre: "Activité 1 – …"
    fichier: activite-1.pdf

a_retenir:
  - titre: "…"
    fichier: a-retenir.pdf
```

Astuce : le plus simple est de **copier le `chapitre.yml` d'un autre chapitre** et de le modifier.

**Nouveau thème** (par exemple « Les mouvements », qui est déjà prévu) : créez un dossier de chapitre **à l'intérieur** de `contenu\6e\t2-mouvements\`. Le thème cesse alors d'afficher « Bientôt en ligne ».

**Documents communs à tout un thème** (fiche de révision, évaluation du thème…) : listez-les dans le `theme.yml`, avec les mêmes rubriques. Ils s'affichent sous les chapitres, dans « Pour tout le thème ».

**Masquer un chapitre entier** en préparation : ajoutez `masquer: true` en haut de son `chapitre.yml`.

---

## 3. Les corrections : masquées tant que vous ne les activez pas

**Une correction sans indication n'est jamais publiée.** Elle n'est ni affichée ni copiée sur le site. Pour chacune, choisissez :

```yaml
corrections:
  - titre: "Correction – activité 1"
    fichier: correction-activite-1.pdf
    visible: true                        # ← publiée maintenant

  - titre: "Correction – activité 2"
    fichier: correction-activite-2.pdf
    visible: false                       # ← masquée (non publiée)

  - titre: "Corrigé – évaluation"
    fichier: correction-evaluation.pdf
    visible_a_partir_de: 2027-01-15      # ← publiée automatiquement le 15 janvier 2027 au matin
```

- **Avec une date** (format `AAAA-MM-JJ`), le site est reconstruit **chaque matin vers 5 h**. La correction apparaît d'elle-même le jour venu, sans que vous ayez rien à faire.
- `visible: false` et `visible_a_partir_de` fonctionnent aussi pour **n'importe quel document** : une activité à révéler plus tard, par exemple.

### ⚠️ Important : le miroir GitHub est public
Le **dépôt** GitHub (le code source, pas seulement le site) est public. Un document masqué qui y serait envoyé pourrait être téléchargé par un élève débrouillard. C'est pourquoi un **garde-fou bloque l'envoi vers GitHub** tant qu'un document masqué existe. Dans ce cas, Claude vous le signalera.

Trois solutions :
- **La meilleure** : passez le dépôt GitHub en **privé**. Pour cela, demandez l'offre gratuite **GitHub Education – Teacher** sur https://education.github.com. Une fois acceptée, demandez à Claude : *« Passe le dépôt GitHub d'Atomik en privé et désactive le garde-fou. »*
- En attendant, vous pouvez **garder les corrections pas encore prêtes hors du dossier `contenu\`**, et les ajouter au moment de les activer.
- Ou publier sur la Forge seulement (elle est privée, donc sans risque) et mettre GitHub à jour plus tard.

---

## 4. Ajouter un quiz

Créez un fichier dans `decouverte\quiz\`, par exemple `6e-les-melanges.yml`. Le plus simple est de copier un quiz existant.

```yaml
titre: "Les mélanges"
niveau: 6e                      # 6e ou 4e
theme: "La matière"
description: "8 questions pour réviser le chapitre 2."

questions:
  - question: "Un mélange dans lequel on distingue plusieurs constituants est…"
    choix: ["homogène", "hétérogène"]
    reponse: "hétérogène"         # recopiée EXACTEMENT comme dans « choix »
    explication: "On voit au moins deux constituants : le mélange est hétérogène."

  - question: "L'eau salée est un mélange homogène."
    choix: ["Vrai", "Faux"]
    reponse: "Vrai"
    explication: "On ne distingue pas le sel dissous : le mélange est homogène."
```

- Le quiz apparaît tout seul dans l'onglet **Défis et quiz**.
- Si la `reponse` ne correspond à aucun `choix`, la construction s'arrête et indique la question fautive.
- Pour retirer un quiz du site sans le supprimer : ajoutez `masquer: true`.

---

## 5. Ajouter une expérience maison

Créez un fichier dans `decouverte\experiences\`, par exemple `ballon-qui-gonfle.yml`. Copiez `sucre-qui-disparait.yml` comme modèle. **Toutes ces rubriques sont obligatoires** :

```yaml
titre: "…"
niveaux: [6e]
duree: "15 min"
question: "…"                   # facultatif
materiel:
  - "…"
etapes:
  - "…"
observation: "Ce qu'on observe…"
explication: "Pourquoi…"
securite: "La consigne de sécurité…"
validee: true                   # ← SANS cette ligne, l'expérience n'est PAS publiée
```

Tant que la ligne `validee: true` est absente, l'expérience reste un brouillon que vous seul voyez dans l'aperçu local (§ 7). C'est le cas de l'exemple « Le sucre a-t-il disparu ? » : relisez-le, puis ajoutez `validee: true` s'il vous convient.

---

## 6. Ajouter une simulation ou une vidéo

Dans `decouverte\simulations-videos.yml`, ajoutez un lien sous le bon thème :

```yaml
      - titre: "Le nom de la simulation"
        url: "https://phet.colorado.edu/fr/simulations/…"
        type: simulation            # ou : video
        niveaux: [6e, 4e]
        commentaire: "Ce que l'élève doit faire ou observer."
```

Pour les vidéos, privilégiez **Tube** (`https://tube-sciences-technologies.apps.education.fr/…`), sans publicité ni traceur. Si vous utilisez YouTube, prenez l'adresse en `https://www.youtube-nocookie.com/embed/…`.

---

## 7. Voir le site sur votre ordinateur avant de publier (facultatif)

Dans PowerShell :

```powershell
cd $HOME\Documents\site-physique-chimie
```
```powershell
.\.venv\Scripts\python.exe construire.py --brouillons
```
```powershell
.\.venv\Scripts\python.exe -m http.server 8765 --directory public
```

Ouvrez ensuite http://localhost:8765 dans votre navigateur, et faites **Ctrl + C** dans PowerShell pour arrêter.

- `--brouillons` affiche aussi les expériences non validées. Ce mode sert seulement à l'aperçu : la publication en ligne ne les montre jamais.
- `--date 2027-01-15` simule une date, pour vérifier qu'une correction programmée apparaîtra bien.
- Le message de construction liste les documents **masqués** et les fichiers **présents mais non listés** dans un `.yml`.

Vous pouvez aussi simplement demander à Claude : *« Montre-moi l'aperçu d'Atomik. »*

---

## 8. Publier une mise à jour : la phrase à dire à Claude

Ouvrez Claude Code dans le dossier `Documents\site-physique-chimie`, puis dites :

> **« Publie la mise à jour d'Atomik. »**

Ajoutez ce que vous avez changé si vous voulez qu'il vérifie en particulier :

> « Publie la mise à jour d'Atomik : j'ai ajouté le chapitre 4 de 6e et activé la correction de l'activité 2 du chapitre 3. »

Claude va alors :
1. construire le site et vous signaler les erreurs ou les fichiers oubliés ;
2. vérifier qu'aucun document masqué n'irait sur le dépôt public GitHub ;
3. enregistrer la modification sous le pseudonyme **Atomik** ;
4. l'envoyer vers la **Forge**, puis vers **GitHub** ;
5. vérifier que les deux adresses affichent bien la nouvelle version (comptez 1 à 10 minutes pour la Forge).

**Faire la même chose vous-même** (sans Claude), dans PowerShell :
```powershell
cd $HOME\Documents\site-physique-chimie
```
```powershell
.\.venv\Scripts\python.exe construire.py
```
```powershell
git add -A
```
```powershell
git commit -m "Mise à jour du site"
```
```powershell
git push origin main
```
```powershell
git push github main
```

---

## 9. Ce qui ne doit JAMAIS aller sur le site

- **Aucun document avec des noms d'élèves** : plans de classe, listes, suivis, copies, photos de classe.
- **Les documents enseignant** : fiches prof, progressions, programmations.
- Les documents **d'autres auteurs** dont vous n'avez pas le droit de diffusion (fiches trouvées sur d'autres sites, pages de manuels).

Ne les copiez pas dans `contenu\`. Même non listés dans un `.yml`, ils iraient dans le **dépôt**.

---

## 10. Entretien : les dates à retenir

| Quand | Quoi faire |
|---|---|
| **Avant le 31/07/2027** | Le **jeton de la Forge** expire. Recréez-en un : Forge → avatar → Préférences → Jetons d'accès → **Ajouter un nouveau jeton → Ancien jeton**, avec les portées `read_repository` et `write_repository`. À la prochaine publication, Windows redemandera le mot de passe : collez le nouveau jeton. |
| **Pendant les vacances** | GitHub met en pause la reconstruction quotidienne d'un dépôt resté **60 jours sans mise à jour**. Après une publication à la rentrée, tout repart. La Forge, elle, n'est pas concernée. |
| **À la rentrée** | Mettez à jour `annee` dans `contenu\site.yml`, et remplacez les « Programme de l'année ». |
| **Nouvel ordinateur** | Demandez à Claude : *« Réinstalle le projet Atomik sur cet ordinateur. »* Il récupérera le dépôt depuis la Forge, recréera l'environnement Python et réinstallera le garde-fou (`outils\pre-push` à copier dans `.git\hooks\`). |

---

## 11. Si quelque chose ne va pas

| Problème | Solution |
|---|---|
| « ✗ Le site N'A PAS été construit » | Lisez la ligne `✗` : elle indique le fichier, la rubrique et le numéro du document. C'est le plus souvent une faute de frappe dans le nom du fichier, ou un problème d'espaces. |
| « présent mais non listé → NON publié » | C'est normal si le fichier ne doit pas être publié. Sinon, ajoutez-le dans le `.yml`. |
| « ENVOI BLOQUÉ : ce dépôt est public… » | C'est le garde-fou du § 3 : un document masqué empêche l'envoi vers GitHub. |
| Le site Forge n'a pas changé | Allez dans le projet Forge → **Compilation → Pipelines**. La publication peut attendre plusieurs minutes dans la file. |
| Un élève voit encore l'ancienne version | Il doit recharger la page (en tirant l'écran vers le bas sur un téléphone). |

Le générateur est le fichier `construire.py`. L'apparence du site est réglée dans `assets\css\style.css` (couleurs en haut du fichier), et la structure des pages dans `modeles\`.
