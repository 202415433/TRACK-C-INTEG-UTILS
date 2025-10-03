"""
Script de test pour le dashboard MAPAQ
"""

import asyncio
import aiohttp
import webbrowser
import time

async def test_dashboard():
    """Test du dashboard MAPAQ"""
    
    print("🎨 Test du Dashboard MAPAQ")
    print("=" * 50)
    
    # Attendre que le serveur démarre
    print("⏳ Attente du démarrage du serveur...")
    await asyncio.sleep(3)
    
    base_url = "http://localhost:8000"
    
    async with aiohttp.ClientSession() as session:
        try:
            # Test de la page d'accueil
            print("🏠 Test de la page d'accueil...")
            async with session.get(base_url) as response:
                if response.status == 200:
                    print("  ✅ Page d'accueil accessible")
                else:
                    print(f"  ❌ Erreur page d'accueil: {response.status}")
            
            # Test du dashboard MAPAQ
            print("🗺️  Test du dashboard MAPAQ...")
            async with session.get(f"{base_url}/mapaq") as response:
                if response.status == 200:
                    print("  ✅ Dashboard MAPAQ accessible")
                    content = await response.text()
                    if "MAPAQ Dashboard" in content:
                        print("  ✅ Contenu dashboard correct")
                    else:
                        print("  ⚠️  Dashboard en mode fallback")
                else:
                    print(f"  ❌ Erreur dashboard MAPAQ: {response.status}")
            
            # Test des endpoints API
            print("🔧 Test des endpoints API...")
            
            # Health check
            async with session.get(f"{base_url}/health") as response:
                if response.status == 200:
                    print("  ✅ Health check OK")
                else:
                    print(f"  ❌ Health check échoué: {response.status}")
            
            # MAPAQ health
            async with session.get(f"{base_url}/api/v1/mapaq/health") as response:
                if response.status in [200, 401]:  # 401 = pas d'auth, mais endpoint existe
                    print("  ✅ Endpoint MAPAQ health accessible")
                else:
                    print(f"  ❌ Endpoint MAPAQ health: {response.status}")
            
            print("\n🚀 Tests terminés!")
            print(f"📱 Dashboard disponible sur: {base_url}/mapaq")
            
            # Ouvrir le navigateur
            try:
                print("🌐 Ouverture du navigateur...")
                webbrowser.open(f"{base_url}/mapaq")
            except:
                print("⚠️  Impossible d'ouvrir le navigateur automatiquement")
            
        except Exception as e:
            print(f"❌ Erreur lors des tests: {e}")

if __name__ == "__main__":
    asyncio.run(test_dashboard())
