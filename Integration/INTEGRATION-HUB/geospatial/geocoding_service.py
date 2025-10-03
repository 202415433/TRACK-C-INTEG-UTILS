"""
Service de géocodage pour Track B - MAPAQ
Géocodage d'adresses avec cache et optimisations spatiales
"""

import asyncio
import aiohttp
import hashlib
import logging
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
import json

from config import settings
from logging_config import get_logger
from database.mapaq_postgres_adapter import mapaq_postgres_adapter
from cache.redis_cache import redis_cache

logger = get_logger(__name__)

@dataclass
class GeocodingResult:
    """Résultat de géocodage"""
    address: str
    latitude: float
    longitude: float
    confidence: float
    service: str
    normalized_address: Optional[str] = None
    components: Optional[Dict[str, str]] = None

class GeocodingService:
    """Service de géocodage avec cache et fallback"""
    
    def __init__(self):
        self.session = None
        self.geocoding_providers = {
            'nominatim': self._geocode_nominatim,
            'mapbox': self._geocode_mapbox,
            'google': self._geocode_google
        }
        self.default_provider = 'nominatim'  # Provider gratuit par défaut
        
    async def initialize(self):
        """Initialise le service de géocodage"""
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=10),
            headers={'User-Agent': 'INTEGRATION-HUB-MAPAQ/1.0'}
        )
        logger.info("Service de géocodage initialisé")
    
    async def geocode_address(self, address: str, provider: Optional[str] = None,
                            use_cache: bool = True) -> Optional[GeocodingResult]:
        """
        Géocode une adresse avec cache et fallback
        
        Args:
            address: Adresse à géocoder
            provider: Provider de géocodage à utiliser
            use_cache: Utiliser le cache si disponible
            
        Returns:
            Résultat de géocodage ou None si échec
        """
        
        if not address or len(address.strip()) < 5:
            return None
        
        address = address.strip()
        
        # Vérifier le cache en premier
        if use_cache:
            cached_result = await self._get_cached_geocoding(address)
            if cached_result:
                logger.debug(f"Géocodage trouvé en cache: {address}")
                return cached_result
        
        # Déterminer le provider à utiliser
        provider = provider or self._select_best_provider(address)
        
        try:
            # Essayer le géocodage avec le provider principal
            result = await self._geocode_with_provider(address, provider)
            
            if not result:
                # Fallback vers d'autres providers
                for fallback_provider in self.geocoding_providers.keys():
                    if fallback_provider != provider:
                        logger.info(f"Fallback géocodage: {fallback_provider} pour {address}")
                        result = await self._geocode_with_provider(address, fallback_provider)
                        if result:
                            break
            
            # Sauvegarder en cache si succès
            if result and use_cache:
                await self._cache_geocoding_result(result)
            
            return result
            
        except Exception as e:
            logger.error(f"Erreur géocodage {address}: {e}")
            return None
    
    async def batch_geocode(self, addresses: List[str], 
                          max_concurrent: int = 5) -> Dict[str, Optional[GeocodingResult]]:
        """
        Géocode plusieurs adresses en parallèle
        
        Args:
            addresses: Liste des adresses à géocoder
            max_concurrent: Nombre maximum de requêtes simultanées
            
        Returns:
            Dictionnaire {adresse: résultat}
        """
        
        # Limiter la concurrence pour éviter les rate limits
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def geocode_single(address: str) -> Tuple[str, Optional[GeocodingResult]]:
            async with semaphore:
                result = await self.geocode_address(address)
                # Petite pause pour respecter les rate limits
                await asyncio.sleep(0.1)
                return address, result
        
        # Exécuter en parallèle
        tasks = [geocode_single(addr) for addr in addresses]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Construire le dictionnaire de résultats
        geocoding_results = {}
        for result in results:
            if isinstance(result, tuple):
                address, geocoding_result = result
                geocoding_results[address] = geocoding_result
            else:
                logger.error(f"Erreur batch géocodage: {result}")
        
        return geocoding_results
    
    def _select_best_provider(self, address: str) -> str:
        """Sélectionne le meilleur provider selon l'adresse"""
        
        # Logique simple de sélection
        address_lower = address.lower()
        
        # Pour les adresses canadiennes, préférer Nominatim
        if any(keyword in address_lower for keyword in ['canada', 'québec', 'quebec', 'montreal', 'qc']):
            return 'nominatim'
        
        # Pour les autres, utiliser le provider par défaut
        return self.default_provider
    
    async def _geocode_with_provider(self, address: str, provider: str) -> Optional[GeocodingResult]:
        """Géocode avec un provider spécifique"""
        
        if provider not in self.geocoding_providers:
            logger.warning(f"Provider inconnu: {provider}")
            return None
        
        try:
            geocoding_func = self.geocoding_providers[provider]
            return await geocoding_func(address)
            
        except Exception as e:
            logger.error(f"Erreur géocodage {provider}: {e}")
            return None
    
    async def _geocode_nominatim(self, address: str) -> Optional[GeocodingResult]:
        """Géocodage avec Nominatim (OpenStreetMap)"""
        
        if not self.session:
            await self.initialize()
        
        url = "https://nominatim.openstreetmap.org/search"
        params = {
            'q': address,
            'format': 'json',
            'limit': 1,
            'addressdetails': 1,
            'countrycodes': 'ca'  # Limiter au Canada
        }
        
        try:
            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    if data and len(data) > 0:
                        result = data[0]
                        
                        return GeocodingResult(
                            address=address,
                            latitude=float(result['lat']),
                            longitude=float(result['lon']),
                            confidence=float(result.get('importance', 0.5)),
                            service='nominatim',
                            normalized_address=result.get('display_name'),
                            components=result.get('address', {})
                        )
                
        except Exception as e:
            logger.error(f"Erreur Nominatim: {e}")
        
        return None
    
    async def _geocode_mapbox(self, address: str) -> Optional[GeocodingResult]:
        """Géocodage avec Mapbox (nécessite API key)"""
        
        mapbox_token = getattr(settings, 'MAPBOX_ACCESS_TOKEN', None)
        if not mapbox_token:
            logger.warning("Token Mapbox non configuré")
            return None
        
        if not self.session:
            await self.initialize()
        
        url = f"https://api.mapbox.com/geocoding/v5/mapbox.places/{address}.json"
        params = {
            'access_token': mapbox_token,
            'country': 'ca',
            'limit': 1
        }
        
        try:
            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    features = data.get('features', [])
                    if features:
                        feature = features[0]
                        coordinates = feature['geometry']['coordinates']
                        
                        return GeocodingResult(
                            address=address,
                            latitude=coordinates[1],
                            longitude=coordinates[0],
                            confidence=feature.get('relevance', 0.5),
                            service='mapbox',
                            normalized_address=feature.get('place_name'),
                            components=feature.get('properties', {})
                        )
                
        except Exception as e:
            logger.error(f"Erreur Mapbox: {e}")
        
        return None
    
    async def _geocode_google(self, address: str) -> Optional[GeocodingResult]:
        """Géocodage avec Google Maps (nécessite API key)"""
        
        google_key = getattr(settings, 'GOOGLE_MAPS_API_KEY', None)
        if not google_key:
            logger.warning("Clé Google Maps non configurée")
            return None
        
        if not self.session:
            await self.initialize()
        
        url = "https://maps.googleapis.com/maps/api/geocode/json"
        params = {
            'address': address,
            'key': google_key,
            'region': 'ca'
        }
        
        try:
            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    results = data.get('results', [])
                    if results:
                        result = results[0]
                        location = result['geometry']['location']
                        
                        return GeocodingResult(
                            address=address,
                            latitude=location['lat'],
                            longitude=location['lng'],
                            confidence=1.0,  # Google a généralement une bonne précision
                            service='google',
                            normalized_address=result.get('formatted_address'),
                            components={
                                comp['types'][0]: comp['long_name'] 
                                for comp in result.get('address_components', [])
                            }
                        )
                
        except Exception as e:
            logger.error(f"Erreur Google Maps: {e}")
        
        return None
    
    async def _get_cached_geocoding(self, address: str) -> Optional[GeocodingResult]:
        """Récupère un géocodage depuis le cache"""
        
        try:
            # Vérifier d'abord Redis
            if redis_cache.is_connected:
                cache_key = f"geocoding:{hashlib.md5(address.encode()).hexdigest()}"
                cached_data = await redis_cache.redis_client.get(cache_key)
                
                if cached_data:
                    data = json.loads(cached_data)
                    return GeocodingResult(**data)
            
            # Puis PostgreSQL
            cached_data = await mapaq_postgres_adapter.get_cached_geocoding(address)
            if cached_data:
                return GeocodingResult(
                    address=address,
                    latitude=cached_data['latitude'],
                    longitude=cached_data['longitude'],
                    confidence=cached_data['confidence_score'],
                    service=cached_data['geocoding_service']
                )
            
        except Exception as e:
            logger.error(f"Erreur lecture cache géocodage: {e}")
        
        return None
    
    async def _cache_geocoding_result(self, result: GeocodingResult):
        """Met en cache un résultat de géocodage"""
        
        try:
            # Sauvegarder dans Redis (cache rapide)
            if redis_cache.is_connected:
                cache_key = f"geocoding:{hashlib.md5(result.address.encode()).hexdigest()}"
                cache_data = {
                    'address': result.address,
                    'latitude': result.latitude,
                    'longitude': result.longitude,
                    'confidence': result.confidence,
                    'service': result.service,
                    'normalized_address': result.normalized_address
                }
                
                await redis_cache.redis_client.setex(
                    cache_key, 
                    7200,  # 2 heures
                    json.dumps(cache_data)
                )
            
            # Sauvegarder dans PostgreSQL (cache persistant)
            await mapaq_postgres_adapter.save_geocoding_result(
                result.address,
                result.latitude,
                result.longitude,
                result.service,
                result.confidence
            )
            
        except Exception as e:
            logger.error(f"Erreur sauvegarde cache géocodage: {e}")
    
    async def reverse_geocode(self, latitude: float, longitude: float) -> Optional[str]:
        """Géocodage inverse : coordonnées vers adresse"""
        
        if not self.session:
            await self.initialize()
        
        # Utiliser Nominatim pour le géocodage inverse
        url = "https://nominatim.openstreetmap.org/reverse"
        params = {
            'lat': latitude,
            'lon': longitude,
            'format': 'json',
            'addressdetails': 1
        }
        
        try:
            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get('display_name')
                    
        except Exception as e:
            logger.error(f"Erreur géocodage inverse: {e}")
        
        return None
    
    def calculate_distance(self, lat1: float, lon1: float, 
                         lat2: float, lon2: float) -> float:
        """
        Calcule la distance entre deux points en kilomètres (formule haversine)
        """
        import math
        
        # Rayon de la Terre en km
        R = 6371.0
        
        # Convertir en radians
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        # Différences
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        # Formule haversine
        a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        
        return R * c
    
    async def get_geocoding_stats(self) -> Dict[str, Any]:
        """Récupère les statistiques de géocodage"""
        
        try:
            # Stats depuis PostgreSQL
            if mapaq_postgres_adapter.is_initialized:
                async with mapaq_postgres_adapter.pg_pool.acquire() as conn:
                    stats = await conn.fetchrow("""
                        SELECT 
                            COUNT(*) as total_geocoded,
                            COUNT(DISTINCT geocoding_service) as services_used,
                            AVG(confidence_score) as avg_confidence,
                            AVG(use_count) as avg_usage,
                            MAX(last_used_at) as last_geocoding
                        FROM mapaq_geocoding_cache;
                    """)
                    
                    service_stats = await conn.fetch("""
                        SELECT geocoding_service, COUNT(*) as count
                        FROM mapaq_geocoding_cache
                        GROUP BY geocoding_service;
                    """)
                    
                    return {
                        "total_addresses_geocoded": stats['total_geocoded'] if stats else 0,
                        "services_used": stats['services_used'] if stats else 0,
                        "average_confidence": float(stats['avg_confidence']) if stats and stats['avg_confidence'] else 0,
                        "average_usage_count": float(stats['avg_usage']) if stats and stats['avg_usage'] else 0,
                        "last_geocoding": stats['last_geocoding'].isoformat() if stats and stats['last_geocoding'] else None,
                        "service_distribution": {row['geocoding_service']: row['count'] for row in service_stats},
                        "cache_hit_rate": "N/A - Calculé en temps réel"
                    }
            
            return {"error": "PostgreSQL non initialisé"}
            
        except Exception as e:
            logger.error(f"Erreur stats géocodage: {e}")
            return {"error": str(e)}
    
    async def cleanup_old_cache(self, days: int = 90) -> int:
        """Nettoie les anciens géocodages"""
        
        try:
            deleted_count = await mapaq_postgres_adapter.cleanup_old_geocoding_cache(days)
            logger.info(f"Nettoyage géocodage: {deleted_count} entrées supprimées")
            return deleted_count
            
        except Exception as e:
            logger.error(f"Erreur nettoyage cache géocodage: {e}")
            return 0
    
    async def close(self):
        """Ferme les connexions"""
        if self.session:
            await self.session.close()
            logger.info("Service de géocodage fermé")

# Instance globale
geocoding_service = GeocodingService()
