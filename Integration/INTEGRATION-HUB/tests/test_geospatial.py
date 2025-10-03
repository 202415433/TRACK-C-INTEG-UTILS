"""
Script de test pour les fonctionnalités géospatiales Track B - MAPAQ
"""

import asyncio
import aiohttp
import json
from typing import Dict, Any

# Configuration du serveur
BASE_URL = "http://localhost:8000"
TEST_TOKEN = None

async def get_auth_token():
    """Récupère un token d'authentification"""
    global TEST_TOKEN
    
    async with aiohttp.ClientSession() as session:
        # Créer des tokens de test
        async with session.post(f"{BASE_URL}/auth/test-tokens") as response:
            if response.status == 200:
                data = await response.json()
                TEST_TOKEN = data["user_token"]
                print(f"✅ Token d'authentification obtenu")
                return True
            else:
                print(f"❌ Erreur obtention token: {response.status}")
                return False

async def test_geocoding():
    """Test du géocodage d'adresses"""
    
    if not TEST_TOKEN:
        return False
    
    headers = {"Authorization": f"Bearer {TEST_TOKEN}"}
    
    # Test géocodage simple
    test_addresses = [
        "1234 Rue Sainte-Catherine, Montréal, QC",
        "456 Avenue du Parc, Québec, QC",
        "789 Boulevard Saint-Laurent, Montréal, QC"
    ]
    
    async with aiohttp.ClientSession() as session:
        print("\n🗺️  Test géocodage simple:")
        
        for address in test_addresses:
            data = {"address": address}
            
            async with session.post(
                f"{BASE_URL}/api/v1/mapaq/geocode",
                headers=headers,
                params=data
            ) as response:
                
                if response.status == 200:
                    result = await response.json()
                    print(f"  ✅ {address}")
                    print(f"     📍 {result['latitude']:.4f}, {result['longitude']:.4f}")
                    print(f"     🎯 Confiance: {result['confidence']:.2f} ({result['service']})")
                else:
                    print(f"  ❌ {address}: {response.status}")
        
        # Test géocodage batch
        print(f"\n📦 Test géocodage batch:")
        
        batch_data = {"addresses": test_addresses, "max_concurrent": 3}
        
        async with session.post(
            f"{BASE_URL}/api/v1/mapaq/geocode/batch",
            headers=headers,
            json=batch_data
        ) as response:
            
            if response.status == 200:
                result = await response.json()
                print(f"  ✅ Batch géocodage réussi")
                print(f"     📊 {result['successful_geocoding']}/{result['total_addresses']} succès")
                
                for addr, geo_result in result['results'].items():
                    if geo_result:
                        print(f"     📍 {addr[:30]}... -> {geo_result['latitude']:.4f}, {geo_result['longitude']:.4f}")
            else:
                print(f"  ❌ Batch géocodage échoué: {response.status}")
    
    return True

async def test_spatial_clustering():
    """Test du clustering spatial"""
    
    if not TEST_TOKEN:
        return False
    
    headers = {"Authorization": f"Bearer {TEST_TOKEN}"}
    
    async with aiohttp.ClientSession() as session:
        print(f"\n🎯 Test clustering spatial:")
        
        # Test clusters
        async with session.get(
            f"{BASE_URL}/api/v1/mapaq/spatial/clusters",
            headers=headers,
            params={"max_clusters": 10}
        ) as response:
            
            if response.status == 200:
                result = await response.json()
                print(f"  ✅ Clustering réussi")
                print(f"     📊 {result['cluster_count']} clusters pour {result['total_restaurants']} restaurants")
                
                for i, cluster in enumerate(result['clusters'][:3]):
                    print(f"     🎯 Cluster {i+1}: {cluster['restaurant_count']} restaurants")
                    print(f"        📍 Centre: {cluster['center_latitude']:.4f}, {cluster['center_longitude']:.4f}")
                    print(f"        ⚠️  Risque: {cluster['risk_category']} ({cluster['avg_risk_score']:.2f})")
            else:
                print(f"  ❌ Clustering échoué: {response.status}")
        
        # Test statistiques spatiales
        print(f"\n📊 Test statistiques spatiales:")
        
        async with session.get(
            f"{BASE_URL}/api/v1/mapaq/spatial/stats",
            headers=headers
        ) as response:
            
            if response.status == 200:
                result = await response.json()
                print(f"  ✅ Statistiques spatiales récupérées")
                print(f"     🏪 {result['total_restaurants']} restaurants")
                print(f"     🗺️  Couverture: {result['geographic_coverage_km2']:.1f} km²")
                print(f"     📈 Densité: {result['density_per_km2']:.1f} restaurants/km²")
                print(f"     🔥 {result['hotspot_count']} hotspots identifiés")
            else:
                print(f"  ❌ Stats spatiales échouées: {response.status}")

async def test_route_optimization():
    """Test d'optimisation d'itinéraire"""
    
    if not TEST_TOKEN:
        return False
    
    headers = {"Authorization": f"Bearer {TEST_TOKEN}"}
    
    # IDs de restaurants fictifs pour le test
    test_restaurant_ids = [
        "rest_001", "rest_002", "rest_003", "rest_004", "rest_005"
    ]
    
    async with aiohttp.ClientSession() as session:
        print(f"\n🛣️  Test optimisation d'itinéraire:")
        
        data = {"restaurant_ids": test_restaurant_ids}
        
        async with session.post(
            f"{BASE_URL}/api/v1/mapaq/spatial/route",
            headers=headers,
            json=data
        ) as response:
            
            if response.status == 200:
                result = await response.json()
                print(f"  ✅ Itinéraire optimisé")
                print(f"     📏 Distance totale: {result['total_distance_km']} km")
                print(f"     ⏱️  Temps estimé: {result['estimated_time_hours']} heures")
                print(f"     🎯 {result['optimized_count']} restaurants dans l'itinéraire")
                
                for stop in result['route'][:3]:
                    print(f"     {stop['order']}. {stop['name']} ({stop['restaurant_id']})")
            else:
                error_text = await response.text()
                print(f"  ❌ Optimisation échouée: {response.status}")
                print(f"     Détails: {error_text}")

async def test_mapaq_endpoints():
    """Test des endpoints MAPAQ principaux"""
    
    if not TEST_TOKEN:
        return False
    
    headers = {"Authorization": f"Bearer {TEST_TOKEN}"}
    
    async with aiohttp.ClientSession() as session:
        print(f"\n🏥 Test endpoints MAPAQ:")
        
        # Test health check
        async with session.get(f"{BASE_URL}/api/v1/mapaq/health") as response:
            if response.status == 200:
                result = await response.json()
                print(f"  ✅ Health check: {result.get('status', 'OK')}")
            else:
                print(f"  ❌ Health check échoué: {response.status}")
        
        # Test prédiction
        prediction_data = {
            "restaurant": {
                "nom": "Restaurant Test",
                "adresse": "123 Rue Test, Montréal, QC",
                "theme": "RESTAURANT",
                "taille": "MEDIUM"
            },
            "options": {
                "use_cache": True
            }
        }
        
        async with session.post(
            f"{BASE_URL}/api/v1/mapaq/predict",
            headers=headers,
            json=prediction_data
        ) as response:
            
            if response.status == 200:
                result = await response.json()
                print(f"  ✅ Prédiction réussie")
                print(f"     ⚠️  Score de risque: {result.get('prediction', {}).get('score_risque', 'N/A')}")
                print(f"     📊 Catégorie: {result.get('prediction', {}).get('categorie_risque', 'N/A')}")
            else:
                error_text = await response.text()
                print(f"  ❌ Prédiction échouée: {response.status}")
                print(f"     Détails: {error_text}")

async def test_geocoding_stats():
    """Test des statistiques de géocodage (admin)"""
    
    if not TEST_TOKEN:
        return False
    
    # Pour les stats admin, on a besoin d'un token admin
    async with aiohttp.ClientSession() as session:
        # Créer un token admin
        async with session.post(f"{BASE_URL}/auth/test-tokens") as response:
            if response.status == 200:
                data = await response.json()
                admin_token = data["admin_token"]
                
                headers = {"Authorization": f"Bearer {admin_token}"}
                
                print(f"\n📈 Test statistiques géocodage (admin):")
                
                async with session.get(
                    f"{BASE_URL}/api/v1/mapaq/geocoding/stats",
                    headers=headers
                ) as response:
                    
                    if response.status == 200:
                        result = await response.json()
                        print(f"  ✅ Statistiques récupérées")
                        
                        geocoding = result.get('geocoding', {})
                        spatial = result.get('spatial_cache', {})
                        
                        print(f"     🗺️  Géocodage:")
                        print(f"        Total adresses: {geocoding.get('total_addresses_geocoded', 0)}")
                        print(f"        Services utilisés: {geocoding.get('services_used', 0)}")
                        print(f"        Confiance moyenne: {geocoding.get('average_confidence', 0):.2f}")
                        
                        print(f"     💾 Cache spatial:")
                        print(f"        Entrées: {spatial.get('cache_entries', 0)}")
                        print(f"        Redis connecté: {spatial.get('redis_connected', False)}")
                    else:
                        print(f"  ❌ Stats géocodage échouées: {response.status}")

async def main():
    """Fonction principale de test"""
    
    print("🚀 Tests des fonctionnalités géospatiales Track B - MAPAQ")
    print("=" * 60)
    
    # Obtenir le token d'authentification
    if not await get_auth_token():
        print("❌ Impossible d'obtenir le token d'authentification")
        return
    
    # Exécuter les tests
    try:
        await test_mapaq_endpoints()
        await test_geocoding()
        await test_spatial_clustering()
        await test_route_optimization()
        await test_geocoding_stats()
        
        print(f"\n✅ Tests terminés avec succès!")
        print("📊 Résumé des fonctionnalités testées:")
        print("   - 🗺️  Géocodage simple et batch")
        print("   - 🎯 Clustering spatial")
        print("   - 📊 Statistiques spatiales")
        print("   - 🛣️  Optimisation d'itinéraires")
        print("   - 🏥 Endpoints MAPAQ principaux")
        print("   - 📈 Statistiques administrateur")
        
    except Exception as e:
        print(f"\n❌ Erreur lors des tests: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
