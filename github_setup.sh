
#!/bin/bash

# ===========================================
# File: github_setup.sh
# Purpose: Automate GitHub repositories setup
# ===========================================

# Configuration
ORG_NAME="track-c-integration"
REPOS=("spv-simulator" "mapaq-risk-model" "shared-utils")

echo "🚀 Démarrage de la configuration GitHub pour le projet Track C Integration..."

# Check if GitHub CLI is installed
if ! command -v gh &> /dev/null; then
    echo "❌ GitHub CLI (gh) n'est pas installé. Veuillez l'installer d'abord :"
    echo "   https://cli.github.com/"
    exit 1
fi

# Check if user is authenticated
if ! gh auth status &> /dev/null; then
    echo "❌ Non authentifié avec GitHub CLI. Veuillez exécuter : gh auth login"
    exit 1
fi

echo "✅ GitHub CLI est installé et authentifié"

# Function to create repository
create_repo() {
    local repo_name=$1
    echo "📦 Création du dépôt : $repo_name"
    
    # Create repository
    gh repo create "$repo_name" \
        --public \
        --description "Track C Integration - $repo_name component" \
        --add-readme \
        --gitignore "Python" \
        --license "MIT"
    
    if [ $? -eq 0 ]; then
        echo "✅ Dépôt $repo_name créé avec succès"
    else
        echo "❌ Échec de la création du dépôt $repo_name"
        return 1
    fi
    
    # Clone repository locally
    echo "📥 Clonage de $repo_name en local..."
    gh repo clone "$repo_name"
    
    # Add initial project structure
    cd "$repo_name"
    
    case $repo_name in
        "spv-simulator")
            mkdir -p src tests docs
            echo "# SPV Simulator" > README.md
            echo "Simulation des coûts pour le projet Track C" >> README.md
            ;;
        "mapaq-risk-model")
            mkdir -p src tests docs models
            echo "# MAPAQ Risk Model" > README.md
            echo "Modèle de prédiction de risque pour restaurants" >> README.md
            ;;
        "shared-utils")
            mkdir -p components styles utils tests docs
            echo "# Shared Utils" > README.md
            echo "Composants et utilitaires partagés pour Track C" >> README.md
            ;;
    esac
    
    # Initial commit
    git add .
    git commit -m "Initial project structure"
    git push origin main
    
    cd ..
    echo "✅ Configuration du dépôt $repo_name terminée"
}

# Function to setup project boards
setup_project_boards() {
    echo "📋 Configuration des tableaux de projet..."
    
    for repo in "${REPOS[@]}"; do
        echo "Création du tableau de projet pour $repo..."
        # Note: GitHub CLI project commands might need beta features
        # This is a placeholder for project board creation
        echo "  - Tableau de projet pour $repo (configuration manuelle requise)"
    done
}

# Main execution
main() {
    echo "🎯 Création des dépôts..."
    
    for repo in "${REPOS[@]}"; do
        create_repo "$repo"
        if [ $? -ne 0 ]; then
            echo "❌ Échec de la configuration pour $repo"
            exit 1
        fi
    done
    
    setup_project_boards
    
    echo ""
    echo "🎉 Configuration GitHub terminée avec succès !"
    echo "📁 Dépôts créés :"
    for repo in "${REPOS[@]}"; do
        echo "   - https://github.com/$(gh api user --jq .login)/$repo"
    done
    echo ""
    echo "📋 Prochaines étapes :"
    echo "   1. Réviser et personnaliser les paramètres des dépôts"
    echo "   2. Configurer les tableaux de projet manuellement si nécessaire"
    echo "   3. Configurer les règles de protection des branches"
    echo "   4. Ajouter des collaborateurs"
}

# Run main function
main
