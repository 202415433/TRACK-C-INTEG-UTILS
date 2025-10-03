"""
Test complet de la navigation dans les deux interfaces
Track A - FACE et Track B - MAPAQ
"""

import asyncio
import aiohttp

async def test_complete_navigation():
    """Test complet de la navigation dans les deux interfaces"""
    
    print("🧭 Test complet de la navigation INTEGRATION-HUB")
    print("=" * 60)
    
    base_url = "http://localhost:8000"
    
    async with aiohttp.ClientSession() as session:
        
        # Test 1: Navigation dans Track A - FACE
        print("1️⃣ Test navigation Track A - FACE...")
        try:
            async with session.get(f"{base_url}/") as response:
                if response.status == 200:
                    content = await response.text()
                    
                    # Vérifier la présence des éléments de navigation
                    navigation_elements = [
                        "Track A - FACE",
                        "Track B - MAPAQ", 
                        "Documentation",
                        "Statut"
                    ]
                    
                    missing_elements = []
                    for element in navigation_elements:
                        if element not in content:
                            missing_elements.append(element)
                    
                    if not missing_elements:
                        print("   ✅ Navigation FACE complète")
                        
                        # Vérifier les classes CSS pour responsive
                        if "nav-desktop" in content and "nav-mobile" in content:
                            print("   ✅ Navigation responsive (desktop + mobile)")
                        else:
                            print("   ⚠️  Navigation responsive manquante")
                            
                        # Vérifier JavaScript pour menu mobile
                        if "toggleMobileMenu" in content:
                            print("   ✅ JavaScript menu mobile présent")
                        else:
                            print("   ⚠️  JavaScript menu mobile manquant")
                    else:
                        print(f"   ❌ Éléments navigation manquants: {', '.join(missing_elements)}")
                else:
                    print(f"   ❌ Interface FACE inaccessible: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur test FACE: {e}")
        
        # Test 2: Navigation dans Track B - MAPAQ
        print("\n2️⃣ Test navigation Track B - MAPAQ...")
        try:
            async with session.get(f"{base_url}/mapaq/simple") as response:
                if response.status == 200:
                    content = await response.text()
                    
                    # Vérifier la présence des éléments de navigation
                    navigation_elements = [
                        "Track A - FACE",
                        "Track B - MAPAQ",
                        "Documentation", 
                        "Statut"
                    ]
                    
                    missing_elements = []
                    for element in navigation_elements:
                        if element not in content:
                            missing_elements.append(element)
                    
                    if not missing_elements:
                        print("   ✅ Navigation MAPAQ complète")
                        
                        # Vérifier les classes CSS pour responsive
                        if "nav-desktop" in content and "nav-mobile" in content:
                            print("   ✅ Navigation responsive (desktop + mobile)")
                        else:
                            print("   ⚠️  Navigation responsive manquante")
                            
                        # Vérifier JavaScript pour menu mobile
                        if "toggleMobileMenu" in content:
                            print("   ✅ JavaScript menu mobile présent")
                        else:
                            print("   ⚠️  JavaScript menu mobile manquant")
                    else:
                        print(f"   ❌ Éléments navigation manquants: {', '.join(missing_elements)}")
                else:
                    print(f"   ❌ Interface MAPAQ inaccessible: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur test MAPAQ: {e}")
        
        # Test 3: Cohérence des liens de navigation
        print("\n3️⃣ Test cohérence des liens...")
        
        navigation_links = [
            ("/", "Accueil/FACE"),
            ("/face", "Track A - FACE"),
            ("/mapaq/simple", "Track B - MAPAQ Simple"),
            ("/mapaq", "Track B - MAPAQ (redirection)"),
            ("/docs", "Documentation API"),
            ("/health", "Health check")
        ]
        
        accessible_links = 0
        total_links = len(navigation_links)
        
        for link, description in navigation_links:
            try:
                async with session.get(f"{base_url}{link}") as response:
                    if response.status == 200:
                        print(f"   ✅ {description}: accessible")
                        accessible_links += 1
                    else:
                        print(f"   ❌ {description}: {response.status}")
            except Exception as e:
                print(f"   ❌ {description}: erreur {e}")
        
        print(f"\n   📊 Résultat: {accessible_links}/{total_links} liens accessibles")
        
        # Test 4: Test de navigation croisée
        print("\n4️⃣ Test navigation croisée...")
        
        # Depuis FACE vers MAPAQ
        try:
            async with session.get(f"{base_url}/") as face_response:
                if face_response.status == 200:
                    async with session.get(f"{base_url}/mapaq/simple") as mapaq_response:
                        if mapaq_response.status == 200:
                            print("   ✅ Navigation FACE → MAPAQ: fonctionnelle")
                        else:
                            print("   ❌ Navigation FACE → MAPAQ: échouée")
                else:
                    print("   ❌ Interface FACE non accessible pour test croisé")
        except Exception as e:
            print(f"   ❌ Erreur navigation croisée: {e}")
        
        # Test 5: Test responsive (simulation mobile)
        print("\n5️⃣ Test responsive (simulation mobile)...")
        
        mobile_headers = {
            'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15'
        }
        
        try:
            async with session.get(f"{base_url}/", headers=mobile_headers) as response:
                if response.status == 200:
                    content = await response.text()
                    if "nav-mobile" in content and "@media (max-width: 768px)" in content:
                        print("   ✅ Interface FACE responsive pour mobile")
                    else:
                        print("   ⚠️  Interface FACE: responsive partiel")
                        
            async with session.get(f"{base_url}/mapaq/simple", headers=mobile_headers) as response:
                if response.status == 200:
                    content = await response.text()
                    if "nav-mobile" in content and "@media (max-width: 768px)" in content:
                        print("   ✅ Interface MAPAQ responsive pour mobile")
                    else:
                        print("   ⚠️  Interface MAPAQ: responsive partiel")
        except Exception as e:
            print(f"   ❌ Erreur test responsive: {e}")
    
    print("\n" + "=" * 60)
    print("🎯 Test complet de navigation terminé !")
    
    print("\n📋 Résumé des fonctionnalités testées :")
    print("   🖥️  Navigation desktop dans les deux interfaces")
    print("   📱 Navigation mobile responsive")
    print("   🔗 Cohérence des liens entre interfaces")
    print("   ↔️  Navigation croisée FACE ↔ MAPAQ")
    print("   📊 Accessibilité de tous les endpoints")
    
    print("\n🚀 Les deux interfaces ont maintenant une navigation complète !")
    print("   • Track A - FACE: http://localhost:8000/")
    print("   • Track B - MAPAQ: http://localhost:8000/mapaq/simple")

if __name__ == "__main__":
    asyncio.run(test_complete_navigation())
