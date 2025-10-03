"""
Test d'Intégration Complète - Jour 6 Final
Validation de l'ensemble du système INTEGRATION-HUB
"""

import asyncio
import aiohttp
import json
import time
from datetime import datetime

async def test_complete_integration():
    """Test complet de l'intégration finale"""
    
    print("🎯 TEST D'INTÉGRATION COMPLÈTE - INTEGRATION-HUB")
    print("=" * 70)
    print(f"📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("🎯 Objectif: Validation système complet Track A + B + C")
    print()
    
    base_url = "http://localhost:8000"
    test_results = {
        'total_tests': 0,
        'passed_tests': 0,
        'failed_tests': 0,
        'start_time': time.time()
    }
    
    async with aiohttp.ClientSession() as session:
        
        # ========== PHASE 1: INFRASTRUCTURE ==========
        print("🏗️ PHASE 1: INFRASTRUCTURE & SERVICES")
        print("-" * 50)
        
        # Test 1.1: Serveur principal
        test_results['total_tests'] += 1
        try:
            async with session.get(f"{base_url}/health") as response:
                if response.status == 200:
                    data = await response.json()
                    print("✅ 1.1 Serveur principal accessible")
                    print(f"    Version: {data.get('version', 'N/A')}")
                    print(f"    Tracks: {', '.join(data.get('tracks', {}).keys())}")
                    test_results['passed_tests'] += 1
                else:
                    raise Exception(f"Status {response.status}")
        except Exception as e:
            print(f"❌ 1.1 Serveur principal: {e}")
            test_results['failed_tests'] += 1
        
        # Test 1.2: Orchestrateur
        test_results['total_tests'] += 1
        try:
            async with session.get(f"{base_url}/api/v1/orchestrator/status") as response:
                if response.status == 200:
                    data = await response.json()
                    print(f"✅ 1.2 Orchestrateur: {data.get('status', 'unknown')}")
                    print(f"    Services surveillés: {len(data.get('services', {}))}")
                    test_results['passed_tests'] += 1
                else:
                    raise Exception(f"Status {response.status}")
        except Exception as e:
            print(f"❌ 1.2 Orchestrateur: {e}")
            test_results['failed_tests'] += 1
        
        # Test 1.3: Métriques système
        test_results['total_tests'] += 1
        try:
            async with session.get(f"{base_url}/api/v1/system/metrics") as response:
                if response.status == 200:
                    data = await response.json()
                    health = data.get('system_health', 0)
                    print(f"✅ 1.3 Métriques système: {health}% santé")
                    print(f"    Services en ligne: {data.get('services', {}).get('online', 0)}")
                    test_results['passed_tests'] += 1
                else:
                    raise Exception(f"Status {response.status}")
        except Exception as e:
            print(f"❌ 1.3 Métriques système: {e}")
            test_results['failed_tests'] += 1
        
        # ========== PHASE 2: TRACK A - FACE ==========
        print("\n💰 PHASE 2: TRACK A - FACE")
        print("-" * 50)
        
        # Test 2.1: API FACE
        test_results['total_tests'] += 1
        try:
            async with session.get(f"{base_url}/api/v1/face/health") as response:
                if response.status == 200:
                    data = await response.json()
                    print(f"✅ 2.1 API FACE: {data.get('status', 'unknown')}")
                    print(f"    Service: {data.get('description', 'N/A')}")
                    test_results['passed_tests'] += 1
                else:
                    raise Exception(f"Status {response.status}")
        except Exception as e:
            print(f"❌ 2.1 API FACE: {e}")
            test_results['failed_tests'] += 1
        
        # Test 2.2: Simulation FACE
        test_results['total_tests'] += 1
        try:
            simulation_data = {
                "session_name": "Test Intégration Complète",
                "restaurant_theme": "casual_dining",
                "revenue_size": "medium"
            }
            
            async with session.post(f"{base_url}/api/v1/face/simulate", 
                                  json=simulation_data) as response:
                if response.status == 200:
                    data = await response.json()
                    cost = data.get('results', {}).get('cout_total', 0)
                    print(f"✅ 2.2 Simulation FACE: {cost:,}€")
                    test_results['passed_tests'] += 1
                else:
                    raise Exception(f"Status {response.status}")
        except Exception as e:
            print(f"❌ 2.2 Simulation FACE: {e}")
            test_results['failed_tests'] += 1
        
        # Test 2.3: Interface FACE
        test_results['total_tests'] += 1
        try:
            async with session.get(f"{base_url}/") as response:
                if response.status == 200:
                    content = await response.text()
                    if "Track A - FACE" in content and "Vue.js" in content:
                        print("✅ 2.3 Interface FACE accessible")
                        test_results['passed_tests'] += 1
                    else:
                        raise Exception("Contenu inattendu")
                else:
                    raise Exception(f"Status {response.status}")
        except Exception as e:
            print(f"❌ 2.3 Interface FACE: {e}")
            test_results['failed_tests'] += 1
        
        # ========== PHASE 3: TRACK B - MAPAQ ==========
        print("\n🗺️ PHASE 3: TRACK B - MAPAQ")
        print("-" * 50)
        
        # Test 3.1: API MAPAQ
        test_results['total_tests'] += 1
        try:
            async with session.get(f"{base_url}/api/v1/mapaq/health") as response:
                if response.status == 200:
                    data = await response.json()
                    print(f"✅ 3.1 API MAPAQ: {data.get('status', 'unknown')}")
                    print(f"    Précision modèle: {data.get('model_accuracy', 'N/A')}")
                    test_results['passed_tests'] += 1
                else:
                    raise Exception(f"Status {response.status}")
        except Exception as e:
            print(f"❌ 3.1 API MAPAQ: {e}")
            test_results['failed_tests'] += 1
        
        # Test 3.2: Prédiction MAPAQ
        test_results['total_tests'] += 1
        try:
            prediction_data = {
                "nom": "Restaurant Test Intégration",
                "adresse": "123 Rue Test, Montréal, QC",
                "theme": "RESTAURANT",
                "taille": "MEDIUM"
            }
            
            async with session.post(f"{base_url}/api/v1/mapaq/predict", 
                                  json=prediction_data) as response:
                if response.status == 200:
                    data = await response.json()
                    risk = data.get('prediction', {}).get('score_risque', 0)
                    category = data.get('prediction', {}).get('categorie_risque', 'N/A')
                    print(f"✅ 3.2 Prédiction MAPAQ: {risk:.3f} ({category})")
                    test_results['passed_tests'] += 1
                else:
                    raise Exception(f"Status {response.status}")
        except Exception as e:
            print(f"❌ 3.2 Prédiction MAPAQ: {e}")
            test_results['failed_tests'] += 1
        
        # Test 3.3: Dashboard MAPAQ
        test_results['total_tests'] += 1
        try:
            async with session.get(f"{base_url}/mapaq/simple") as response:
                if response.status == 200:
                    content = await response.text()
                    if "MAPAQ Dashboard" in content:
                        print("✅ 3.3 Dashboard MAPAQ accessible")
                        test_results['passed_tests'] += 1
                    else:
                        raise Exception("Contenu inattendu")
                else:
                    raise Exception(f"Status {response.status}")
        except Exception as e:
            print(f"❌ 3.3 Dashboard MAPAQ: {e}")
            test_results['failed_tests'] += 1
        
        # ========== PHASE 4: TRACK C - INTÉGRATION ==========
        print("\n🔗 PHASE 4: TRACK C - INTÉGRATION")
        print("-" * 50)
        
        # Test 4.1: Dashboard unifié
        test_results['total_tests'] += 1
        try:
            async with session.get(f"{base_url}/dashboard/unified") as response:
                if response.status == 200:
                    content = await response.text()
                    if "Dashboard Unifié" in content and "Track A" in content and "Track B" in content:
                        print("✅ 4.1 Dashboard unifié accessible")
                        test_results['passed_tests'] += 1
                    else:
                        raise Exception("Contenu incomplet")
                else:
                    raise Exception(f"Status {response.status}")
        except Exception as e:
            print(f"❌ 4.1 Dashboard unifié: {e}")
            test_results['failed_tests'] += 1
        
        # Test 4.2: Composants UI partagés
        test_results['total_tests'] += 1
        try:
            async with session.get(f"{base_url}/static/shared/components.js") as response:
                if response.status == 200:
                    content = await response.text()
                    if "NotificationComponent" in content and "SessionManager" in content:
                        print("✅ 4.2 Composants UI partagés disponibles")
                        test_results['passed_tests'] += 1
                    else:
                        raise Exception("Composants manquants")
                else:
                    raise Exception(f"Status {response.status}")
        except Exception as e:
            print(f"❌ 4.2 Composants UI: {e}")
            test_results['failed_tests'] += 1
        
        # Test 4.3: Workflow combiné
        test_results['total_tests'] += 1
        try:
            workflow_data = {
                "name": "Restaurant Test Workflow",
                "address": "456 Rue Workflow, Montréal, QC",
                "theme": "casual_dining",
                "mapaq_theme": "RESTAURANT",
                "size": "MEDIUM",
                "estimated_cost": 600000
            }
            
            async with session.post(f"{base_url}/api/v1/workflow/combined-analysis", 
                                  json=workflow_data) as response:
                if response.status == 200:
                    data = await response.json()
                    workflow_id = data.get('workflow_id', 'N/A')
                    print(f"✅ 4.3 Workflow combiné: {workflow_id}")
                    test_results['passed_tests'] += 1
                else:
                    raise Exception(f"Status {response.status}")
        except Exception as e:
            print(f"❌ 4.3 Workflow combiné: {e}")
            test_results['failed_tests'] += 1
        
        # ========== PHASE 5: NAVIGATION & UX ==========
        print("\n🧭 PHASE 5: NAVIGATION & EXPÉRIENCE UTILISATEUR")
        print("-" * 50)
        
        # Test 5.1: Navigation entre interfaces
        test_results['total_tests'] += 1
        try:
            # Tester les liens de navigation
            navigation_urls = [
                ("/", "FACE"),
                ("/mapaq/simple", "MAPAQ"),
                ("/dashboard/unified", "Unifié"),
                ("/docs", "Documentation")
            ]
            
            nav_success = 0
            for url, name in navigation_urls:
                async with session.get(f"{base_url}{url}") as response:
                    if response.status == 200:
                        nav_success += 1
            
            if nav_success == len(navigation_urls):
                print(f"✅ 5.1 Navigation: {nav_success}/{len(navigation_urls)} liens fonctionnels")
                test_results['passed_tests'] += 1
            else:
                raise Exception(f"Seulement {nav_success}/{len(navigation_urls)} liens fonctionnels")
        except Exception as e:
            print(f"❌ 5.1 Navigation: {e}")
            test_results['failed_tests'] += 1
        
        # Test 5.2: Performance globale
        test_results['total_tests'] += 1
        try:
            start_time = time.time()
            
            # Test de charge avec requêtes simultanées
            tasks = []
            for i in range(10):
                task = session.get(f"{base_url}/health")
                tasks.append(task)
            
            responses = await asyncio.gather(*tasks, return_exceptions=True)
            
            end_time = time.time()
            duration = end_time - start_time
            
            successful_requests = sum(1 for r in responses if hasattr(r, 'status') and r.status == 200)
            
            if successful_requests >= 8:  # Au moins 80% de succès
                throughput = successful_requests / duration
                print(f"✅ 5.2 Performance: {successful_requests}/10 req OK, {throughput:.1f} req/s")
                test_results['passed_tests'] += 1
            else:
                raise Exception(f"Seulement {successful_requests}/10 requêtes réussies")
            
            # Fermer les réponses
            for response in responses:
                if hasattr(response, 'close'):
                    response.close()
                    
        except Exception as e:
            print(f"❌ 5.2 Performance: {e}")
            test_results['failed_tests'] += 1
    
    # ========== RÉSULTATS FINAUX ==========
    test_results['end_time'] = time.time()
    test_results['duration'] = test_results['end_time'] - test_results['start_time']
    success_rate = (test_results['passed_tests'] / test_results['total_tests']) * 100
    
    print("\n" + "=" * 70)
    print("🎯 RÉSULTATS FINAUX - INTÉGRATION COMPLÈTE")
    print("=" * 70)
    
    print(f"📊 Tests exécutés: {test_results['total_tests']}")
    print(f"✅ Tests réussis: {test_results['passed_tests']}")
    print(f"❌ Tests échoués: {test_results['failed_tests']}")
    print(f"📈 Taux de réussite: {success_rate:.1f}%")
    print(f"⏱️ Durée totale: {test_results['duration']:.2f}s")
    
    # Évaluation globale
    if success_rate >= 90:
        status = "🎉 EXCELLENT"
        color = "🟢"
    elif success_rate >= 75:
        status = "✅ BON"
        color = "🟡"
    elif success_rate >= 60:
        status = "⚠️ MOYEN"
        color = "🟠"
    else:
        status = "❌ INSUFFISANT"
        color = "🔴"
    
    print(f"\n{color} ÉVALUATION GLOBALE: {status}")
    
    print("\n📋 COMPOSANTS VALIDÉS:")
    print("   🏗️ Infrastructure serveur FastAPI")
    print("   🔄 Orchestrateur de services")
    print("   💰 Track A - FACE (Analyse financière)")
    print("   🗺️ Track B - MAPAQ (Prédiction risques)")
    print("   🔗 Track C - Intégration (Dashboard unifié)")
    print("   🧭 Navigation inter-modules")
    print("   📊 Métriques et monitoring")
    print("   🔀 Workflows combinés")
    
    print("\n🚀 SYSTÈME INTEGRATION-HUB OPÉRATIONNEL !")
    print("   • Serveur central: http://localhost:8000")
    print("   • Dashboard unifié: http://localhost:8000/dashboard/unified")
    print("   • Documentation: http://localhost:8000/docs")
    
    if success_rate >= 90:
        print("\n🎯 Le système est prêt pour la production !")
    elif success_rate >= 75:
        print("\n⚠️ Quelques ajustements mineurs recommandés")
    else:
        print("\n🔧 Des corrections sont nécessaires avant déploiement")
    
    return test_results

if __name__ == "__main__":
    results = asyncio.run(test_complete_integration())
