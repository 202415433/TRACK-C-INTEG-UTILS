"""
Optimiseur spatial pour Track B - MAPAQ
Optimisation des requêtes géospatiales et clustering
"""

import asyncio
import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
import json
from dataclasses import dataclass

from logging_config import get_logger
from database.mapaq_postgres_adapter import mapaq_postgres_adapter
from cache.redis_cache import redis_cache

logger = get_logger(__name__)

@dataclass
class SpatialCluster:
    """Cluster spatial de restaurants"""
    center_lat: float
    center_lon: float
    radius_km: float
    restaurant_count: int
    avg_risk_score: float
    risk_category: str
    restaurants: List[Dict[str, Any]]

@dataclass
class SpatialStats:
    """Statistiques spatiales"""
    total_restaurants: int
    geographic_coverage_km2: float
    density_per_km2: float
    clusters: List[SpatialCluster]
    hotspots: List[Dict[str, Any]]

class SpatialOptimizer:
    """Optimiseur pour les requêtes et analyses spatiales"""
    
    def __init__(self):
        self.spatial_cache = {}
        self.cluster_cache_ttl = 3600  # 1 heure
        
    async def optimize_restaurant_query(self, filters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Optimise une requête de restaurants avec filtres géospatiaux
        
        Args:
            filters: Filtres de recherche (zone, rayon, etc.)
            
        Returns:
            Requête optimisée avec index spatiaux
        """
        
        optimized_query = filters.copy()
        
        # Optimisation basée sur la densité géographique
        if 'latitude' in filters and 'longitude' in filters:
            # Ajuster le rayon selon la densité locale
            density = await self._get_local_density(
                filters['latitude'], 
                filters['longitude']
            )
            
            if density > 100:  # Zone dense
                optimized_query['radius_km'] = min(filters.get('radius_km', 5), 2)
            elif density < 10:  # Zone peu dense
                optimized_query['radius_km'] = max(filters.get('radius_km', 5), 10)
        
        # Optimisation des filtres de risque
        if 'risk_category' in filters:
            # Pré-filtrer par zones à risque connues
            risk_zones = await self._get_risk_zones(filters['risk_category'])
            optimized_query['preferred_zones'] = risk_zones
        
        # Optimisation temporelle
        if 'date_from' in filters:
            # Utiliser les index temporels appropriés
            optimized_query['use_temporal_index'] = True
        
        logger.debug(f"Requête optimisée: {optimized_query}")
        return optimized_query
    
    async def cluster_restaurants(self, restaurants: List[Dict[str, Any]], 
                                max_clusters: int = 10) -> List[SpatialCluster]:
        """
        Groupe les restaurants en clusters géographiques
        
        Args:
            restaurants: Liste des restaurants avec coordonnées
            max_clusters: Nombre maximum de clusters
            
        Returns:
            Liste des clusters spatiaux
        """
        
        if len(restaurants) < 2:
            return []
        
        try:
            # Extraire les coordonnées
            coordinates = []
            for restaurant in restaurants:
                if restaurant.get('latitude') and restaurant.get('longitude'):
                    coordinates.append([
                        float(restaurant['latitude']),
                        float(restaurant['longitude'])
                    ])
            
            if len(coordinates) < 2:
                return []
            
            # Clustering simple basé sur la distance
            clusters = await self._simple_clustering(coordinates, restaurants, max_clusters)
            
            return clusters
            
        except Exception as e:
            logger.error(f"Erreur clustering spatial: {e}")
            return []
    
    async def _simple_clustering(self, coordinates: List[List[float]], 
                               restaurants: List[Dict[str, Any]], 
                               max_clusters: int) -> List[SpatialCluster]:
        """Clustering simple basé sur la distance"""
        
        import math
        
        # Convertir en numpy array pour faciliter les calculs
        coords_array = np.array(coordinates)
        
        # Clustering basé sur la distance (algorithme simple)
        clusters = []
        used_indices = set()
        
        for i, coord in enumerate(coords_array):
            if i in used_indices:
                continue
                
            # Créer un nouveau cluster
            cluster_restaurants = [restaurants[i]]
            cluster_coords = [coord]
            used_indices.add(i)
            
            # Trouver les restaurants proches
            for j, other_coord in enumerate(coords_array):
                if j in used_indices:
                    continue
                
                distance = self._calculate_distance(
                    coord[0], coord[1], 
                    other_coord[0], other_coord[1]
                )
                
                # Si proche (< 2km), ajouter au cluster
                if distance < 2.0:
                    cluster_restaurants.append(restaurants[j])
                    cluster_coords.append(other_coord)
                    used_indices.add(j)
            
            # Calculer les statistiques du cluster
            if len(cluster_restaurants) >= 2:  # Minimum 2 restaurants par cluster
                cluster_coords_array = np.array(cluster_coords)
                center_lat = float(np.mean(cluster_coords_array[:, 0]))
                center_lon = float(np.mean(cluster_coords_array[:, 1]))
                
                # Calculer le rayon du cluster
                max_distance = 0
                for cluster_coord in cluster_coords:
                    distance = self._calculate_distance(
                        center_lat, center_lon,
                        cluster_coord[0], cluster_coord[1]
                    )
                    max_distance = max(max_distance, distance)
                
                # Calculer le score de risque moyen
                risk_scores = []
                for restaurant in cluster_restaurants:
                    if restaurant.get('risk_score'):
                        risk_scores.append(float(restaurant['risk_score']))
                
                avg_risk = np.mean(risk_scores) if risk_scores else 0.5
                
                # Déterminer la catégorie de risque
                if avg_risk >= 0.7:
                    risk_category = "HIGH"
                elif avg_risk >= 0.4:
                    risk_category = "MEDIUM"
                else:
                    risk_category = "LOW"
                
                cluster = SpatialCluster(
                    center_lat=center_lat,
                    center_lon=center_lon,
                    radius_km=max_distance,
                    restaurant_count=len(cluster_restaurants),
                    avg_risk_score=avg_risk,
                    risk_category=risk_category,
                    restaurants=cluster_restaurants
                )
                
                clusters.append(cluster)
                
                if len(clusters) >= max_clusters:
                    break
        
        return clusters
    
    def _calculate_distance(self, lat1: float, lon1: float, 
                          lat2: float, lon2: float) -> float:
        """Calcule la distance entre deux points (formule haversine)"""
        import math
        
        R = 6371.0  # Rayon de la Terre en km
        
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        
        return R * c
    
    async def _get_local_density(self, latitude: float, longitude: float) -> float:
        """Calcule la densité locale de restaurants"""
        
        try:
            # Vérifier le cache Redis
            cache_key = f"density:{latitude:.4f}:{longitude:.4f}"
            
            if redis_cache.is_connected:
                cached_density = await redis_cache.redis_client.get(cache_key)
                if cached_density:
                    return float(cached_density)
            
            # Calculer la densité depuis la base de données
            if mapaq_postgres_adapter.is_initialized:
                async with mapaq_postgres_adapter.pg_pool.acquire() as conn:
                    # Compter les restaurants dans un rayon de 5km
                    count = await conn.fetchval("""
                        SELECT COUNT(*)
                        FROM mapaq_restaurants 
                        WHERE ST_DWithin(
                            ST_Point(longitude, latitude)::geography,
                            ST_Point($2, $1)::geography,
                            5000  -- 5km en mètres
                        );
                    """, latitude, longitude)
                    
                    density = count / (math.pi * 5 * 5)  # restaurants par km²
                    
                    # Mettre en cache pour 1 heure
                    if redis_cache.is_connected:
                        await redis_cache.redis_client.setex(cache_key, 3600, str(density))
                    
                    return density
            
            return 10.0  # Densité par défaut
            
        except Exception as e:
            logger.error(f"Erreur calcul densité locale: {e}")
            return 10.0
    
    async def _get_risk_zones(self, risk_category: str) -> List[Dict[str, Any]]:
        """Récupère les zones à risque pour une catégorie donnée"""
        
        try:
            cache_key = f"risk_zones:{risk_category}"
            
            # Vérifier le cache
            if redis_cache.is_connected:
                cached_zones = await redis_cache.redis_client.get(cache_key)
                if cached_zones:
                    return json.loads(cached_zones)
            
            # Calculer depuis la base de données
            if mapaq_postgres_adapter.is_initialized:
                async with mapaq_postgres_adapter.pg_pool.acquire() as conn:
                    zones = await conn.fetch("""
                        SELECT 
                            ST_X(ST_Centroid(ST_Collect(ST_Point(longitude, latitude)))) as center_lon,
                            ST_Y(ST_Centroid(ST_Collect(ST_Point(longitude, latitude)))) as center_lat,
                            COUNT(*) as restaurant_count,
                            AVG(risk_score) as avg_risk
                        FROM mapaq_predictions p
                        JOIN mapaq_restaurants r ON p.restaurant_id = r.id
                        WHERE p.categorie_risque = $1
                        AND p.created_at > NOW() - INTERVAL '30 days'
                        GROUP BY ST_SnapToGrid(ST_Point(longitude, latitude), 0.01)  -- Grille de ~1km
                        HAVING COUNT(*) >= 3
                        ORDER BY avg_risk DESC
                        LIMIT 20;
                    """, risk_category)
                    
                    risk_zones = [
                        {
                            'center_latitude': float(zone['center_lat']),
                            'center_longitude': float(zone['center_lon']),
                            'restaurant_count': zone['restaurant_count'],
                            'avg_risk_score': float(zone['avg_risk'])
                        }
                        for zone in zones
                    ]
                    
                    # Mettre en cache pour 2 heures
                    if redis_cache.is_connected:
                        await redis_cache.redis_client.setex(
                            cache_key, 7200, json.dumps(risk_zones)
                        )
                    
                    return risk_zones
            
            return []
            
        except Exception as e:
            logger.error(f"Erreur récupération zones à risque: {e}")
            return []
    
    async def generate_spatial_stats(self, zone: Optional[str] = None) -> SpatialStats:
        """Génère des statistiques spatiales pour une zone"""
        
        try:
            if mapaq_postgres_adapter.is_initialized:
                async with mapaq_postgres_adapter.pg_pool.acquire() as conn:
                    # Statistiques de base
                    base_query = """
                        SELECT 
                            COUNT(*) as total_restaurants,
                            AVG(risk_score) as avg_risk,
                            ST_Area(ST_ConvexHull(ST_Collect(ST_Point(longitude, latitude)))::geography) / 1000000 as coverage_km2
                        FROM mapaq_restaurants r
                        LEFT JOIN mapaq_predictions p ON r.id = p.restaurant_id
                    """
                    
                    if zone:
                        base_query += " WHERE r.zone = $1"
                        stats = await conn.fetchrow(base_query, zone)
                    else:
                        stats = await conn.fetchrow(base_query)
                    
                    total_restaurants = stats['total_restaurants'] or 0
                    coverage_km2 = float(stats['coverage_km2']) if stats['coverage_km2'] else 1.0
                    density = total_restaurants / coverage_km2 if coverage_km2 > 0 else 0
                    
                    # Récupérer les restaurants pour le clustering
                    restaurant_query = """
                        SELECT r.*, p.risk_score, p.categorie_risque
                        FROM mapaq_restaurants r
                        LEFT JOIN mapaq_predictions p ON r.id = p.restaurant_id
                        WHERE r.latitude IS NOT NULL AND r.longitude IS NOT NULL
                    """
                    
                    if zone:
                        restaurant_query += " AND r.zone = $1"
                        restaurants = await conn.fetch(restaurant_query, zone)
                    else:
                        restaurants += " LIMIT 1000"  # Limiter pour les performances
                        restaurants = await conn.fetch(restaurant_query)
                    
                    # Convertir en dictionnaires
                    restaurant_list = [dict(r) for r in restaurants]
                    
                    # Générer les clusters
                    clusters = await self.cluster_restaurants(restaurant_list, max_clusters=15)
                    
                    # Identifier les hotspots (zones à haut risque)
                    hotspots = [
                        {
                            'center_latitude': cluster.center_lat,
                            'center_longitude': cluster.center_lon,
                            'risk_score': cluster.avg_risk_score,
                            'restaurant_count': cluster.restaurant_count,
                            'radius_km': cluster.radius_km
                        }
                        for cluster in clusters
                        if cluster.avg_risk_score >= 0.6 and cluster.restaurant_count >= 3
                    ]
                    
                    return SpatialStats(
                        total_restaurants=total_restaurants,
                        geographic_coverage_km2=coverage_km2,
                        density_per_km2=density,
                        clusters=clusters,
                        hotspots=hotspots
                    )
            
            # Retour par défaut si pas de base de données
            return SpatialStats(
                total_restaurants=0,
                geographic_coverage_km2=0.0,
                density_per_km2=0.0,
                clusters=[],
                hotspots=[]
            )
            
        except Exception as e:
            logger.error(f"Erreur génération stats spatiales: {e}")
            return SpatialStats(
                total_restaurants=0,
                geographic_coverage_km2=0.0,
                density_per_km2=0.0,
                clusters=[],
                hotspots=[]
            )
    
    async def find_optimal_inspection_route(self, restaurants: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Trouve l'itinéraire optimal pour inspecter plusieurs restaurants
        (Problème du voyageur de commerce simplifié)
        """
        
        if len(restaurants) <= 2:
            return restaurants
        
        try:
            # Algorithme glouton simple pour l'optimisation d'itinéraire
            optimized_route = []
            remaining_restaurants = restaurants.copy()
            
            # Commencer par le restaurant le plus au nord-ouest
            current = min(remaining_restaurants, 
                         key=lambda r: (r.get('latitude', 0) + r.get('longitude', 0)))
            optimized_route.append(current)
            remaining_restaurants.remove(current)
            
            # Ajouter le restaurant le plus proche à chaque étape
            while remaining_restaurants:
                current_lat = current.get('latitude', 0)
                current_lon = current.get('longitude', 0)
                
                nearest = min(remaining_restaurants, 
                            key=lambda r: self._calculate_distance(
                                current_lat, current_lon,
                                r.get('latitude', 0), r.get('longitude', 0)
                            ))
                
                optimized_route.append(nearest)
                remaining_restaurants.remove(nearest)
                current = nearest
            
            # Calculer la distance totale
            total_distance = 0
            for i in range(len(optimized_route) - 1):
                r1, r2 = optimized_route[i], optimized_route[i + 1]
                total_distance += self._calculate_distance(
                    r1.get('latitude', 0), r1.get('longitude', 0),
                    r2.get('latitude', 0), r2.get('longitude', 0)
                )
            
            logger.info(f"Itinéraire optimisé: {len(optimized_route)} restaurants, {total_distance:.2f}km")
            
            return optimized_route
            
        except Exception as e:
            logger.error(f"Erreur optimisation itinéraire: {e}")
            return restaurants
    
    async def get_spatial_cache_stats(self) -> Dict[str, Any]:
        """Récupère les statistiques du cache spatial"""
        
        try:
            stats = {
                "cache_entries": len(self.spatial_cache),
                "cache_ttl_seconds": self.cluster_cache_ttl,
                "last_updated": datetime.now().isoformat()
            }
            
            # Stats Redis si disponible
            if redis_cache.is_connected:
                redis_stats = await redis_cache.get_cache_stats()
                spatial_keys = 0
                
                # Compter les clés spatiales
                async for key in redis_cache.redis_client.scan_iter(match="density:*"):
                    spatial_keys += 1
                async for key in redis_cache.redis_client.scan_iter(match="risk_zones:*"):
                    spatial_keys += 1
                
                stats["redis_spatial_keys"] = spatial_keys
                stats["redis_connected"] = True
            else:
                stats["redis_connected"] = False
            
            return stats
            
        except Exception as e:
            logger.error(f"Erreur stats cache spatial: {e}")
            return {"error": str(e)}

# Instance globale
spatial_optimizer = SpatialOptimizer()
