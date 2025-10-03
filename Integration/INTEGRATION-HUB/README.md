# 🚀 INTEGRATION-HUB
## Serveur Central d'Intégration - Track A, B, C

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-13+-blue.svg)](https://www.postgresql.org/)

## 🎯 Objectif

Serveur central unifiant les projets Track A (FACE), Track B (MAPAQ) et Track C (INTEG-UTILS) dans un écosystème commun avec :

- **Serveur Central** : Point d'entrée principal accessible via IP publique
- **Base de Données Unifiée** : PostgreSQL centralisée pour tous les modules
- **API REST Complète** : Interface standardisée pour tous les services
- **Interface Web Moderne** : Dashboard unifié et responsive

## 🏗️ Architecture

```
INTEGRATION-HUB/
├── 📁 server/              # Serveur FastAPI central
│   ├── main.py            # Point d'entrée principal
│   ├── config.py          # Configuration globale
│   └── middleware/        # Middleware personnalisés
├── 📁 database/           # Base de données centralisée
│   ├── models/           # Modèles SQLAlchemy
│   ├── migrations/       # Scripts de migration
│   └── schemas/          # Schémas Pydantic
├── 📁 api/               # API REST unifiée
│   ├── routes/           # Routes par module
│   ├── dependencies.py   # Dépendances FastAPI
│   └── auth.py          # Authentification JWT
├── 📁 services/          # Services métier intégrés
│   ├── face_service.py   # Intégration Track A
│   ├── mapaq_service.py  # Intégration Track B
│   └── integration_service.py # Orchestration
├── 📁 web/              # Interface web moderne
│   ├── static/          # Assets statiques
│   ├── templates/       # Templates Jinja2
│   └── components/      # Composants réutilisables
├── 📁 tests/            # Tests d'intégration
│   ├── unit/           # Tests unitaires
│   ├── integration/    # Tests d'intégration
│   └── e2e/           # Tests end-to-end
├── 📁 deploy/           # Configuration déploiement
│   ├── docker/         # Dockerfiles
│   ├── nginx/          # Configuration Nginx
│   └── scripts/        # Scripts de déploiement
└── 📁 docs/            # Documentation
    ├── api/            # Documentation API
    └── deployment/     # Guide de déploiement
```

## 🔌 API Endpoints Principaux

### Track A - FACE (Financial Analysis)
- `POST /api/v1/face/simulate` - Simulation financière
- `GET /api/v1/face/scenarios` - Gestion des scénarios
- `POST /api/v1/face/export` - Export PDF/CSV

### Track B - MAPAQ (Risk Prediction)
- `POST /api/v1/mapaq/predict` - Prédiction de risque
- `GET /api/v1/mapaq/dashboard` - Données dashboard
- `POST /api/v1/mapaq/analyze` - Analyse batch

### Track C - Integration
- `GET /api/v1/health` - Health check
- `GET /api/v1/metrics` - Métriques système
- `POST /api/v1/orchestrate` - Workflows combinés

## 🚀 Installation Rapide

### Prérequis
- Python 3.8+
- PostgreSQL 13+
- Redis (optionnel, pour cache)
- Docker & Docker Compose

### Configuration
```bash
# 1. Cloner et naviguer
cd INTEGRATION-HUB

# 2. Environnement virtuel
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Installer dépendances
pip install -r requirements.txt

# 4. Configuration environnement
cp .env.example .env
# Éditer .env avec vos paramètres

# 5. Base de données
python -m database.setup_db

# 6. Démarrer le serveur
python -m server.main
```

### Démarrage avec Docker
```bash
docker-compose up -d
```

## 🧪 Tests

```bash
# Tests unitaires
pytest tests/unit/

# Tests d'intégration
pytest tests/integration/

# Tests complets avec couverture
pytest --cov=server --cov=services tests/
```

## 📊 Monitoring

- **Health Check** : `GET /api/v1/health`
- **Métriques** : `GET /api/v1/metrics`
- **Logs** : Logs structurés avec rotation automatique
- **Prometheus** : Métriques exportées sur `/metrics`

## 🔒 Sécurité

- **Authentification JWT** : Tokens sécurisés
- **HTTPS/SSL** : Chiffrement des communications
- **CORS** : Configuration sécurisée
- **Rate Limiting** : Protection contre les abus
- **Validation** : Pydantic pour validation des données

## 🚢 Déploiement

### Production
```bash
# Avec Docker Compose
docker-compose -f docker-compose.prod.yml up -d

# Configuration Nginx
sudo cp deploy/nginx/integration-hub.conf /etc/nginx/sites-available/
sudo ln -s /etc/nginx/sites-available/integration-hub.conf /etc/nginx/sites-enabled/
sudo systemctl reload nginx
```

### Variables d'Environnement
```env
# Base de données
DATABASE_URL=postgresql://user:pass@localhost:5432/integration_hub
REDIS_URL=redis://localhost:6379

# Serveur
HOST=0.0.0.0
PORT=8000
DEBUG=false

# Sécurité
SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=30

# Intégrations
TRACK_A_PATH=../Track-A-FACE
TRACK_B_PATH=../TRACK-B-MAPAQ
TRACK_C_PATH=../Tract-C/TRACK-C-INTEG-UTILS
```

## 📚 Documentation

- [📖 Guide API](./docs/api/README.md)
- [🚀 Guide de Déploiement](./docs/deployment/README.md)
- [🔧 Configuration](./docs/configuration.md)
- [🧪 Guide de Tests](./docs/testing.md)

## 🤝 Contribution

1. Fork le projet
2. Créer une branche feature (`git checkout -b feature/amazing-feature`)
3. Commit les changements (`git commit -m 'feat: add amazing feature'`)
4. Push vers la branche (`git push origin feature/amazing-feature`)
5. Ouvrir une Pull Request

## 📝 Licence

Ce projet est sous licence MIT. Voir [LICENSE](LICENSE) pour plus de détails.

---

**Développé pour l'intégration des projets Track A, B, C - Préparation moteur financier Python**
