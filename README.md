# SuiviStages — Application Django GSA4

Application web de gestion et de suivi des stages académiques. Le projet est organisé pour être installé, exécuté et étudié progressivement.

## 1. Objectif fonctionnel

SuiviStages couvre le cycle d'un stage depuis le dépôt de la convention par l'étudiant jusqu'au suivi des rapports et au pilotage par la Direction.

### Acteurs et responsabilités

| Acteur | Responsabilités principales |de BILOA
|---|---|
| Étudiant | Déposer une convention, consulter son statut, soumettre des rapports |
| Scolarité | Consulter les demandes et affecter un enseignant référent |
| Enseignant référent | Examiner/refuser/valider une convention, commenter et valider les rapports |
| Direction | Consulter les indicateurs, suivre la charge des enseignants, envoyer des consignes |

## 2. Cycle de vie d'une convention

1. L'étudiant dépose une demande avec l'entreprise, les dates et éventuellement le fichier de convention.
2. La demande apparaît avec le statut `EN_ATTENTE_SCOLARITE`.
3. La Scolarité affecte un enseignant référent. Le statut devient `EN_ATTENTE_ENSEIGNANT`.
4. L'enseignant accepte ou refuse la convention. Le statut devient `VALIDEE` ou `REFUSEE`.
5. Si elle est validée, l'étudiant peut déposer des rapports d'étape.
6. L'enseignant annote chaque rapport et peut le marquer `A_CORRIGER` ou `VALIDE`.
7. La Direction consulte les tableaux de bord et peut envoyer des consignes à la Scolarité.

## 3. Arborescence

```text
suivistages_django/
├── manage.py
├── requirements.txt
├── README.md
├── .gitignore
├── suivistages/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
└── stages/
    ├── __init__.py
    ├── apps.py
    ├── admin.py
    ├── models.py
    ├── forms.py
    ├── decorators.py
    ├── views.py
    ├── urls.py
    ├── management/commands/seed_demo.py
    └── templates/stages/
        ├── base.html
        ├── login.html
        ├── etudiant/
        ├── enseignant/
        ├── scolarite/
        └── direction/
```

## 4. Installation sous Linux (Ubuntu)

Depuis le dossier du projet :

```bash
# Vérifier Python
python3 --version

# Créer et activer l'environnement virtuel
python3 -m venv .venv
source .venv/bin/activate

# Installer les dépendances
python -m pip install --upgrade pip
pip install -r requirements.txt

# Créer les tables de la base
python manage.py makemigrations stages
python manage.py migrate

# Créer les comptes et entreprises de démonstration
python manage.py seed_demo

# Démarrer le serveur local
python manage.py runserver
```

Ouvrir ensuite : http://127.0.0.1:8000/

Si la commande `python3 -m venv` échoue sous Ubuntu, installer le paquet système `python3-venv`, puis recommencer.

## 5. Comptes de démonstration

Mot de passe commun : `demo1234`

| Identifiant | Rôle |
|---|---|
| `etudiant1` | Étudiant |
| `etudiant2` | Étudiant |
| `enseignant1` | Enseignant référent |
| `enseignant2` | Enseignant référent |
| `scolarite1` | Scolarité |
| `direction1` | Direction |

Ces comptes sont destinés uniquement à un environnement pédagogique local. Ne pas conserver ces mots de passe en production.

## 6. Tests du parcours métier

1. Se connecter avec `etudiant1`.
2. Cliquer sur « Déposer une convention » et choisir une entreprise, des dates cohérentes et un fichier facultatif.
3. Se déconnecter puis se connecter avec `scolarite1`.
4. Affecter `enseignant1` au stage.
5. Se connecter avec `enseignant1`, ouvrir le stage et valider ou refuser la convention.
6. Si elle est validée, revenir avec `etudiant1` et déposer un rapport.
7. Revenir avec `enseignant1`, commenter le rapport et modifier son statut.
8. Se connecter avec `direction1` pour consulter les indicateurs et créer une consigne.

## 7. Rôle des principaux fichiers

- `models.py` : structure des données et relations entre les objets métier.
- `forms.py` : formulaires de saisie et validation des données.
- `views.py` : logique applicative, traitement des requêtes et sélection des données.
- `urls.py` : association entre les URL et les vues.
- `decorators.py` : contrôle d'accès selon le rôle de l'utilisateur.
- `templates/` : pages HTML affichées dans le navigateur.
- `admin.py` : interface d'administration Django.
- `seed_demo.py` : création de données de démonstration.

## 8. Modèle de données

- Un `Utilisateur` peut être étudiant, enseignant, membre de la scolarité ou membre de la direction.
- Une `Entreprise` peut accueillir plusieurs stages.
- Un `Stage` appartient à un étudiant et à une entreprise ; il peut être confié à un enseignant.
- Un `Stage` peut posséder plusieurs `Rapport`.
- Une `Consigne` est rédigée par un utilisateur ayant le rôle Direction.

## 9. Points pédagogiques et limites connues

Cette version est une base fonctionnelle destinée à un TP. Avant une mise en production, il faut notamment :
- remplacer `SECRET_KEY` par une variable d'environnement ;
- mettre `DEBUG = False` et définir précisément `ALLOWED_HOSTS` ;
- configurer une base de données de production et HTTPS ;
- contrôler le type, la taille et le contenu des fichiers téléversés ;
- prévoir sauvegardes, journalisation et tests automatisés ;
- ajouter une gestion plus complète des notifications et des historiques de décisions ;
- définir les règles métier exactes concernant les modifications après validation.

La base SQLite est choisie pour simplifier l'installation locale. Elle pourra être remplacée par PostgreSQL ou MySQL en adaptant `DATABASES` et les dépendances.

## 10. Commandes utiles

```bash
# Vérifier la configuration Django
python manage.py check

# Créer un compte administrateur
python manage.py createsuperuser

# Recréer les migrations après modification des modèles
python manage.py makemigrations
python manage.py migrate

# Accéder à l'administration
# http://127.0.0.1:8000/admin/
```
