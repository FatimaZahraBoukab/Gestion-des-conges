# 🏖️ Système de Gestion des Congés

## 📋 Description

Application Python en ligne de commande pour gérer les demandes de congés d'une petite entreprise (10-15 employés). Le système utilise une architecture orientée objet avec persistance des données dans une base SQLite.

## ✨ Fonctionnalités

- **Gestion des employés** : Création et suivi des employés avec leur solde de congés
- **Demandes de congés** : Création de demandes avec 3 types (Annuel, Exceptionnel, Maladie)
- **Validation RH** : Interface pour accepter ou refuser les demandes en attente
- **Contrôle du solde** : Vérification automatique de la disponibilité des jours
- **Historique** : Consultation de toutes les demandes par employé
- **Polymorphisme** : Règles de déduction différentes selon le type de congé

## 🏗️ Architecture

Le projet suit une architecture en couches respectant les principes SOLID :

```
├── main.py              # Point d'entrée de l'application
├── models.py            # Classes métier (Employe, DemandeConge, etc.)
├── database.py          # Gestion de la connexion SQLite
├── dao.py               # Couche d'accès aux données (DAO)
├── service.py           # Logique métier et orchestration
├── interface.py         # Interface utilisateur console
├── test_scenario.py     # Scénario de test automatique
└── conges.db            # Base de données SQLite (générée automatiquement)
```

### Diagramme de classes simplifié

```
Employe
├── Attributs privés : id, matricule, nom, prenom, service, solde_conges
└── Méthodes : getters/setters, deduire_jours()

DemandeConge (Classe abstraite)
├── Attributs : employe_id, date_debut, date_fin, statut, commentaire
├── Méthodes abstraites : get_type_conge(), calculer_jours_deduits()
└── Classes filles :
    ├── CongeAnnuel (déduit tous les jours)
    ├── CongeExceptionnel (ne déduit aucun jour)
    └── CongeMaladie (3 premiers jours gratuits)

GestionConges
├── Orchestration de la logique métier
└── Utilise EmployeDAO et DemandeCongeDAO

EmployeDAO / DemandeCongeDAO
└── Encapsulent toutes les requêtes SQL
```

## 🗄️ Schéma de base de données

```sql
-- Table employes
CREATE TABLE employes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    matricule TEXT UNIQUE NOT NULL,
    nom TEXT NOT NULL,
    prenom TEXT NOT NULL,
    service TEXT,
    solde_conges INTEGER NOT NULL
);

-- Table demandes_conge
CREATE TABLE demandes_conge (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employe_id INTEGER NOT NULL,
    date_debut TEXT NOT NULL,
    date_fin TEXT NOT NULL,
    type_conge TEXT NOT NULL,
    statut TEXT NOT NULL,
    commentaire TEXT,
    FOREIGN KEY (employe_id) REFERENCES employes(id)
);
```

## 🚀 Installation et utilisation

### Prérequis

- Python 3.7 ou supérieur
- Module `sqlite3` (inclus dans Python standard)

### Installation

```bash
# Cloner le dépôt
git clone https://github.com/FatimaZahraBoukab/Gestion-des-conges
cd gestion-conges

# Aucune dépendance externe à installer !
```

### Initialisation de la base de données

La base de données est créée automatiquement au premier lancement. Le fichier `conges.db` sera généré dans le répertoire du projet.

### Lancement de l'application

#### Mode interactif (menu principal)

```bash
python main.py
```

#### Mode test automatique

```bash
python main.py --test
```

## 🎯 Concepts POO illustrés

### 1. Encapsulation
- Attributs privés (`__attribut`) dans toutes les classes
- Accès contrôlé via des `@property` et setters
- Validation dans les setters (ex: solde négatif interdit)

### 2. Héritage
- `DemandeConge` : classe abstraite de base
- Classes filles : `CongeAnnuel`, `CongeExceptionnel`, `CongeMaladie`

### 3. Polymorphisme
- Méthode `calculer_jours_deduits()` redéfinie dans chaque classe fille
- Comportement différent selon le type de congé

### 4. Abstraction
- Classe `DemandeConge` avec méthodes abstraites
- Séparation claire entre interface et implémentation

### 5. Séparation des responsabilités
- **Models** : logique métier pure
- **DAO** : accès aux données SQL
- **Service** : orchestration
- **Interface** : interaction utilisateur

## 🛡️ Gestion des erreurs

Le système gère proprement :
- ✅ Dates invalides (fin avant début)
- ✅ Solde insuffisant
- ✅ Employé inexistant
- ✅ Matricule en double
- ✅ Demande déjà traitée
- ✅ Erreurs SQL

## 📈 Évolutivité

Le système peut facilement être étendu pour :
- Ajouter de nouveaux types d'absences (Formation, Télétravail)
- Implémenter des règles métier complexes
- Ajouter un système d'authentification
- Générer des rapports et statistiques
- Créer une interface web (Flask/Django)

## 👥 Auteur

Projet réalisé dans le cadre du cours de Programmation Orientée Objet en Python.

## 📝 Licence

Projet académique - Usage éducatif uniquement
