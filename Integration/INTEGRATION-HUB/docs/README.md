# 🚀 INTEGRATION-HUB

**Serveur Central d'Intégration - Track A (FACE), Track B (MAPAQ), Track C (INTEG-UTILS)**

Version 1.0.0 | Développé selon les directives CFO

---

## 📋 **Vue d'ensemble**

INTEGRATION-HUB est le serveur central qui unifie les trois projets existants :
- **Track A - FACE** : Moteur de calcul financier pour l'analyse des coûts SPV
- **Track B - MAPAQ** : Modèle prédictif de risque pour restaurants
- **Track C - INTEG-UTILS** : Services d'intégration et composants partagés

### 🎯 **Objectifs**
- Point d'entrée principal pour superviser/modifier données et moteur de calcul
- Base de données centralisée pour solution pérenne grands volumes
- API unifiée pour tous les scripts développés
- Configuration réseau 0.0.0.0 pour accessibilité IP publique
- Infrastructure prête pour moteur financier Python

---

## 🏗️ **Architecture**

```
┌─────────────────────────────────────────────────────────────┐
│                    INTEGRATION-HUB                         │
│                   (FastAPI Server)                         │
│                     0.0.0.0:8000                          │
└─────────────────────┬───────────────────────────────────────┘
                      │
        ┌─────────────┼─────────────┐
        │             │             │
        ▼             ▼             ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│   Track A   │ │   Track B   │ │   Track C   │
│    FACE     │ │   MAPAQ     │ │ INTEG-UTILS │
│  Financial  │ │ Predictive  │ │Integration  │
│  Analysis   │ │   Health    │ │ & Utilities │
└─────────────┘ └─────────────┘ └─────────────┘
        │             │             │
        └─────────────┼─────────────┘
                      ▼
        ┌─────────────────────────────┐
        │     PostgreSQL Database     │
        │      (Centralisée)          │
        └─────────────────────────────┘
                      │
                      ▼
        ┌─────────────────────────────┐
        │       Redis Cache           │
        │    (Rate Limiting)          │
        └─────────────────────────────┘
```

### 🔧 **Composants Principaux**

1. **Serveur FastAPI** : Point d'entrée central avec configuration 0.0.0.0
2. **API Gateway** : Routage intelligent vers les différents tracks
3. **Authentification JWT** : Sécurité avec tokens d'accès et refresh
4. **Rate Limiting** : Protection contre les abus avec Redis
5. **Logging Centralisé** : Logs structurés avec rotation
6. **Base de Données PostgreSQL** : Stockage unifié des données
7. **Monitoring** : Métriques système et applicatives

---

## 🚀 **Démarrage Rapide**

### **Prérequis**
- Python 3.11+
- PostgreSQL 15+ (optionnel pour développement)
- Redis 7+ (optionnel, fallback mémoire locale)

### **Installation**

```bash
# Cloner le projet
cd INTEGRATION-HUB

# Installer les dépendances
pip install -r requirements.txt

# Configuration (optionnel)
cp .env.example .env
# Éditer .env selon vos besoins

# Démarrer le serveur
python main.py
```

### **Accès**
- **Interface Web** : http://localhost:8000
- **Documentation API** : http://localhost:8000/docs
- **Health Check** : http://localhost:8000/health

---

## 🔐 **Authentification**

### **Utilisateurs par défaut**
```json
{
  "admin": {
    "username": "admin",
    "password": "admin123",
    "role": "admin"
  },
  "user": {
    "username": "user", 
    "password": "user123",
    "role": "user"
  }
}
```

### **Obtenir un token**
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

### **Utiliser le token**
```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  "http://localhost:8000/auth/me"
```

---

## 📡 **API Endpoints**

### **Authentification**
- `POST /auth/login` - Connexion utilisateur
- `POST /auth/refresh` - Rafraîchir le token
- `GET /auth/me` - Informations utilisateur actuel
- `GET /auth/test-tokens` - Tokens de test (debug uniquement)

### **Track A - FACE (Financial Analysis)**
- `GET /api/v1/face/health` - Health check Track A
- `GET /api/v1/face/simulate` - Simulation financière (auth requise)

### **Track B - MAPAQ (Predictive Health)**
- `GET /api/v1/mapaq/health` - Health check Track B  
- `GET /api/v1/mapaq/predict` - Prédiction de risque (auth requise)

### **Track C - Integration**
- `GET /api/v1/integration/health` - Health check Track C
- `POST /api/v1/integration/workflow` - Workflow d'intégration (auth requise)

### **Administration (Admin uniquement)**
- `GET /admin/stats` - Statistiques serveur
- `GET /admin/infrastructure-tests` - Tests d'infrastructure
- `GET /admin/rate-limit/{ip}` - Stats rate limiting

### **Système**
- `GET /` - Interface web principale
- `GET /health` - Health check global
- `GET /tracks/status` - Statut des tracks
- `GET /docs` - Documentation Swagger
- `GET /redoc` - Documentation ReDoc

---

## ⚙️ **Configuration**

### **Variables d'environnement**

```bash
# Serveur
HOST=0.0.0.0
PORT=8000
DEBUG=true
WORKERS=1

# Base de données
DATABASE_URL=postgresql://user:pass@localhost:5432/integration_hub
DB_POOL_SIZE=20

# Redis
REDIS_URL=redis://localhost:6379/0

# Sécurité
SECRET_KEY=your-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# SSL (Production)
SSL_ENABLED=false
SSL_CERT_PATH=/path/to/cert.pem
SSL_KEY_PATH=/path/to/key.pem

# Rate Limiting
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW=60
RATE_LIMIT_BURST=20

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/integration-hub.log
```

### **Environnements**

```bash
# Développement
ENVIRONMENT=development

# Production
ENVIRONMENT=production

# Tests
ENVIRONMENT=testing
```

---

## 🐳 **Déploiement Docker**

### **Docker Compose (Recommandé)**
```bash
# Démarrer tous les services
docker-compose up -d

# Vérifier les logs
docker-compose logs -f app

# Arrêter les services
docker-compose down
```

### **Docker manuel**
```bash
# Build de l'image
docker build -t integration-hub .

# Démarrer le conteneur
docker run -p 8000:8000 \
  -e DATABASE_URL=postgresql://... \
  -e REDIS_URL=redis://... \
  integration-hub
```

---

## 📊 **Monitoring et Logs**

### **Logs**
- **Fichier principal** : `logs/integration-hub.log`
- **Erreurs** : `logs/errors.log`
- **Accès** : `logs/access.log`
- **Sécurité** : `logs/security.log`

### **Métriques**
- **Endpoint** : `/admin/stats` (admin requis)
- **Format** : JSON avec métriques système et applicatives
- **Tests infra** : `/admin/infrastructure-tests`

### **Health Checks**
- **Global** : `/health`
- **Par track** : `/api/v1/{track}/health`
- **Détaillé** : `/tracks/status`

---

## 🧪 **Tests**

### **Tests d'infrastructure**
```bash
# Exécuter les tests
python tests/test_infrastructure.py

# Via API (admin requis)
curl -H "Authorization: Bearer ADMIN_TOKEN" \
  "http://localhost:8000/admin/infrastructure-tests"
```

### **Tests couverts**
- ✅ Connectivité réseau et interfaces
- ✅ Performance et temps de réponse
- ✅ Authentification et sécurité
- ✅ Rate limiting
- ✅ Accessibilité des endpoints
- ✅ Ressources système

---

## 🔧 **Développement**

### **Structure du projet**
```
INTEGRATION-HUB/
├── main.py                 # Serveur principal
├── config.py              # Configuration centralisée
├── logging_config.py      # Configuration logging
├── requirements.txt       # Dépendances Python
├── Dockerfile            # Configuration Docker
├── docker-compose.yml    # Stack complète
├── .env.example         # Variables d'environnement
├── middleware/          # Middleware personnalisés
│   ├── authentication.py
│   └── rate_limiting.py
├── tests/              # Tests d'infrastructure
│   └── test_infrastructure.py
├── docs/              # Documentation
│   └── README.md
├── logs/             # Fichiers de logs
├── exports/          # Exports générés
├── cache/           # Cache temporaire
└── temp/           # Fichiers temporaires
```

### **Ajout d'un nouveau track**
1. Créer les endpoints dans `main.py`
2. Ajouter la configuration dans `config.py`
3. Mettre à jour `TRACK_PATHS`
4. Ajouter les tests dans `test_infrastructure.py`
5. Documenter dans ce README

---

## 🚨 **Sécurité**

### **Mesures implémentées**
- ✅ Authentification JWT avec expiration
- ✅ Rate limiting par IP
- ✅ Validation des hosts autorisés
- ✅ Logs de sécurité détaillés
- ✅ CORS configurables
- ✅ Support SSL/TLS

### **Recommandations production**
- Changer les mots de passe par défaut
- Configurer SSL/TLS
- Restreindre les origines CORS
- Utiliser des secrets forts
- Monitorer les logs de sécurité
- Configurer un reverse proxy (nginx)

---

## 📈 **Performance**

### **Optimisations**
- ✅ Connexions de base de données poolées
- ✅ Cache Redis pour rate limiting
- ✅ Logging asynchrone
- ✅ Middleware optimisés
- ✅ Configuration multi-workers

### **Métriques typiques**
- **Temps de réponse** : < 100ms pour endpoints simples
- **Requêtes/seconde** : 100+ selon configuration
- **Mémoire** : ~60MB pour processus principal
- **CPU** : < 5% en utilisation normale

---

## 🤝 **Support**

### **Logs de débogage**
```bash
# Activer le mode debug
export DEBUG=true
export LOG_LEVEL=DEBUG

# Redémarrer le serveur
python main.py
```

### **Problèmes courants**
1. **Port 8000 occupé** : Changer `PORT` dans `.env`
2. **Erreur PostgreSQL** : Vérifier `DATABASE_URL`
3. **Redis indisponible** : Le système utilise la mémoire locale
4. **Erreur d'authentification** : Vérifier `SECRET_KEY`

### **Contact**
- **Équipe** : Integration Team
- **Documentation** : `/docs` et `/redoc`
- **Logs** : Répertoire `logs/`

---

## 📝 **Changelog**

### **v1.0.0** - 2025-09-25
- ✅ Serveur central FastAPI opérationnel
- ✅ Configuration 0.0.0.0 pour IP publique
- ✅ Authentification JWT complète
- ✅ Rate limiting avec Redis
- ✅ Logging centralisé structuré
- ✅ Tests d'infrastructure automatisés
- ✅ Documentation API complète
- ✅ Support Docker et Docker Compose
- ✅ Interface web moderne
- ✅ Endpoints pour les 3 tracks
- ✅ Monitoring et métriques

---

*Développé selon le Plan d'Intégration 2 Semaines (80h) - Directives CFO*
