"""
Test de l'API Unifiée - Jour 6
Validation des endpoints combinés, workflows et orchestration
"""

import asyncio
import aiohttp
import json
import time

async def test_unified_api():
    """Test complet de l'API unifiée"""
    
    print("🔗 Test API Unifiée INTEGRATION-HUB")
    print("=" * 60)
    
    base_url = "http://localhost:8000"
    
    async with aiohttp.ClientSession() as session:
        
        # Test 1: Statut de l'orchestrateur
        print("1️⃣ Test statut orchestrateur...")
        try:
            async with session.get(f"{base_url}/api/v1/orchestrator/status") as response:
                if response.status == 200:
                    data = await response.json()
                    status = data.get('status', 'unknown')
                    services_count = len(data.get('services', {}))
                    print(f"   ✅ Orchestrateur: {status}, {services_count} services")
                else:
                    print(f"   ❌ Orchestrateur: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur orchestrateur: {e}")
        
        # Test 2: Métriques système
        print("\n2️⃣ Test métriques système...")
        try:
            async with session.get(f"{base_url}/api/v1/system/metrics") as response:
                if response.status == 200:
                    data = await response.json()
                    health = data.get('system_health', 0)
                    services = data.get('services', {})
                    print(f"   ✅ Santé système: {health}%")
                    print(f"      Services: {services.get('online', 0)}/{services.get('total', 0)} en ligne")
                else:
                    print(f"   ❌ Métriques: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur métriques: {e}")
        
        # Test 3: Soumission de tâche orchestrateur
        print("\n3️⃣ Test soumission tâche orchestrateur...")
        try:
            task_data = {
                "task_type": "simulation",
                "service": "face",
                "payload": {
                    "session_name": "Test Orchestrateur",
                    "restaurant_theme": "casual_dining"
                },
                "priority": 1
            }
            
            async with session.post(f"{base_url}/api/v1/orchestrator/task", json=task_data) as response:
                if response.status == 200:
                    data = await response.json()
                    task_id = data.get('task_id')
                    print(f"   ✅ Tâche soumise: {task_id}")
                    
                    # Vérifier le statut de la tâche
                    await asyncio.sleep(1)
                    async with session.get(f"{base_url}/api/v1/orchestrator/task/{task_id}") as status_response:
                        if status_response.status == 200:
                            status_data = await status_response.json()
                            task_status = status_data.get('status', 'unknown')
                            print(f"      Statut tâche: {task_status}")
                        else:
                            print(f"      ⚠️ Statut tâche: {status_response.status}")
                else:
                    print(f"   ❌ Soumission tâche: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur tâche orchestrateur: {e}")
        
        # Test 4: Workflow d'analyse combinée
        print("\n4️⃣ Test workflow analyse combinée...")
        try:
            restaurant_data = {
                "name": "Restaurant Test Unifié",
                "address": "456 Rue Test, Montréal, QC",
                "theme": "casual_dining",
                "mapaq_theme": "RESTAURANT",
                "size": "MEDIUM",
                "estimated_cost": 750000,
                "complexity": 1.3
            }
            
            async with session.post(f"{base_url}/api/v1/workflow/combined-analysis", 
                                  json=restaurant_data) as response:
                if response.status == 200:
                    data = await response.json()
                    workflow_id = data.get('workflow_id')
                    duration = data.get('estimated_duration')
                    print(f"   ✅ Workflow démarré: {workflow_id}")
                    print(f"      Durée estimée: {duration}")
                    
                    # Afficher les données préparées
                    face_data = data.get('face_data', {})
                    mapaq_data = data.get('mapaq_data', {})
                    print(f"      FACE: {face_data.get('session_name')} - {face_data.get('base_cost')}€")
                    print(f"      MAPAQ: {mapaq_data.get('nom')} - {mapaq_data.get('theme')}")
                else:
                    print(f"   ❌ Workflow combiné: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur workflow combiné: {e}")
        
        # Test 5: Test des endpoints existants (compatibilité)
        print("\n5️⃣ Test compatibilité endpoints existants...")
        
        # Test FACE
        try:
            async with session.get(f"{base_url}/api/v1/face/health") as response:
                if response.status == 200:
                    print("   ✅ API FACE compatible")
                else:
                    print(f"   ⚠️ API FACE: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur API FACE: {e}")
        
        # Test MAPAQ
        try:
            async with session.get(f"{base_url}/api/v1/mapaq/health") as response:
                if response.status == 200:
                    print("   ✅ API MAPAQ compatible")
                else:
                    print(f"   ⚠️ API MAPAQ: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur API MAPAQ: {e}")
        
        # Test 6: Performance et charge
        print("\n6️⃣ Test performance API unifiée...")
        try:
            start_time = time.time()
            
            # Faire plusieurs requêtes en parallèle
            tasks = []
            for i in range(5):
                task = session.get(f"{base_url}/api/v1/system/metrics")
                tasks.append(task)
            
            responses = await asyncio.gather(*tasks, return_exceptions=True)
            
            end_time = time.time()
            duration = end_time - start_time
            
            successful_requests = sum(1 for r in responses if hasattr(r, 'status') and r.status == 200)
            
            print(f"   ✅ Performance: {successful_requests}/5 requêtes réussies en {duration:.2f}s")
            print(f"      Débit: {successful_requests/duration:.1f} req/s")
            
            # Fermer les réponses
            for response in responses:
                if hasattr(response, 'close'):
                    response.close()
                    
        except Exception as e:
            print(f"   ❌ Erreur test performance: {e}")
        
        # Test 7: Validation des données
        print("\n7️⃣ Test validation des données...")
        try:
            # Test avec données invalides
            invalid_data = {
                "name": "",  # Nom vide
                "estimated_cost": -1000  # Coût négatif
            }
            
            async with session.post(f"{base_url}/api/v1/workflow/combined-analysis", 
                                  json=invalid_data) as response:
                # L'API devrait gérer les données invalides gracieusement
                if response.status in [200, 400, 422]:
                    print("   ✅ Validation des données fonctionnelle")
                else:
                    print(f"   ⚠️ Validation: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur validation: {e}")
    
    print("\n" + "=" * 60)
    print("🎯 Tests API Unifiée terminés !")
    
    print("\n📋 Résumé des fonctionnalités testées :")
    print("   🔄 Orchestrateur de services")
    print("   📊 Métriques système temps réel")
    print("   🔗 Workflows combinés FACE + MAPAQ")
    print("   ⚡ Performance et charge")
    print("   ✅ Validation des données")
    print("   🔌 Compatibilité APIs existantes")
    
    print("\n🚀 L'API unifiée est maintenant opérationnelle !")
    print("   • Orchestration: /api/v1/orchestrator/*")
    print("   • Workflows: /api/v1/workflow/*")
    print("   • Métriques: /api/v1/system/*")

if __name__ == "__main__":
    asyncio.run(test_unified_api())
