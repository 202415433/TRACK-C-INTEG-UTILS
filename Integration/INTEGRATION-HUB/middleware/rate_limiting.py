"""
Middleware de rate limiting pour INTEGRATION-HUB
Limitation du taux de requêtes par IP avec Redis backend
"""

import time
import redis
import json
from typing import Dict, Optional
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from datetime import datetime, timedelta
import logging

from config import settings

logger = logging.getLogger(__name__)

class RateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware de limitation du taux de requêtes"""
    
    def __init__(
        self,
        app,
        requests_per_window: int = None,
        window_seconds: int = None,
        burst_requests: int = None,
        redis_client: Optional[redis.Redis] = None
    ):
        super().__init__(app)
        
        # Configuration depuis settings ou paramètres
        self.requests_per_window = requests_per_window or settings.RATE_LIMIT_REQUESTS
        self.window_seconds = window_seconds or settings.RATE_LIMIT_WINDOW
        self.burst_requests = burst_requests or settings.RATE_LIMIT_BURST
        
        # Client Redis pour stockage distribué
        self.redis_client = redis_client
        if not self.redis_client:
            try:
                self.redis_client = redis.from_url(
                    settings.REDIS_URL,
                    decode_responses=True,
                    socket_timeout=1,
                    socket_connect_timeout=1
                )
                # Test de connexion
                self.redis_client.ping()
                self.use_redis = True
                logger.info("Rate limiting avec Redis activé")
            except Exception as e:
                logger.warning(f"Redis non disponible, utilisation mémoire locale: {e}")
                self.use_redis = False
                self.local_storage = {}
        
        # Endpoints exemptés
        self.exempt_paths = {
            "/health",
            "/",
            "/docs",
            "/redoc",
            "/openapi.json",
            "/favicon.ico"
        }
        
        logger.info(
            f"Rate limiting configuré: {self.requests_per_window} req/{self.window_seconds}s, "
            f"burst: {self.burst_requests}"
        )
    
    async def dispatch(self, request: Request, call_next):
        """Traite la requête avec rate limiting"""
        
        # Vérifier si l'endpoint est exempté
        if request.url.path in self.exempt_paths:
            return await call_next(request)
        
        # Récupérer l'IP client
        client_ip = self._get_client_ip(request)
        
        # Vérifier les limites
        is_limited, retry_after, current_count = await self._check_rate_limit(client_ip)
        
        if is_limited:
            return await self._create_rate_limit_response(
                client_ip, retry_after, current_count
            )
        
        # Enregistrer la requête
        await self._record_request(client_ip)
        
        # Traiter la requête
        response = await call_next(request)
        
        # Ajouter headers de rate limiting
        self._add_rate_limit_headers(response, client_ip, current_count)
        
        return response
    
    def _get_client_ip(self, request: Request) -> str:
        """Extrait l'IP du client"""
        # Vérifier les headers de proxy
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        # IP directe
        if hasattr(request, "client") and request.client:
            return request.client.host
        
        return "unknown"
    
    async def _check_rate_limit(self, client_ip: str) -> tuple[bool, int, int]:
        """Vérifie si le client dépasse les limites"""
        
        if self.use_redis:
            return await self._check_rate_limit_redis(client_ip)
        else:
            return await self._check_rate_limit_memory(client_ip)
    
    async def _check_rate_limit_redis(self, client_ip: str) -> tuple[bool, int, int]:
        """Vérification avec Redis"""
        try:
            current_time = int(time.time())
            window_start = current_time - self.window_seconds
            
            # Clés Redis
            requests_key = f"rate_limit:requests:{client_ip}"
            burst_key = f"rate_limit:burst:{client_ip}"
            
            # Pipeline Redis pour atomicité
            pipe = self.redis_client.pipeline()
            
            # Nettoyer les anciennes requêtes
            pipe.zremrangebyscore(requests_key, 0, window_start)
            pipe.zremrangebyscore(burst_key, 0, current_time - 10)  # Burst sur 10s
            
            # Compter les requêtes actuelles
            pipe.zcard(requests_key)
            pipe.zcard(burst_key)
            
            # Exécuter le pipeline
            results = pipe.execute()
            current_requests = results[2]
            current_burst = results[3]
            
            # Vérifier les limites
            if current_burst >= self.burst_requests:
                return True, 10, current_requests  # Retry après 10s pour burst
            
            if current_requests >= self.requests_per_window:
                # Calculer le temps d'attente
                oldest_request = self.redis_client.zrange(requests_key, 0, 0, withscores=True)
                if oldest_request:
                    retry_after = int(oldest_request[0][1] + self.window_seconds - current_time) + 1
                else:
                    retry_after = self.window_seconds
                return True, retry_after, current_requests
            
            return False, 0, current_requests
            
        except Exception as e:
            logger.error(f"Erreur Redis rate limiting: {e}")
            # Fallback: autoriser la requête en cas d'erreur Redis
            return False, 0, 0
    
    async def _check_rate_limit_memory(self, client_ip: str) -> tuple[bool, int, int]:
        """Vérification avec stockage mémoire local"""
        current_time = time.time()
        
        # Initialiser si nécessaire
        if client_ip not in self.local_storage:
            self.local_storage[client_ip] = {
                "requests": [],
                "burst": []
            }
        
        client_data = self.local_storage[client_ip]
        
        # Nettoyer les anciennes requêtes
        window_start = current_time - self.window_seconds
        client_data["requests"] = [
            req_time for req_time in client_data["requests"] 
            if req_time > window_start
        ]
        
        burst_start = current_time - 10  # Burst sur 10s
        client_data["burst"] = [
            req_time for req_time in client_data["burst"] 
            if req_time > burst_start
        ]
        
        # Vérifier les limites
        if len(client_data["burst"]) >= self.burst_requests:
            return True, 10, len(client_data["requests"])
        
        if len(client_data["requests"]) >= self.requests_per_window:
            oldest_request = min(client_data["requests"])
            retry_after = int(oldest_request + self.window_seconds - current_time) + 1
            return True, retry_after, len(client_data["requests"])
        
        return False, 0, len(client_data["requests"])
    
    async def _record_request(self, client_ip: str):
        """Enregistre une nouvelle requête"""
        
        if self.use_redis:
            await self._record_request_redis(client_ip)
        else:
            await self._record_request_memory(client_ip)
    
    async def _record_request_redis(self, client_ip: str):
        """Enregistrement avec Redis"""
        try:
            current_time = time.time()
            
            # Clés Redis
            requests_key = f"rate_limit:requests:{client_ip}"
            burst_key = f"rate_limit:burst:{client_ip}"
            
            # Pipeline Redis
            pipe = self.redis_client.pipeline()
            
            # Ajouter la requête
            pipe.zadd(requests_key, {str(current_time): current_time})
            pipe.zadd(burst_key, {str(current_time): current_time})
            
            # Définir l'expiration
            pipe.expire(requests_key, self.window_seconds + 60)
            pipe.expire(burst_key, 60)
            
            pipe.execute()
            
        except Exception as e:
            logger.error(f"Erreur enregistrement Redis: {e}")
    
    async def _record_request_memory(self, client_ip: str):
        """Enregistrement en mémoire locale"""
        current_time = time.time()
        
        if client_ip not in self.local_storage:
            self.local_storage[client_ip] = {
                "requests": [],
                "burst": []
            }
        
        self.local_storage[client_ip]["requests"].append(current_time)
        self.local_storage[client_ip]["burst"].append(current_time)
    
    async def _create_rate_limit_response(
        self, 
        client_ip: str, 
        retry_after: int, 
        current_count: int
    ) -> JSONResponse:
        """Crée la réponse de rate limit dépassé"""
        
        # Log de sécurité
        from logging_config import log_security_event
        log_security_event(
            event_type="RATE_LIMIT_EXCEEDED",
            description=f"Rate limit dépassé: {current_count} requêtes",
            ip_address=client_ip,
            severity="WARNING"
        )
        
        return JSONResponse(
            status_code=429,
            content={
                "error": "Rate limit exceeded",
                "message": f"Trop de requêtes. Réessayez dans {retry_after} secondes.",
                "retry_after": retry_after,
                "current_requests": current_count,
                "limit": self.requests_per_window,
                "window_seconds": self.window_seconds,
                "timestamp": datetime.now().isoformat()
            },
            headers={
                "Retry-After": str(retry_after),
                "X-RateLimit-Limit": str(self.requests_per_window),
                "X-RateLimit-Remaining": "0",
                "X-RateLimit-Reset": str(int(time.time()) + retry_after),
                "X-RateLimit-Window": str(self.window_seconds)
            }
        )
    
    def _add_rate_limit_headers(self, response, client_ip: str, current_count: int):
        """Ajoute les headers de rate limiting à la réponse"""
        
        remaining = max(0, self.requests_per_window - current_count)
        reset_time = int(time.time()) + self.window_seconds
        
        response.headers["X-RateLimit-Limit"] = str(self.requests_per_window)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        response.headers["X-RateLimit-Reset"] = str(reset_time)
        response.headers["X-RateLimit-Window"] = str(self.window_seconds)
    
    async def get_client_stats(self, client_ip: str) -> Dict:
        """Récupère les statistiques d'un client (pour monitoring)"""
        
        if self.use_redis:
            try:
                current_time = int(time.time())
                requests_key = f"rate_limit:requests:{client_ip}"
                burst_key = f"rate_limit:burst:{client_ip}"
                
                requests_count = self.redis_client.zcard(requests_key)
                burst_count = self.redis_client.zcard(burst_key)
                
                return {
                    "client_ip": client_ip,
                    "requests_in_window": requests_count,
                    "burst_requests": burst_count,
                    "limit": self.requests_per_window,
                    "burst_limit": self.burst_requests,
                    "remaining": max(0, self.requests_per_window - requests_count),
                    "window_seconds": self.window_seconds
                }
            except Exception as e:
                logger.error(f"Erreur stats Redis: {e}")
                return {"error": str(e)}
        
        else:
            if client_ip in self.local_storage:
                client_data = self.local_storage[client_ip]
                requests_count = len(client_data["requests"])
                burst_count = len(client_data["burst"])
                
                return {
                    "client_ip": client_ip,
                    "requests_in_window": requests_count,
                    "burst_requests": burst_count,
                    "limit": self.requests_per_window,
                    "burst_limit": self.burst_requests,
                    "remaining": max(0, self.requests_per_window - requests_count),
                    "window_seconds": self.window_seconds
                }
            
            return {
                "client_ip": client_ip,
                "requests_in_window": 0,
                "burst_requests": 0,
                "limit": self.requests_per_window,
                "burst_limit": self.burst_requests,
                "remaining": self.requests_per_window,
                "window_seconds": self.window_seconds
            }
