# 🛡️ FakeGuard — Détection de Fake News et Contenus Nocifs via IA
### Prototype intelligent adapté au contexte mauritanien

---

## 📋 Description du projet

FakeGuard est un système basé sur l'intelligence artificielle permettant de détecter automatiquement les contenus nocifs sur les réseaux sociaux (Facebook), notamment :

| Catégorie | Description |
|-----------|-------------|
| 🔴 Fake News | Fausses informations délibérément diffusées |
| 🟣 Discours de Haine | Contenu incitant à la haine envers un groupe |
| 🟠 Cyberharcèlement | Harcèlement, intimidation ou menaces en ligne |
| 🟡 Désinformation | Informations trompeuses sans vérification |
| 🟤 Contenu Dangereux | Contenus pouvant causer un préjudice physique |
| 🟢 Contenu Sûr | Contenu ne présentant pas de risque détecté |

### Langues supportées
- 🇫🇷 Français
- 🇸🇦 Arabe
- 🤝 Hassaniya (en cours d'amélioration)

---

## 🏗️ Architecture du projet

```
fakeguard/
├── backend/                    # Django + DRF
│   ├── fakeguard/             # Configuration principale
│   │   ├── settings.py        # Paramètres Django
│   │   └── urls.py            # URLs principales
│   ├── authentication/        # Gestion des utilisateurs
│   ├── content_analysis/      # Modèles de données
│   ├── facebook_collector/    # Collecte via Apify
│   ├── ai_engine/             # Moteur d'analyse IA
│   ├── dashboard/             # API du tableau de bord
│   ├── requirements.txt       # Dépendances Python
│   └── manage.py
├── frontend/                  # React.js
│   ├── src/
│   │   ├── App.jsx            # Application principale
│   │   └── index.js           # Point d'entrée
│   └── package.json
├── scripts/
│   └── create_database.sql    # Script SQL MySQL
└── README.md
```

---

## ⚙️ Installation et configuration

### Prérequis

- **Python** 3.10+
- **Node.js** 18+
- **WampServer** 3.x (MySQL 5.7+)
- **Git**

---

### 📦 Étape 1 — Base de données MySQL (WampServer)

1. Démarrez **WampServer** et assurez-vous que MySQL est en cours d'exécution (icône verte)
2. Ouvrez **phpMyAdmin** : http://localhost/phpmyadmin
3. Connectez-vous avec : `root` / *(mot de passe vide par défaut)*
4. Cliquez sur **SQL** (onglet en haut)
5. Copiez-collez le contenu de `scripts/create_database.sql` et exécutez

**OU** via la ligne de commande WampServer :
```bash
mysql -u root < scripts/create_database.sql
```

---

### 🐍 Étape 2 — Backend Django

```bash
# Aller dans le dossier backend
cd fakeguard/backend

# Créer un environnement virtuel Python
python -m venv venv

# Activer l'environnement virtuel
# Windows :
venv\Scripts\activate
# Linux/Mac :
source venv/bin/activate

# Installer les dépendances
pip install -r requirements.txt

# Si mysqlclient échoue sous Windows, utiliser PyMySQL :
# pip install PyMySQL
# Puis ajouter en haut de fakeguard/settings.py :
# import pymysql; pymysql.install_as_MySQLdb()
```

#### Configuration du token Apify

Créez un fichier `.env` dans le dossier `backend/` :
```env
APIFY_API_TOKEN=votre_token_apify_ici
DJANGO_SECRET_KEY=votre-cle-secrete-unique
```

Ou modifiez directement dans `fakeguard/settings.py` :
```python
APIFY_API_TOKEN = 'votre_token_apify_ici'
```

> 📌 **Obtenir un token Apify** : Créez un compte sur https://apify.com → Settings → Integrations → API tokens

#### Migrations et initialisation

```bash
# Créer les tables Django (en plus des tables SQL créées manuellement)
python manage.py makemigrations authentication content_analysis
python manage.py migrate

# Créer le compte administrateur initial
python manage.py create_admin
# → Email : admin@fakeguard.mr
# → Mot de passe : admin123

# Insérer les données de démonstration (optionnel)
python manage.py seed_demo_data

# Démarrer le serveur Django
python manage.py runserver
# → http://localhost:8000
```

---

### ⚛️ Étape 3 — Frontend React

```bash
# Dans un nouveau terminal
cd fakeguard/frontend

# Installer les dépendances Node.js
npm install

# Démarrer le serveur de développement React
npm start
# → http://localhost:3000
```

---

### 🚀 Accès à l'application

| Interface | URL | Description |
|-----------|-----|-------------|
| **Application principale** | http://localhost:3000 | Interface React |
| **API Backend** | http://localhost:8000/api/v1/ | Django REST Framework |
| **Admin Django** | http://localhost:8000/admin/ | Administration Django |
| **phpMyAdmin** | http://localhost/phpmyadmin | Base de données MySQL |

**Identifiants par défaut :**
- Email : `admin@fakeguard.mr`
- Mot de passe : `admin123`

---

## 🔌 API REST — Documentation des endpoints

### Authentification
| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/api/v1/auth/login/` | Connexion — retourne token JWT |
| POST | `/api/v1/auth/logout/` | Déconnexion |
| GET/PUT | `/api/v1/auth/profile/` | Profil utilisateur |
| POST | `/api/v1/auth/change-password/` | Modifier le mot de passe |

### Collecte Facebook
| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/api/v1/collector/start/` | Lancer une collecte Apify |
| GET | `/api/v1/collector/jobs/` | Liste des jobs de collecte |
| GET | `/api/v1/collector/jobs/{id}/status/` | Statut d'un job |
| POST | `/api/v1/collector/manual/` | Saisie manuelle d'un contenu |
| GET | `/api/v1/collector/verify-token/` | Vérifier le token Apify |

### Analyse IA
| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/api/v1/ai/analyze/` | Analyser un contenu par ID |
| POST | `/api/v1/ai/analyze-text/` | Analyser un texte directement |
| POST | `/api/v1/ai/batch-analyze/` | Analyse en lot |
| PUT | `/api/v1/ai/validate/{id}/` | Validation humaine d'une analyse |

### Tableau de bord
| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/api/v1/dashboard/stats/` | Statistiques globales |
| GET | `/api/v1/dashboard/timeline/` | Données temporelles (graphiques) |
| GET | `/api/v1/dashboard/contents/` | Liste des contenus (paginée) |
| GET | `/api/v1/dashboard/contents/{id}/` | Détail d'un contenu |

---

## 🤖 Moteur d'IA — Architecture

### Approche hybride

```
Texte entrant
     │
     ▼
┌─────────────────────────────────┐
│  1. Prétraitement               │
│  - Normalisation Unicode        │
│  - Suppression URLs/mentions    │
│  - Lowercase                    │
└─────────────────────────────────┘
     │
     ▼
┌─────────────────┐  ┌──────────────────────────────┐
│ Règles Keywords │  │ Modèle ML (si disponible)    │
│ fr + ar + hsn   │  │ XLM-RoBERTa multilingual     │
│ Score: 0.0-1.0  │  │ HuggingFace Transformers     │
└────────┬────────┘  └──────────────┬───────────────┘
         │                          │
         └──────────┬───────────────┘
                    ▼
         ┌──────────────────────┐
         │  Combinaison scores  │
         │  50% règles + 50% ML │
         └──────────────────────┘
                    │
                    ▼
         ┌──────────────────────┐
         │  Catégorie + Confiance│
         │  + Mots-clés détectés │
         └──────────────────────┘
```

### Améliorer les modèles IA

Pour des résultats de meilleure qualité, installez les modèles pré-entraînés :

```bash
# Modèle multilingue (français + arabe)
pip install transformers torch sentencepiece

# Télécharger les modèles (automatique au premier lancement)
# - XLM-RoBERTa Base (multilingue)
# - CamemBERT (français)
# - CAMeL BERT (arabe)
```

---

## 🔒 Sécurité et conformité

- ✅ Collecte **uniquement** de contenus publiquement accessibles
- ✅ Conformité avec les CGU des plateformes (via Apify)
- ✅ Authentification JWT sécurisée
- ✅ Validation humaine obligatoire avant toute action
- ✅ Journal d'activité complet (audit trail)
- ✅ Référence aux textes juridiques mauritaniens

### Textes juridiques mauritaniens référencés

| Texte | Application |
|-------|-------------|
| Loi n° 2016-019 relative à la cybercriminalité | Fake news, harcèlement électronique |
| Code pénal mauritanien - Art. 306 | Incitation à la haine raciale/religieuse |
| Code pénal mauritanien - Art. 178 | Incitation à la violence |

---

## 🛣️ Feuille de route (Roadmap)

- [x] Analyse de texte (français + arabe)
- [x] Collecte Facebook via Apify
- [x] Interface d'administration
- [x] Validation humaine
- [ ] Intégration TikTok (prévu)
- [ ] Modèle hassaniya dédié
- [ ] Analyse d'images et vidéos
- [ ] Alertes automatiques
- [ ] Export PDF des rapports
- [ ] API mobile

---

## 👨‍💻 Développement

**Stack technologique :**
- Backend : Django 4.2 + Django REST Framework
- Frontend : React 18
- Base de données : MySQL 8 (WampServer)
- IA/NLP : HuggingFace Transformers + scikit-learn
- Collecte : API Apify
- Authentification : JWT (SimpleJWT)

---

## ⚠️ Avertissement important

> Ce système constitue une **aide à l'analyse** et ne remplace pas une décision humaine. Toute décision concernant un contenu doit être validée par un analyste qualifié. Les résultats de l'IA peuvent contenir des erreurs.

---

*Projet développé dans le cadre d'une recherche universitaire sur la détection automatique de contenus nocifs en Mauritanie.*
# PI-S4
