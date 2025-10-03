#!/usr/bin/env python3
"""
Script de démarrage pour INTEGRATION-HUB
Lance le serveur principal avec la configuration optimale
"""

import uvicorn
import sys
from pathlib import Path

def start_server():
    """Démarre le serveur INTEGRATION-HUB"""
    print("🚀 Démarrage du serveur INTEGRATION-HUB...")
    print("=" * 50)
    print("📍 URLs disponibles:")
    print("   • Dashboard Unifié: http://localhost:8000/dashboard/unified")
    print("   • Track A - FACE:   http://localhost:8000/")
    print("   • Track B - MAPAQ:  http://localhost:8000/mapaq")
    print("   • Documentation:    http://localhost:8000/docs")
    print("   • Health Check:     http://localhost:8000/health")
    print("=" * 50)
    
    try:
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            reload_dirs=[str(Path.cwd())],
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n🛑 Serveur arrêté par l'utilisateur")
    except Exception as e:
        print(f"❌ Erreur lors du démarrage: {e}")
        sys.exit(1)

if __name__ == "__main__":
    start_server()
