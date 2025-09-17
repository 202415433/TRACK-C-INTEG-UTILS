"""
Script de démarrage pour le serveur Track-C Integration
"""

import sys
import os
import uvicorn
from pathlib import Path

# Ajouter le répertoire racine au path
root_dir = Path(__file__).parent
sys.path.insert(0, str(root_dir))

# Configuration du serveur
if __name__ == "__main__":
    print("🚀 Démarrage du serveur Track-C Integration...")
    print(f"📁 Répertoire de travail: {root_dir}")
    
    try:
        # Importer et démarrer le serveur
        from api.web_server import app
        
        print("✅ Application chargée avec succès")
        print("🌐 Serveur disponible sur:")
        print("   - Dashboard principal: http://127.0.0.1:8000/dashboard")
        print("   - Dashboard avancé: http://127.0.0.1:8000/advanced-dashboard")
        print("   - Dashboard performance: http://127.0.0.1:8000/performance-dashboard")
        print("   - Simulation SPV: http://127.0.0.1:8000/simulate")
        print("   - Prédiction MAPAQ: http://127.0.0.1:8000/predict")
        print("   - API Documentation: http://127.0.0.1:8000/api/docs")
        print("\n🔧 Fonctionnalités disponibles:")
        print("   - Simulation de projets SPV")
        print("   - Prédiction d'incidents MAPAQ")
        print("   - Analytics avancés avec graphiques")
        print("   - Rapports automatisés (CSV, JSON, Excel, PDF)")
        print("   - Cache et optimisation des performances")
        print("   - Tests de charge et monitoring")
        
        uvicorn.run(
            app,
            host="127.0.0.1",
            port=8000,
            reload=False,
            log_level="info"
        )
        
    except ImportError as e:
        print(f"❌ Erreur d'importation: {e}")
        print("💡 Vérifiez que toutes les dépendances sont installées:")
        print("   pip install fastapi uvicorn pydantic")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Erreur lors du démarrage: {e}")
        sys.exit(1)
