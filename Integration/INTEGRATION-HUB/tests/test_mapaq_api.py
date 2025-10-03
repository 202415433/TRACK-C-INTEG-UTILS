"""
Test des endpoints Track B - MAPAQ
Vérification que l'API répond correctement pour le dashboard
"""

import asyncio
import aiohttp
import json

async def test_mapaq_endpoints():
    """Test complet des endpoints MAPAQ"""
    
    print("🗺️ Test des endpoints Track B - MAPAQ")
    print("=" * 50)
    
    base_url = "http://localhost:8000"
    
    async with aiohttp.ClientSession() as session:
        
        # Test 1: Health check MAPAQ
        print("1️⃣ Test health check MAPAQ...")
        try:
            async with session.get(f"{base_url}/api/v1/mapaq/health") as response:
                if response.status == 200:
                    data = await response.json()
                    print(f"   ✅ Health check OK - Service: {data.get('service')}")
                    print(f"      Précision modèle: {data.get('model_accuracy', 'N/A')}")
                else:
                    print(f"   ❌ Health check échoué: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur health check: {e}")
        
        # Test 2: Dashboard data
        print("\n2️⃣ Test données dashboard...")
        try:
            async with session.get(f"{base_url}/api/v1/mapaq/dashboard") as response:
                if response.status == 200:
                    data = await response.json()
                    print(f"   ✅ Dashboard OK - {data.get('total_restaurants', 0)} restaurants")
                    print(f"      Risque élevé: {data.get('high_risk_count', 0)}")
                    print(f"      Risque moyen: {data.get('medium_risk_count', 0)}")
                    print(f"      Risque faible: {data.get('low_risk_count', 0)}")
                    
                    # Test avec filtres
                    async with session.get(f"{base_url}/api/v1/mapaq/dashboard?zone=montreal&risk_category=HIGH") as filtered_response:
                        if filtered_response.status == 200:
                            print(f"   ✅ Filtres dashboard fonctionnels")
                        else:
                            print(f"   ⚠️  Filtres dashboard: {filtered_response.status}")
                else:
                    print(f"   ❌ Dashboard échoué: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur dashboard: {e}")
        
        # Test 3: Prédiction
        print("\n3️⃣ Test prédiction...")
        try:
            prediction_data = {
                "nom": "Restaurant Test MAPAQ",
                "adresse": "123 Rue Saint-Denis, Montréal, QC",
                "theme": "RESTAURANT",
                "taille": "MEDIUM"
            }
            
            async with session.post(
                f"{base_url}/api/v1/mapaq/predict",
                json=prediction_data
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    prediction = data.get('prediction', {})
                    score = prediction.get('score_risque', 0)
                    category = prediction.get('categorie_risque', 'UNKNOWN')
                    
                    print(f"   ✅ Prédiction OK - Score: {score:.3f}, Catégorie: {category}")
                    
                    # Vérifier les recommandations
                    recommendations = prediction.get('recommandations', [])
                    if recommendations:
                        print(f"      Recommandations: {len(recommendations)} trouvées")
                    
                    # Vérifier les facteurs de risque
                    factors = prediction.get('facteurs_risque', {})
                    if factors:
                        print(f"      Facteurs analysés: {', '.join(factors.keys())}")
                else:
                    print(f"   ❌ Prédiction échouée: {response.status}")
                    text = await response.text()
                    print(f"      Réponse: {text[:200]}")
        except Exception as e:
            print(f"   ❌ Erreur prédiction: {e}")
        
        # Test 4: Analyse batch
        print("\n4️⃣ Test analyse batch...")
        try:
            batch_data = {
                "restaurants": [
                    {"nom": "Restaurant A", "theme": "RESTAURANT"},
                    {"nom": "Fast Food B", "theme": "FAST_FOOD"},
                    {"nom": "Café C", "theme": "CAFE"}
                ]
            }
            
            async with session.post(
                f"{base_url}/api/v1/mapaq/analyze",
                json=batch_data
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    results = data.get('results', {})
                    print(f"   ✅ Analyse batch OK - {results.get('total_analyzed', 0)} analysés")
                    print(f"      Répartition: {results.get('high_risk', 0)} élevé, {results.get('medium_risk', 0)} moyen, {results.get('low_risk', 0)} faible")
                else:
                    print(f"   ❌ Analyse batch échouée: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur analyse batch: {e}")
        
        # Test 5: Géocodage
        print("\n5️⃣ Test géocodage...")
        try:
            geocode_data = {
                "address": "1234 Rue Sainte-Catherine, Montréal, QC"
            }
            
            async with session.post(
                f"{base_url}/api/v1/mapaq/geocode",
                json=geocode_data
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    lat = data.get('latitude', 0)
                    lng = data.get('longitude', 0)
                    confidence = data.get('confidence', 0)
                    print(f"   ✅ Géocodage OK - Lat: {lat:.4f}, Lng: {lng:.4f}")
                    print(f"      Confiance: {confidence:.3f}")
                else:
                    print(f"   ❌ Géocodage échoué: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur géocodage: {e}")
        
        # Test 6: Clusters spatiaux
        print("\n6️⃣ Test clusters spatiaux...")
        try:
            async with session.get(f"{base_url}/api/v1/mapaq/spatial/clusters") as response:
                if response.status == 200:
                    data = await response.json()
                    cluster_count = data.get('cluster_count', 0)
                    total_restaurants = data.get('total_restaurants', 0)
                    print(f"   ✅ Clusters OK - {cluster_count} clusters, {total_restaurants} restaurants")
                else:
                    print(f"   ❌ Clusters échoué: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur clusters: {e}")
        
        # Test 7: Statistiques spatiales
        print("\n7️⃣ Test statistiques spatiales...")
        try:
            async with session.get(f"{base_url}/api/v1/mapaq/spatial/stats") as response:
                if response.status == 200:
                    data = await response.json()
                    coverage = data.get('geographic_coverage_km2', 0)
                    density = data.get('density_per_km2', 0)
                    print(f"   ✅ Stats spatiales OK - Couverture: {coverage} km², Densité: {density:.3f}/km²")
                else:
                    print(f"   ❌ Stats spatiales échoué: {response.status}")
        except Exception as e:
            print(f"   ❌ Erreur stats spatiales: {e}")
    
    print("\n" + "=" * 50)
    print("🎯 Tests MAPAQ terminés !")
    print("\n💡 Si tous les tests sont ✅, le dashboard MAPAQ devrait fonctionner.")
    print("   Accédez à: http://localhost:8000/mapaq/simple")

if __name__ == "__main__":
    asyncio.run(test_mapaq_endpoints())
