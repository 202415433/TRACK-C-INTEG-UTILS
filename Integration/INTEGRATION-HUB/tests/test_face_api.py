"""
Test des endpoints Track A - FACE
Vérification que l'API répond correctement pour l'interface Vue.js
"""

import asyncio
import aiohttp
import json

async def test_face_endpoints():
    """Test complet des endpoints FACE"""
    
    print("🧪 Test des endpoints Track A - FACE")
    print("=" * 50)
    
    base_url = "http://localhost:8000"
    
    async with aiohttp.ClientSession() as session:
        
        # Test 1: Health check
        print("1️⃣ Test health check...")
        try:
            async with session.get(f"{base_url}/api/v1/face/health") as response:
                if response.status == 200:
                    data = await response.json()
                    print(f"   ✅ Health check OK - Service: {data.get('service')}")
                else:
                    print(f"   ❌ Health check échoué: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur health check: {e}")
        
        # Test 2: Auth tokens
        print("\n2️⃣ Test authentification...")
        try:
            async with session.get(f"{base_url}/auth/test-tokens") as response:
                if response.status == 200:
                    data = await response.json()
                    print(f"   ✅ Tokens OK - User token: {data.get('user_token')[:20]}...")
                    token = data.get('user_token')
                else:
                    print(f"   ❌ Auth échoué: {response.status}")
                    token = None
        except Exception as e:
            print(f"   ❌ Erreur auth: {e}")
            token = None
        
        # Test 3: Scénarios (utilisé pour l'historique)
        print("\n3️⃣ Test scénarios...")
        try:
            async with session.get(f"{base_url}/api/v1/face/scenarios") as response:
                if response.status == 200:
                    data = await response.json()
                    scenarios = data.get('scenarios', [])
                    print(f"   ✅ Scénarios OK - {len(scenarios)} scénarios trouvés")
                    
                    # Vérifier le format attendu par Vue.js
                    if scenarios and len(scenarios) > 0:
                        first_scenario = scenarios[0]
                        required_fields = ['scenario_id', 'session_name', 'restaurant_theme', 'total_cost', 'created_at']
                        missing_fields = [field for field in required_fields if field not in first_scenario]
                        
                        if not missing_fields:
                            print(f"   ✅ Format scénario correct")
                        else:
                            print(f"   ⚠️  Champs manquants: {missing_fields}")
                else:
                    print(f"   ❌ Scénarios échoué: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur scénarios: {e}")
        
        # Test 4: Simulation
        print("\n4️⃣ Test simulation...")
        try:
            simulation_data = {
                "session_name": "Test API",
                "restaurant_theme": "casual_dining",
                "kitchen_size_sqm": 80,
                "staff_count": 8,
                "equipment_value": 150000
            }
            
            headers = {}
            if token:
                headers['Authorization'] = f'Bearer {token}'
            
            async with session.post(
                f"{base_url}/api/v1/face/simulate",
                json=simulation_data,
                headers=headers
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    results = data.get('results', {})
                    total_cost = results.get('cout_total', 0)
                    print(f"   ✅ Simulation OK - Coût total: {total_cost:,} CAD")
                    
                    # Vérifier le format des résultats
                    required_fields = ['cout_total', 'personnel', 'equipement', 'immobilier', 'operationnel']
                    missing_fields = [field for field in required_fields if field not in results]
                    
                    if not missing_fields:
                        print(f"   ✅ Format résultats correct")
                        print(f"      - Personnel: {results.get('personnel'):,} CAD")
                        print(f"      - Équipement: {results.get('equipement'):,} CAD")
                        print(f"      - Immobilier: {results.get('immobilier'):,} CAD")
                        print(f"      - Opérationnel: {results.get('operationnel'):,} CAD")
                    else:
                        print(f"   ⚠️  Champs manquants dans résultats: {missing_fields}")
                else:
                    print(f"   ❌ Simulation échouée: {response.status}")
                    text = await response.text()
                    print(f"      Réponse: {text[:200]}")
        except Exception as e:
            print(f"   ❌ Erreur simulation: {e}")
        
        # Test 5: Export
        print("\n5️⃣ Test export...")
        try:
            export_data = {
                "format": "pdf",
                "simulation_id": "test_sim_123"
            }
            
            async with session.post(
                f"{base_url}/api/v1/face/export",
                json=export_data,
                headers=headers
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    print(f"   ✅ Export OK - ID: {data.get('export_id')}")
                else:
                    print(f"   ❌ Export échoué: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur export: {e}")
    
    print("\n" + "=" * 50)
    print("🎯 Tests terminés !")
    print("\n💡 Si tous les tests sont ✅, l'erreur d'initialisation devrait être corrigée.")
    print("   Rafraîchissez la page web pour voir les changements.")

if __name__ == "__main__":
    asyncio.run(test_face_endpoints())
