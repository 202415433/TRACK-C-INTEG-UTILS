"""
Test de la navigation entre les différentes pages
Vérification que tous les liens de navigation fonctionnent
"""

import asyncio
import aiohttp
import webbrowser
import time

async def test_navigation():
    """Test complet de la navigation"""
    
    print("🧭 Test de la navigation INTEGRATION-HUB")
    print("=" * 50)
    
    base_url = "http://localhost:8000"
    
    async with aiohttp.ClientSession() as session:
        
        # Test 1: Page d'accueil (Track A - FACE)
        print("1️⃣ Test page d'accueil (Track A - FACE)...")
        try:
            async with session.get(f"{base_url}/") as response:
                if response.status == 200:
                    content = await response.text()
                    if "Track A - FACE" in content and "INTEGRATION-HUB" in content:
                        print("   ✅ Page d'accueil OK - Interface FACE chargée")
                        
                        # Vérifier la présence de la navigation
                        if "Track B - MAPAQ" in content and "Documentation" in content:
                            print("   ✅ Navigation présente dans l'interface")
                        else:
                            print("   ⚠️  Navigation manquante ou incomplète")
                    else:
                        print("   ⚠️  Contenu inattendu sur la page d'accueil")
                else:
                    print(f"   ❌ Page d'accueil échouée: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur page d'accueil: {e}")
        
        # Test 2: Track A - FACE (alias)
        print("\n2️⃣ Test Track A - FACE (route /face)...")
        try:
            async with session.get(f"{base_url}/face") as response:
                if response.status == 200:
                    print("   ✅ Route /face accessible")
                else:
                    print(f"   ❌ Route /face échouée: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur route /face: {e}")
        
        # Test 3: Track B - MAPAQ Simple
        print("\n3️⃣ Test Track B - MAPAQ Simple...")
        try:
            async with session.get(f"{base_url}/mapaq/simple") as response:
                if response.status == 200:
                    content = await response.text()
                    if "MAPAQ Dashboard" in content:
                        print("   ✅ Dashboard MAPAQ Simple accessible")
                    else:
                        print("   ⚠️  Contenu MAPAQ inattendu")
                else:
                    print(f"   ❌ Dashboard MAPAQ Simple échoué: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur MAPAQ Simple: {e}")
        
        # Test 4: Track B - MAPAQ (redirection)
        print("\n4️⃣ Test Track B - MAPAQ (redirection)...")
        try:
            async with session.get(f"{base_url}/mapaq") as response:
                if response.status == 200:
                    content = await response.text()
                    if "Redirection" in content or "MAPAQ Dashboard" in content:
                        print("   ✅ Route /mapaq accessible (redirection)")
                    else:
                        print("   ⚠️  Contenu redirection inattendu")
                else:
                    print(f"   ❌ Route /mapaq échouée: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur route /mapaq: {e}")
        
        # Test 5: Documentation API
        print("\n5️⃣ Test Documentation API...")
        try:
            async with session.get(f"{base_url}/docs") as response:
                if response.status == 200:
                    content = await response.text()
                    if "swagger" in content.lower() or "openapi" in content.lower() or "api" in content.lower():
                        print("   ✅ Documentation API accessible")
                    else:
                        print("   ⚠️  Documentation API format inattendu")
                else:
                    print(f"   ❌ Documentation API échouée: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur documentation: {e}")
        
        # Test 6: Health check
        print("\n6️⃣ Test Health check...")
        try:
            async with session.get(f"{base_url}/health") as response:
                if response.status == 200:
                    data = await response.json()
                    if data.get('status') == 'healthy':
                        print("   ✅ Health check OK - Système opérationnel")
                        
                        # Afficher les tracks disponibles
                        tracks = data.get('tracks', {})
                        if tracks:
                            print(f"      Tracks disponibles: {', '.join(tracks.keys())}")
                    else:
                        print("   ⚠️  Health check: statut inattendu")
                else:
                    print(f"   ❌ Health check échoué: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur health check: {e}")
        
        # Test 7: Endpoints API principaux
        print("\n7️⃣ Test endpoints API principaux...")
        
        # Test FACE API
        try:
            async with session.get(f"{base_url}/api/v1/face/health") as response:
                if response.status == 200:
                    print("   ✅ API FACE accessible")
                else:
                    print(f"   ❌ API FACE: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur API FACE: {e}")
        
        # Test MAPAQ API
        try:
            async with session.get(f"{base_url}/api/v1/mapaq/health") as response:
                if response.status == 200:
                    print("   ✅ API MAPAQ accessible")
                else:
                    print(f"   ❌ API MAPAQ: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur API MAPAQ: {e}")
    
    print("\n" + "=" * 50)
    print("🎯 Tests de navigation terminés !")
    print("\n📋 Résumé des URLs testées :")
    print(f"   🏠 Accueil (FACE): {base_url}/")
    print(f"   💰 Track A - FACE: {base_url}/face")
    print(f"   🗺️  Track B - MAPAQ: {base_url}/mapaq/simple")
    print(f"   🔄 Redirection MAPAQ: {base_url}/mapaq")
    print(f"   📖 Documentation: {base_url}/docs")
    print(f"   ❤️  Health check: {base_url}/health")
    
    print("\n💡 La navigation devrait maintenant être disponible dans l'interface FACE !")
    print("   Rafraîchissez la page pour voir la barre de navigation.")

if __name__ == "__main__":
    asyncio.run(test_navigation())
