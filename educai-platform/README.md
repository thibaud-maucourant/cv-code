# EducAI Platform

**Plateforme éducative intelligente** pour élèves, professeurs et adultes en reconversion professionnelle.

## 📌 Description

EducAI est une plateforme qui utilise l'IA pour générer des **exercices personnalisés** adaptés aux :
- **Centres d'intérêt** de l'utilisateur (ex. : foot, pizza, code)
- **Besoins spécifiques** (TDAH, dyslexie, etc.)
- **Niveau de difficulté** (facile, moyen, difficile, expert)
- **Domaines** (maths, français, code, maçonnerie, cuisine, etc.)

## 🚀 Fonctionnalités

### ✅ Implémentées (MVP)
- **Génération d'exercices personnalisés** par IA
- **Adaptation thématique** (ex. : problèmes de maths avec des scénarios de foot)
- **Système de correction automatique** avec feedback détaillé
- **Gestion des utilisateurs** (élèves, professeurs, adultes)
- **Profil utilisateur** avec préférences et besoins spécifiques
- **Interface moderne** avec Next.js et Tailwind CSS

### 🔜 À venir
- **Examens finaux** avec projets concrets
- **Mode audio** (reconnaissance vocale)
- **Tableau de bord** avec suivi des progrès
- **Extension aux métiers** (maçonnerie, bâtiment, cuisine, etc.)
- **Système de recommandation** basé sur les performances

## 🛠 Technologies

### Backend
- **Framework** : FastAPI (Python)
- **Base de données** : SQLite (MVP) / PostgreSQL
- **IA** : Génération d'exercices personnalisés
- **Authentification** : JWT

### Frontend
- **Framework** : Next.js (React)
- **UI** : Tailwind CSS
- **État** : React Hooks
- **Requêtes HTTP** : Axios

## 📁 Structure du Projet

```
educai-platform/
├── backend/               # API FastAPI
│   ├── main.py           # Point d'entrée
│   ├── models/           # Modèles de données
│   ├── routes/           # Endpoints API
│   ├── ai/               # Logique IA
│   └── database/         # Configuration DB
│
├── frontend/             # Application Next.js
│   ├── pages/            # Pages
│   ├── components/       # Composants React
│   ├── styles/           # CSS/Tailwind
│   └── types/            # Types TypeScript
│
└── data/                 # Données statiques
    ├── school/           # Matières scolaires
    └── trades/           # Métiers
```

## 🏃‍♂️ Démarrage Rapide

### Prérequis
- Python 3.9+
- Node.js 18+
- npm ou yarn

### Installation

#### 1. Cloner le dépôt
```bash
git clone https://github.com/thibaud-maucourant/cv-code.git
cd cv-code/educai-platform
```

#### 2. Configurer le backend
```bash
cd backend

# Créer un environnement virtuel (recommandé)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate   # Windows

# Installer les dépendances
pip install -r requirements.txt

# Copier le fichier d'environnement
cp .env.example .env

# Démarrer le serveur FastAPI
uvicorn main:app --reload
```

Le backend sera accessible à : `http://localhost:8000`

#### 3. Configurer le frontend
```bash
cd ../frontend

# Installer les dépendances
npm install

# Démarrer l'application Next.js
npm run dev
```

Le frontend sera accessible à : `http://localhost:3000`

## 🎯 Utilisation

### Générer un exercice personnalisé
```bash
# Requête POST vers /api/exercises/generate
curl -X POST "http://localhost:8000/api/exercises/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "domain": "maths",
    "difficulty": "moyen",
    "interests": ["foot"],
    "special_needs": ["TDAH"]
  }'
```

### Exemple de réponse
```json
{
  "domain": "maths",
  "difficulty": "moyen",
  "question": "Un joueur a marqué 5 buts hier et 3 aujourd'hui. Combien de buts en tout ?",
  "theme": "foot",
  "hint": "Additionnez les deux nombres.",
  "expected_answer": "8",
  "expected_answer_type": "number"
}
```

## 📖 API Documentation

L'API est documentée avec **Swagger UI** :
- Accédez à : `http://localhost:8000/docs`
- Ou en format ReDoc : `http://localhost:8000/redoc`

### Endpoints principaux

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/api/exercises/generate` | Génère un exercice personnalisé |
| POST | `/api/exercises/generate-multiple` | Génère plusieurs exercices |
| POST | `/api/exercises/evaluate` | Évalue une réponse d'utilisateur |
| GET | `/api/domains/` | Liste tous les domaines disponibles |
| POST | `/api/users/register` | Inscrit un nouvel utilisateur |
| POST | `/api/users/token` | Authentifie un utilisateur |

## 🎨 Personnalisation

### Ajouter un nouveau domaine
1. Ajoutez le domaine dans `backend/models/domain.py`
2. Ajoutez des exercices pour ce domaine dans `backend/ai/exercise_generator.py`

### Ajouter des thèmes de personnalisation
Modifiez le dictionnaire `THEME_REPLACEMENTS` dans `backend/ai/exercise_generator.py` :
```python
THEME_REPLACEMENTS = {
    "nouveau_theme": {
        Domain.MATHS: {
            "ancien_texte": "nouveau_texte",
        },
        Domain.FRENCH: {
            "ancien_texte": "nouveau_texte",
        },
    },
}
```

## 🌍 Déploiement

### Backend (FastAPI)
- **Hébergement** : Railway, Render, AWS, etc.
- **Variables d'environnement** :
  ```
  DATABASE_URL=postgresql://user:password@host:port/database
  SECRET_KEY=votre_cle_secrete
  ```

### Frontend (Next.js)
- **Hébergement** : Vercel, Netlify, AWS
- **Variables d'environnement** :
  ```
  NEXT_PUBLIC_API_URL=https://votre-api-url.com
  ```

## 🤝 Contribution

Les contributions sont les bienvenues !

1. Forkez le projet
2. Créez une branche (`git checkout -b feature/nouvelle-fonctionnalite`)
3. Commitez vos changements (`git commit -m 'Ajout nouvelle fonctionnalité'`)
4. Poussez vers la branche (`git push origin feature/nouvelle-fonctionnalite`)
5. Ouvrez une Pull Request

## 📄 Licence

Ce projet est sous licence **MIT**.

## 📞 Contact

Pour toute question ou suggestion, contactez :
- **Email** : thibaud.maucourant@example.com
- **GitHub** : [@thibaud-maucourant](https://github.com/thibaud-maucourant)

---

**Objectif** : 80-90% de réussite aux examens grâce à une pédagogie personnalisée et adaptative ! 🎓
