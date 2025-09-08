# Guide de Contribution - Track C Integration

Bienvenue dans le projet Track C Integration ! Ce guide vous aidera à contribuer efficacement au projet.

## 🎯 Vue d'ensemble du projet

Le projet Track C Integration fournit :
- **API REST** : Endpoints pour simulation et prédiction de risques
- **Composants partagés** : Widgets UI réutilisables
- **Utilitaires** : Outils communs pour l'intégration
- **Tests d'intégration** : Validation des connexions entre composants

## 📋 Structure des dépôts

### 🔧 spv-simulator
Simulateur de coûts SPV
- `src/` : Code source principal
- `tests/` : Tests unitaires et d'intégration
- `docs/` : Documentation spécifique

### 🎲 mapaq-risk-model
Modèle de prédiction de risque MAPAQ
- `src/` : Algorithmes de prédiction
- `models/` : Modèles entraînés
- `tests/` : Validation des modèles
- `docs/` : Documentation technique

### 🛠️ shared-utils
Composants et utilitaires partagés
- `components/` : Widgets UI (dropdowns, forms, tables, charts)
- `styles/` : Feuilles de style communes
- `utils/` : Fonctions utilitaires
- `tests/` : Tests des composants

## 🚀 Configuration de l'environnement de développement

### Prérequis
- Python 3.8+
- Node.js 16+
- Git
- GitHub CLI (optionnel mais recommandé)

### Installation
```bash
# Cloner le dépôt principal
git clone https://github.com/MichaelLox/TRACK-C-INTEG-UTILS.git
cd track-c-integ-utils

# Installer les dépendances Python
pip install -r requirements.txt

# Installer les dépendances Node.js (pour les composants UI)
npm install
```

## 📝 Processus de contribution

### 1. Créer une branche
```bash
git checkout -b feature/nom-de-votre-fonctionnalite
```

### 2. Conventions de nommage des branches
- `feature/` : Nouvelles fonctionnalités
- `fix/` : Corrections de bugs
- `docs/` : Modifications de documentation
- `test/` : Ajout ou modification de tests

### 3. Conventions de commits
Utilisez le format suivant pour vos messages de commit :
```
type(scope): description

[corps optionnel]

[footer optionnel]
```

**Types de commits :**
- `feat` : Nouvelle fonctionnalité
- `fix` : Correction de bug
- `docs` : Documentation
- `style` : Formatage, point-virgules manquants, etc.
- `refactor` : Refactorisation du code
- `test` : Ajout de tests
- `chore` : Maintenance

**Exemples :**
```
feat(api): ajouter endpoint POST /simulate
fix(ui): corriger l'affichage des tableaux
docs(readme): mettre à jour les instructions d'installation
```

### 4. Standards de code

#### Python
- Suivre PEP 8
- Utiliser `black` pour le formatage
- Utiliser `flake8` pour le linting
- Documentation avec docstrings

#### JavaScript/TypeScript
- Suivre les standards ESLint
- Utiliser Prettier pour le formatage
- Documentation JSDoc

#### Tests
- Couverture minimale : 80%
- Tests unitaires pour chaque fonction
- Tests d'intégration pour les API

## 🔍 Processus de révision

### Pull Requests
1. **Titre descriptif** : Résumé clair des modifications
2. **Description détaillée** : 
   - Contexte et motivation
   - Type de changement
   - Tests effectués
   - Captures d'écran (si UI)

3. **Template de PR** :
```markdown
## Type de changement
- [ ] Bug fix
- [ ] Nouvelle fonctionnalité
- [ ] Breaking change
- [ ] Documentation

## Description
Décrivez vos modifications...

## Tests
- [ ] Tests unitaires ajoutés/mis à jour
- [ ] Tests d'intégration passent
- [ ] Tests manuels effectués

## Checklist
- [ ] Code suit les standards du projet
- [ ] Auto-révision effectuée
- [ ] Documentation mise à jour
- [ ] Pas de conflits de merge
```

### Critères d'acceptation
- ✅ Tous les tests passent
- ✅ Code review approuvé par au moins 1 développeur
- ✅ Documentation mise à jour
- ✅ Pas de régression de performance
- ✅ Standards de code respectés

## 🧪 Tests

### Exécuter les tests
```bash
# Tests Python
pytest tests/

# Tests JavaScript
npm test

# Tests d'intégration
pytest tests/integration/

# Couverture de code
pytest --cov=src tests/
```

### Écrire des tests
- **Tests unitaires** : Tester chaque fonction isolément
- **Tests d'intégration** : Tester les interactions entre composants
- **Tests E2E** : Tester les scénarios utilisateur complets

## 📊 Reporting de bugs

### Template d'issue
```markdown
**Description du bug**
Description claire et concise du problème.

**Étapes pour reproduire**
1. Aller à '...'
2. Cliquer sur '....'
3. Faire défiler jusqu'à '....'
4. Voir l'erreur

**Comportement attendu**
Description de ce qui devrait se passer.

**Captures d'écran**
Si applicable, ajoutez des captures d'écran.

**Environnement:**
 - OS: [e.g. Windows 10]
 - Navigateur [e.g. Chrome, Safari]
 - Version [e.g. 22]

**Contexte additionnel**
Ajoutez tout autre contexte sur le problème ici.
```

## 🚀 Déploiement

### Environnements
- **Development** : Branche `develop`
- **Staging** : Branche `staging`
- **Production** : Branche `main`

### Pipeline CI/CD
1. Tests automatiques sur chaque PR
2. Déploiement automatique en staging
3. Déploiement manuel en production après validation

## 📞 Support et communication

### Canaux de communication
- **Issues GitHub** : Bugs et demandes de fonctionnalités
- **Discussions GitHub** : Questions générales
- **Wiki** : Documentation technique détaillée

### Contacts
- **Lead Developer** : [?]
- **DevOps** : [?]
- **Product Owner** : [?]

## 📚 Ressources utiles

### Documentation
- [API Documentation](./api/README.md)
- [Component Library](./shared/components/README.md)
- [Deployment Guide](./deploy/README.md)

### Outils recommandés
- **IDE** : VSCode avec extensions Python et JavaScript
- **Git GUI** : GitKraken, SourceTree
- **API Testing** : Postman, Insomnia
- **Database** : DBeaver pour visualisation

---

## 🎉 Merci pour votre contribution !

Votre participation fait la différence. N'hésitez pas à poser des questions ou à suggérer des améliorations à ce guide.

**Happy coding! 🚀**
