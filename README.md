# Prévision des Besoins en Liquidité des GAB (ATM Cash Demand Forecasting) 💰

![Aperçu du projet](https://img.shields.io/badge/Status-Actif-success)
![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python)
![React](https://img.shields.io/badge/React-Vite-61DAFB?logo=react)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi)

Ce projet est une solution complète (Full-Stack) visant à prédire la demande quotidienne en argent liquide (cash) pour optimiser le remplissage des distributeurs automatiques de billets (GAB / ATM). 

L'application combine une analyse de séries temporelles avancée avec une interface utilisateur moderne et interactive.

## ✨ Fonctionnalités

- **Modélisation Avancée** : Utilisation du modèle **Prophet** (Meta) pour la prévision robuste des séries temporelles avec prise en compte des saisonnalités.
- **Backend API (FastAPI)** : Une API RESTful ultra-rapide servant les données historiques et générant des prévisions à la volée.
- **Frontend Moderne (React + Vite)** : Un tableau de bord premium (Glassmorphism, Dark Mode) pour visualiser graphiquement l'évolution de la demande en liquidité.
- **Exploration Data Science** : Des scripts (`build_notebook.py`, `run_notebook.py`) pour générer et exécuter un Notebook Jupyter d'expérimentation incluant aussi **TimeGPT** (Nixtla).

## 📂 Structure du Projet

```text
├── backend/                  # API REST en Python
│   ├── app.py                # Logique de l'API (FastAPI + Prophet)
│   └── requirements.txt      # Dépendances du backend
├── frontend/                 # Interface Web moderne
│   ├── src/                  # Code source React (App.jsx, index.css)
│   ├── package.json          # Dépendances Node.js
│   └── ...
├── data/                     # Dossier contenant les datasets (ex: NN5.csv)
├── build_notebook.py         # Script pour générer dynamiquement le notebook d'étude
├── run_notebook.py           # Script pour exécuter le notebook
└── notebook_prevision_liquidite.ipynb # Notebook Jupyter d'analyse (généré)
```

## 🚀 Installation & Exécution

Pour faire tourner l'application en local, vous devrez lancer le Backend et le Frontend en parallèle.

### 1. Démarrer le Backend (API)

Ouvrez un terminal à la racine du projet et exécutez :

```bash
# 1. Naviguer dans le dossier backend
cd backend

# 2. Installer les dépendances (recommandé dans un environnement virtuel)
pip install -r requirements.txt

# 3. Lancer le serveur FastAPI
python -m uvicorn app:app --reload
```
L'API sera disponible sur : `http://localhost:8000`. Vous pouvez consulter la documentation interactive sur `http://localhost:8000/docs`.

### 2. Démarrer le Frontend (Dashboard)

Ouvrez un **deuxième** terminal et exécutez :

```bash
# 1. Naviguer dans le dossier frontend
cd frontend

# 2. Installer les dépendances Node.js
npm install

# 3. Lancer le serveur de développement Vite
npm run dev
```
Le tableau de bord sera accessible via votre navigateur sur : `http://localhost:5173`.

### 3. Partie Data Science (Notebook)

Si vous souhaitez explorer les données ou tester le modèle TimeGPT via le Notebook Jupyter :
```bash
# Générer le notebook
python build_notebook.py

# Exécuter le notebook
python run_notebook.py
```

## 🛠️ Technologies Utilisées

- **Data Science / Modélisation** : Pandas, Numpy, Prophet, Nixtla (TimeGPT), Scikit-Learn.
- **Backend** : FastAPI, Uvicorn.
- **Frontend** : React.js, Vite, Recharts (Graphiques), Lucide-React (Icônes), Vanilla CSS (Glassmorphism).

---
*Projet développé dans le but de fournir un outil d'aide à la décision pour la gestion de trésorerie bancaire.*
