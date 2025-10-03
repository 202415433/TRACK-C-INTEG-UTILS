"""
Cache Redis pour optimisation des performances
Mise en cache des calculs fréquents et des résultats de simulation
"""

import redis
import json
import hashlib
import asyncio
import logging
from typing import Any, Optional, Dict, List
from datetime import datetime, timedelta
from dataclasses import asdict

from config import settings
from logging_config import get_logger

logger = get_logger(__name__)

class RedisCache:
    """Gestionnaire de cache Redis pour l'INTEGRATION-HUB"""
    
    def __init__(self):
        self.redis_client = None
        self.is_connected = False
        self.default_ttl = 3600  # 1 heure par défaut
        
    async def initialize(self):
        """Initialise la connexion Redis"""
        try:
            # Configuration Redis
            redis_url = getattr(settings, 'REDIS_URL', 'redis://localhost:6379/0')
            
            # Créer le client Redis
            self.redis_client = redis.from_url(
                redis_url,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=5,
                retry_on_timeout=True,
                health_check_interval=30
            )
            
            # Tester la connexion
            await asyncio.to_thread(self.redis_client.ping)
            self.is_connected = True
            
            logger.info("Cache Redis initialisé avec succès")
            
        except Exception as e:
            logger.warning(f"Redis non disponible, mode sans cache: {e}")
            self.is_connected = False
            self.redis_client = None
    
    def _generate_cache_key(self, prefix: str, data: Dict[str, Any]) -> str:
        """Génère une clé de cache unique basée sur les données"""
        # Créer un hash des données pour une clé unique
        data_str = json.dumps(data, sort_keys=True)
        data_hash = hashlib.md5(data_str.encode()).hexdigest()[:12]
        return f"{prefix}:{data_hash}"
    
    async def get_simulation_cache(self, simulation_params: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Récupère une simulation depuis le cache"""
        if not self.is_connected:
            return None
        
        try:
            cache_key = self._generate_cache_key("face_simulation", simulation_params)
            
            cached_data = await asyncio.to_thread(
                self.redis_client.get, cache_key
            )
            
            if cached_data:
                result = json.loads(cached_data)
                logger.info(f"Simulation trouvée en cache: {cache_key}")
                return result
            
            return None
            
        except Exception as e:
            logger.error(f"Erreur lecture cache simulation: {e}")
            return None
    
    async def set_simulation_cache(self, simulation_params: Dict[str, Any], 
                                 result: Dict[str, Any], ttl: int = None) -> bool:
        """Met en cache une simulation"""
        if not self.is_connected:
            return False
        
        try:
            cache_key = self._generate_cache_key("face_simulation", simulation_params)
            cache_ttl = ttl or self.default_ttl
            
            # Ajouter des métadonnées de cache
            cached_result = {
                **result,
                "cache_metadata": {
                    "cached_at": datetime.now().isoformat(),
                    "ttl": cache_ttl,
                    "cache_key": cache_key
                }
            }
            
            await asyncio.to_thread(
                self.redis_client.setex,
                cache_key,
                cache_ttl,
                json.dumps(cached_result)
            )
            
            logger.info(f"Simulation mise en cache: {cache_key} (TTL: {cache_ttl}s)")
            return True
            
        except Exception as e:
            logger.error(f"Erreur écriture cache simulation: {e}")
            return False
    
    async def get_cost_factors_cache(self, theme: str, revenue_size: str) -> Optional[Dict[str, float]]:
        """Récupère les facteurs de coût depuis le cache"""
        if not self.is_connected:
            return None
        
        try:
            cache_key = f"cost_factors:{theme}:{revenue_size}"
            
            cached_data = await asyncio.to_thread(
                self.redis_client.get, cache_key
            )
            
            if cached_data:
                return json.loads(cached_data)
            
            return None
            
        except Exception as e:
            logger.error(f"Erreur lecture cache facteurs: {e}")
            return None
    
    async def set_cost_factors_cache(self, theme: str, revenue_size: str, 
                                   factors: Dict[str, float], ttl: int = 7200) -> bool:
        """Met en cache les facteurs de coût"""
        if not self.is_connected:
            return False
        
        try:
            cache_key = f"cost_factors:{theme}:{revenue_size}"
            
            await asyncio.to_thread(
                self.redis_client.setex,
                cache_key,
                ttl,
                json.dumps(factors)
            )
            
            logger.debug(f"Facteurs de coût mis en cache: {cache_key}")
            return True
            
        except Exception as e:
            logger.error(f"Erreur écriture cache facteurs: {e}")
            return False
    
    async def get_scenarios_cache(self, comparison_name: Optional[str] = None) -> Optional[List[Dict[str, Any]]]:
        """Récupère les scénarios depuis le cache"""
        if not self.is_connected:
            return None
        
        try:
            cache_key = f"face_scenarios:{comparison_name or 'all'}"
            
            cached_data = await asyncio.to_thread(
                self.redis_client.get, cache_key
            )
            
            if cached_data:
                return json.loads(cached_data)
            
            return None
            
        except Exception as e:
            logger.error(f"Erreur lecture cache scénarios: {e}")
            return None
    
    async def set_scenarios_cache(self, scenarios: List[Dict[str, Any]], 
                                comparison_name: Optional[str] = None, ttl: int = 1800) -> bool:
        """Met en cache les scénarios"""
        if not self.is_connected:
            return False
        
        try:
            cache_key = f"face_scenarios:{comparison_name or 'all'}"
            
            await asyncio.to_thread(
                self.redis_client.setex,
                cache_key,
                ttl,
                json.dumps(scenarios)
            )
            
            logger.debug(f"Scénarios mis en cache: {cache_key}")
            return True
            
        except Exception as e:
            logger.error(f"Erreur écriture cache scénarios: {e}")
            return False
    
    async def invalidate_simulation_cache(self, simulation_params: Dict[str, Any]) -> bool:
        """Invalide le cache d'une simulation spécifique"""
        if not self.is_connected:
            return False
        
        try:
            cache_key = self._generate_cache_key("face_simulation", simulation_params)
            
            result = await asyncio.to_thread(
                self.redis_client.delete, cache_key
            )
            
            if result:
                logger.info(f"Cache invalidé: {cache_key}")
            
            return bool(result)
            
        except Exception as e:
            logger.error(f"Erreur invalidation cache: {e}")
            return False
    
    async def invalidate_all_face_cache(self) -> int:
        """Invalide tout le cache FACE"""
        if not self.is_connected:
            return 0
        
        try:
            # Trouver toutes les clés FACE
            patterns = ["face_simulation:*", "cost_factors:*", "face_scenarios:*"]
            deleted_count = 0
            
            for pattern in patterns:
                keys = await asyncio.to_thread(
                    self.redis_client.keys, pattern
                )
                
                if keys:
                    deleted = await asyncio.to_thread(
                        self.redis_client.delete, *keys
                    )
                    deleted_count += deleted
            
            logger.info(f"Cache FACE invalidé: {deleted_count} clés supprimées")
            return deleted_count
            
        except Exception as e:
            logger.error(f"Erreur invalidation cache global: {e}")
            return 0
    
    async def get_cache_stats(self) -> Dict[str, Any]:
        """Récupère les statistiques du cache"""
        if not self.is_connected:
            return {"status": "disconnected", "redis_available": False}
        
        try:
            info = await asyncio.to_thread(self.redis_client.info)
            
            # Compter les clés FACE
            face_keys = await asyncio.to_thread(
                self.redis_client.keys, "face_*"
            )
            
            cost_factor_keys = await asyncio.to_thread(
                self.redis_client.keys, "cost_factors:*"
            )
            
            return {
                "status": "connected",
                "redis_available": True,
                "redis_version": info.get("redis_version"),
                "used_memory": info.get("used_memory_human"),
                "connected_clients": info.get("connected_clients"),
                "total_keys": info.get("db0", {}).get("keys", 0),
                "face_cache_keys": len(face_keys),
                "cost_factor_keys": len(cost_factor_keys),
                "uptime_seconds": info.get("uptime_in_seconds")
            }
            
        except Exception as e:
            logger.error(f"Erreur récupération stats cache: {e}")
            return {"status": "error", "error": str(e)}
    
    async def health_check(self) -> bool:
        """Vérifie la santé de la connexion Redis"""
        if not self.redis_client:
            return False
        
        try:
            await asyncio.to_thread(self.redis_client.ping)
            self.is_connected = True
            return True
            
        except Exception as e:
            logger.warning(f"Health check Redis échoué: {e}")
            self.is_connected = False
            return False
    
    async def close(self):
        """Ferme la connexion Redis"""
        if self.redis_client:
            try:
                await asyncio.to_thread(self.redis_client.close)
                logger.info("Connexion Redis fermée")
            except Exception as e:
                logger.error(f"Erreur fermeture Redis: {e}")
        
        self.is_connected = False

# Instance globale du cache
redis_cache = RedisCache()

# Décorateur pour mise en cache automatique
def cache_simulation(ttl: int = 3600):
    """Décorateur pour mettre en cache les simulations"""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            # Extraire les paramètres de simulation
            if len(args) > 1 and isinstance(args[1], dict):
                simulation_params = args[1]
            elif 'simulation_data' in kwargs:
                simulation_params = kwargs['simulation_data']
            else:
                # Pas de paramètres de simulation, exécuter sans cache
                return await func(*args, **kwargs)
            
            # Vérifier le cache
            cached_result = await redis_cache.get_simulation_cache(simulation_params)
            if cached_result:
                return cached_result
            
            # Exécuter la fonction
            result = await func(*args, **kwargs)
            
            # Mettre en cache le résultat
            if result and isinstance(result, dict):
                await redis_cache.set_simulation_cache(simulation_params, result, ttl)
            
            return result
        
        return wrapper
    return decorator
