# 🚀 Track C – Integration & Utilities

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Node.js 16+](https://img.shields.io/badge/node.js-16+-green.svg)](https://nodejs.org/)

## 🎯 Objectif

Fournir le code source, les API, l'organisation GitHub et les composants d'interface utilisateur partagés pour le projet Track C Integration.

## 📋 Architecture du projet

```
Track C Integration
├── 🔧 spv-simulator          # Simulateur de coûts SPV
├── 🎲 mapaq-risk-model       # Modèle de prédiction de risque MAPAQ
├── 🛠️ shared-utils           # Composants et utilitaires partagés
└── 🔗 track-c-integ-utils    # Hub d'intégration (ce dépôt)
```

## 🏗️ Structure du projet

```
TRACK-C-INTEG-UTILS/
├── 📁 api/                   # Couche API REST
│   └── server.py            # Serveur FastAPI/Flask
├── 📁 shared/               # Composants partagés
│   ├── components/          # Widgets UI réutilisables
│   └── styles/             # Feuilles de style communes
├── 📁 tests/               # Tests d'intégration
│   ├── test_spv_integration.py
│   └── test_mapaq_integration.py
├── 📁 docs/                # Documentation
│   ├── CONTRIBUTING.md     # Guide de contribution
│   └── SETUP.md           # Instructions de configuration
├── 📁 deploy/              # Configuration de déploiement
│   ├── Dockerfile         # Configuration Docker
│   └── heroku.yml         # Configuration Heroku
└── github_setup.sh        # Script de configuration GitHub
```

## 🔌 API Endpoints

### POST /simulate
Exécute une simulation des coûts SPV
```json
{
  "parameters": {
    "duration": 12,
    "budget": 50000,
    "risk_level": "medium"
  }
}
```

### POST /predict
Retourne la probabilité de risque pour un restaurant
```json
{
  "restaurant_data": {
    "location": "Montreal",
    "type": "fast_food",
    "inspection_history": []
  }
}
```

## 🧩 Composants partagés

- **Dropdowns** : Menus déroulants configurables
- **Forms** : Formulaires de saisie validés
- **Tables** : Tableaux de données interactifs
- **Charts** : Graphiques et visualisations

## 🚀 Installation rapide

### Prérequis
- Python 3.8+
- Node.js 16+
- Git
- GitHub CLI (recommandé)

### Configuration
```bash
# 1. Cloner le dépôt
git clone https://github.com/MichaelLox/TRACK-C-INTEG-UTILS.git
cd track-c-integ-utils

# 2. Installer les dépendances Python
pip install -r requirements.txt

# 3. Installer les dépendances Node.js
npm install

# 4. Configurer les dépôts GitHub (optionnel)
chmod +x github_setup.sh
./github_setup.sh
```

### Démarrage rapide
```bash
# Démarrer le serveur API
cd api
python server.py

# Démarrer les composants UI (dans un autre terminal)
cd shared
npm start
```

## 🧪 Tests

```bash
# Tests unitaires
pytest tests/

# Tests d'intégration
pytest tests/integration/

# Couverture de code
pytest --cov=src tests/
```

## 📚 Documentation

- [📖 Guide de contribution](./docs/CONTRIBUTING.md)
- [⚙️ Instructions de configuration](./docs/SETUP.md)
- [🔌 Documentation API](./api/README.md)
- [🎨 Bibliothèque de composants](./shared/components/README.md)

## 🚢 Déploiement

### Docker
```bash
docker build -t track-c-integration .
docker run -p 8000:8000 track-c-integration
```

### Heroku
```bash
git push heroku main
```

## 🤝 Contribution

Nous accueillons les contributions ! Consultez notre [guide de contribution](./docs/CONTRIBUTING.md) pour commencer.

1. Fork le projet
2. Créez votre branche (`git checkout -b feature/AmazingFeature`)
3. Committez vos changements (`git commit -m 'feat: add AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrez une Pull Request

## 📊 Roadmap

- [x] Configuration GitHub et documentation
- [x] Structure de base du projet
- [ ] API REST endpoints
- [ ] Composants UI partagés
- [ ] Tests d'intégration
- [ ] Déploiement automatisé

## 📝 Licence

Ce projet est sous licence MIT. Voir le fichier [LICENSE](LICENSE) pour plus de détails.

## 👥 Équipe

- **Lead Developer** : [Nom] - [email@domain.com]
- **DevOps** : [Nom] - [email@domain.com]
- **Product Owner** : [Nom] - [email@domain.com]

## 🔗 Liens utiles

- [Dépôt SPV Simulator](https://github.com/MichaelLox/spv-simulator)
- [Dépôt MAPAQ Risk Model](https://github.com/MichaelLox/mapaq-risk-model)
- [Dépôt Shared Utils](https://github.com/MichaelLox/shared-utils)

---

**Fait avec ❤️ pour le projet Track C Integration**
