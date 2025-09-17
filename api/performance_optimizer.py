"""
Optimiseur de performance pour Track-C Integration
Compression, minification et optimisation des requêtes
"""

import gzip
import json
import time
import asyncio
from typing import Dict, Any, List, Optional, Callable
from functools import wraps
from datetime import datetime, timedelta
import hashlib
import threading
from pathlib import Path

from .cache_manager import global_cache, cache_result


class QueryOptimizer:
    """Optimiseur de requêtes avec mise en cache intelligente"""
    
    def __init__(self):
        self.query_stats = {}
        self.slow_queries = []
        self._lock = threading.RLock()
    
    def track_query(self, query_name: str, execution_time: float, params: Dict = None):
        """Suit les performances des requêtes"""
        with self._lock:
            if query_name not in self.query_stats:
                self.query_stats[query_name] = {
                    'count': 0,
                    'total_time': 0,
                    'avg_time': 0,
                    'min_time': float('inf'),
                    'max_time': 0,
                    'last_executed': None
                }
            
            stats = self.query_stats[query_name]
            stats['count'] += 1
            stats['total_time'] += execution_time
            stats['avg_time'] = stats['total_time'] / stats['count']
            stats['min_time'] = min(stats['min_time'], execution_time)
            stats['max_time'] = max(stats['max_time'], execution_time)
            stats['last_executed'] = datetime.now()
            
            # Marquer les requêtes lentes
            if execution_time > 1.0:  # Plus d'1 seconde
                self.slow_queries.append({
                    'query_name': query_name,
                    'execution_time': execution_time,
                    'timestamp': datetime.now(),
                    'params': params
                })
                
                # Garder seulement les 100 dernières requêtes lentes
                if len(self.slow_queries) > 100:
                    self.slow_queries = self.slow_queries[-100:]
    
    def get_performance_report(self) -> Dict[str, Any]:
        """Génère un rapport de performance"""
        with self._lock:
            total_queries = sum(stats['count'] for stats in self.query_stats.values())
            avg_response_time = (
                sum(stats['avg_time'] for stats in self.query_stats.values()) / 
                len(self.query_stats) if self.query_stats else 0
            )
            
            # Top 5 des requêtes les plus lentes
            slowest_queries = sorted(
                [(name, stats) for name, stats in self.query_stats.items()],
                key=lambda x: x[1]['avg_time'],
                reverse=True
            )[:5]
            
            return {
                'total_queries': total_queries,
                'avg_response_time': avg_response_time,
                'slowest_queries': [
                    {
                        'name': name,
                        'avg_time': stats['avg_time'],
                        'count': stats['count'],
                        'max_time': stats['max_time']
                    }
                    for name, stats in slowest_queries
                ],
                'recent_slow_queries': self.slow_queries[-10:],
                'query_stats': self.query_stats
            }


def optimize_query(cache_ttl: int = 300, cache_key_func: Optional[Callable] = None):
    """Décorateur pour optimiser les requêtes avec cache"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            start_time = time.time()
            
            # Générer la clé de cache
            if cache_key_func:
                cache_key = cache_key_func(*args, **kwargs)
            else:
                cache_key = {
                    'function': func.__name__,
                    'args': str(args),
                    'kwargs': str(sorted(kwargs.items()))
                }
            
            # Vérifier le cache
            cached_result = global_cache.get(cache_key)
            if cached_result is not None:
                execution_time = time.time() - start_time
                query_optimizer.track_query(f"{func.__name__}_cached", execution_time)
                return cached_result
            
            # Exécuter la fonction
            if asyncio.iscoroutinefunction(func):
                result = await func(*args, **kwargs)
            else:
                result = func(*args, **kwargs)
            
            execution_time = time.time() - start_time
            
            # Mettre en cache le résultat
            global_cache.set(cache_key, result, memory_ttl=cache_ttl)
            
            # Suivre les performances
            query_optimizer.track_query(func.__name__, execution_time, kwargs)
            
            return result
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            start_time = time.time()
            
            # Générer la clé de cache
            if cache_key_func:
                cache_key = cache_key_func(*args, **kwargs)
            else:
                cache_key = {
                    'function': func.__name__,
                    'args': str(args),
                    'kwargs': str(sorted(kwargs.items()))
                }
            
            # Vérifier le cache
            cached_result = global_cache.get(cache_key)
            if cached_result is not None:
                execution_time = time.time() - start_time
                query_optimizer.track_query(f"{func.__name__}_cached", execution_time)
                return cached_result
            
            # Exécuter la fonction
            result = func(*args, **kwargs)
            execution_time = time.time() - start_time
            
            # Mettre en cache le résultat
            global_cache.set(cache_key, result, memory_ttl=cache_ttl)
            
            # Suivre les performances
            query_optimizer.track_query(func.__name__, execution_time, kwargs)
            
            return result
        
        # Retourner le wrapper approprié
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator


class CompressionManager:
    """Gestionnaire de compression pour les réponses HTTP"""
    
    @staticmethod
    def compress_json(data: Any, compression_level: int = 6) -> bytes:
        """Compresse des données JSON avec gzip"""
        json_str = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
        json_bytes = json_str.encode('utf-8')
        return gzip.compress(json_bytes, compresslevel=compression_level)
    
    @staticmethod
    def decompress_json(compressed_data: bytes) -> Any:
        """Décompresse des données JSON gzip"""
        json_bytes = gzip.decompress(compressed_data)
        json_str = json_bytes.decode('utf-8')
        return json.loads(json_str)
    
    @staticmethod
    def should_compress(data_size: int, min_size: int = 1024) -> bool:
        """Détermine si les données doivent être compressées"""
        return data_size >= min_size
    
    @staticmethod
    def get_compression_ratio(original_size: int, compressed_size: int) -> float:
        """Calcule le ratio de compression"""
        if original_size == 0:
            return 0.0
        return (original_size - compressed_size) / original_size


class AssetMinifier:
    """Minificateur pour CSS et JavaScript"""
    
    @staticmethod
    def minify_css(css_content: str) -> str:
        """Minifie le contenu CSS"""
        # Supprimer les commentaires
        import re
        css_content = re.sub(r'/\*.*?\*/', '', css_content, flags=re.DOTALL)
        
        # Supprimer les espaces superflus
        css_content = re.sub(r'\s+', ' ', css_content)
        css_content = re.sub(r';\s*}', '}', css_content)
        css_content = re.sub(r'{\s*', '{', css_content)
        css_content = re.sub(r'}\s*', '}', css_content)
        css_content = re.sub(r':\s*', ':', css_content)
        css_content = re.sub(r';\s*', ';', css_content)
        
        return css_content.strip()
    
    @staticmethod
    def minify_js(js_content: str) -> str:
        """Minifie le contenu JavaScript (basique)"""
        import re
        
        # Supprimer les commentaires de ligne
        js_content = re.sub(r'//.*$', '', js_content, flags=re.MULTILINE)
        
        # Supprimer les commentaires de bloc
        js_content = re.sub(r'/\*.*?\*/', '', js_content, flags=re.DOTALL)
        
        # Supprimer les espaces superflus
        js_content = re.sub(r'\s+', ' ', js_content)
        js_content = re.sub(r';\s*', ';', js_content)
        js_content = re.sub(r'{\s*', '{', js_content)
        js_content = re.sub(r'}\s*', '}', js_content)
        
        return js_content.strip()
    
    @staticmethod
    def process_static_files(static_dir: str = "static"):
        """Traite et minifie les fichiers statiques"""
        static_path = Path(static_dir)
        if not static_path.exists():
            return
        
        processed_files = []
        
        # Traiter les fichiers CSS
        for css_file in static_path.rglob("*.css"):
            if css_file.name.endswith('.min.css'):
                continue
            
            try:
                with open(css_file, 'r', encoding='utf-8') as f:
                    original_content = f.read()
                
                minified_content = AssetMinifier.minify_css(original_content)
                
                # Sauvegarder la version minifiée
                min_file = css_file.with_suffix('.min.css')
                with open(min_file, 'w', encoding='utf-8') as f:
                    f.write(minified_content)
                
                original_size = len(original_content.encode('utf-8'))
                minified_size = len(minified_content.encode('utf-8'))
                compression_ratio = CompressionManager.get_compression_ratio(
                    original_size, minified_size
                )
                
                processed_files.append({
                    'file': str(css_file),
                    'type': 'css',
                    'original_size': original_size,
                    'minified_size': minified_size,
                    'compression_ratio': compression_ratio
                })
                
            except Exception as e:
                print(f"Erreur lors du traitement de {css_file}: {e}")
        
        # Traiter les fichiers JavaScript
        for js_file in static_path.rglob("*.js"):
            if js_file.name.endswith('.min.js'):
                continue
            
            try:
                with open(js_file, 'r', encoding='utf-8') as f:
                    original_content = f.read()
                
                minified_content = AssetMinifier.minify_js(original_content)
                
                # Sauvegarder la version minifiée
                min_file = js_file.with_suffix('.min.js')
                with open(min_file, 'w', encoding='utf-8') as f:
                    f.write(minified_content)
                
                original_size = len(original_content.encode('utf-8'))
                minified_size = len(minified_content.encode('utf-8'))
                compression_ratio = CompressionManager.get_compression_ratio(
                    original_size, minified_size
                )
                
                processed_files.append({
                    'file': str(js_file),
                    'type': 'js',
                    'original_size': original_size,
                    'minified_size': minified_size,
                    'compression_ratio': compression_ratio
                })
                
            except Exception as e:
                print(f"Erreur lors du traitement de {js_file}: {e}")
        
        return processed_files


class PerformanceMonitor:
    """Moniteur de performance en temps réel"""
    
    def __init__(self):
        self.metrics = {
            'requests_count': 0,
            'total_response_time': 0,
            'avg_response_time': 0,
            'slow_requests': [],
            'error_count': 0,
            'cache_hits': 0,
            'cache_misses': 0
        }
        self._lock = threading.RLock()
        self.start_time = datetime.now()
    
    def record_request(self, endpoint: str, response_time: float, status_code: int):
        """Enregistre une requête"""
        with self._lock:
            self.metrics['requests_count'] += 1
            self.metrics['total_response_time'] += response_time
            self.metrics['avg_response_time'] = (
                self.metrics['total_response_time'] / self.metrics['requests_count']
            )
            
            if status_code >= 400:
                self.metrics['error_count'] += 1
            
            if response_time > 2.0:  # Requête lente > 2s
                self.metrics['slow_requests'].append({
                    'endpoint': endpoint,
                    'response_time': response_time,
                    'status_code': status_code,
                    'timestamp': datetime.now().isoformat()
                })
                
                # Garder seulement les 50 dernières requêtes lentes
                if len(self.metrics['slow_requests']) > 50:
                    self.metrics['slow_requests'] = self.metrics['slow_requests'][-50:]
    
    def record_cache_hit(self):
        """Enregistre un hit de cache"""
        with self._lock:
            self.metrics['cache_hits'] += 1
    
    def record_cache_miss(self):
        """Enregistre un miss de cache"""
        with self._lock:
            self.metrics['cache_misses'] += 1
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Retourne un résumé des performances"""
        with self._lock:
            uptime = datetime.now() - self.start_time
            cache_total = self.metrics['cache_hits'] + self.metrics['cache_misses']
            cache_hit_rate = (
                self.metrics['cache_hits'] / cache_total 
                if cache_total > 0 else 0
            )
            
            error_rate = (
                self.metrics['error_count'] / self.metrics['requests_count']
                if self.metrics['requests_count'] > 0 else 0
            )
            
            requests_per_minute = (
                self.metrics['requests_count'] / (uptime.total_seconds() / 60)
                if uptime.total_seconds() > 0 else 0
            )
            
            return {
                'uptime_seconds': uptime.total_seconds(),
                'requests_count': self.metrics['requests_count'],
                'requests_per_minute': requests_per_minute,
                'avg_response_time': self.metrics['avg_response_time'],
                'error_rate': error_rate,
                'cache_hit_rate': cache_hit_rate,
                'slow_requests_count': len(self.metrics['slow_requests']),
                'recent_slow_requests': self.metrics['slow_requests'][-5:],
                'cache_stats': global_cache.get_stats()
            }


class PerformanceOptimizer:
    """Optimiseur principal de performance"""
    
    def __init__(self):
        self.query_optimizer = QueryOptimizer()
        self.compression_manager = CompressionManager()
        self.asset_minifier = AssetMinifier()
        self.performance_monitor = PerformanceMonitor()
    
    def optimize_response(self, data: Any, accept_encoding: str = "") -> Dict[str, Any]:
        """Optimise une réponse HTTP"""
        result = {
            'data': data,
            'compressed': False,
            'original_size': 0,
            'compressed_size': 0,
            'compression_ratio': 0
        }
        
        # Sérialiser les données pour calculer la taille
        if isinstance(data, (dict, list)):
            json_str = json.dumps(data, ensure_ascii=False)
            original_size = len(json_str.encode('utf-8'))
            result['original_size'] = original_size
            
            # Compresser si nécessaire et supporté
            if ('gzip' in accept_encoding.lower() and 
                self.compression_manager.should_compress(original_size)):
                
                compressed_data = self.compression_manager.compress_json(data)
                result['data'] = compressed_data
                result['compressed'] = True
                result['compressed_size'] = len(compressed_data)
                result['compression_ratio'] = self.compression_manager.get_compression_ratio(
                    original_size, len(compressed_data)
                )
        
        return result
    
    def get_optimization_report(self) -> Dict[str, Any]:
        """Génère un rapport d'optimisation complet"""
        return {
            'query_performance': self.query_optimizer.get_performance_report(),
            'system_performance': self.performance_monitor.get_performance_summary(),
            'cache_stats': global_cache.get_stats(),
            'recommendations': self._generate_recommendations()
        }
    
    def _generate_recommendations(self) -> List[str]:
        """Génère des recommandations d'optimisation"""
        recommendations = []
        
        # Analyser les performances des requêtes
        query_report = self.query_optimizer.get_performance_report()
        if query_report['avg_response_time'] > 1.0:
            recommendations.append(
                "Temps de réponse moyen élevé. Considérer l'optimisation des requêtes."
            )
        
        # Analyser le cache
        cache_stats = global_cache.get_stats()
        if cache_stats['memory']['hit_rate'] < 0.7:
            recommendations.append(
                "Taux de hit du cache faible. Augmenter la durée de vie du cache."
            )
        
        # Analyser les performances système
        perf_summary = self.performance_monitor.get_performance_summary()
        if perf_summary['error_rate'] > 0.05:
            recommendations.append(
                "Taux d'erreur élevé. Vérifier la stabilité des endpoints."
            )
        
        if len(perf_summary['recent_slow_requests']) > 0:
            recommendations.append(
                "Requêtes lentes détectées. Optimiser les endpoints concernés."
            )
        
        if not recommendations:
            recommendations.append("Performances optimales. Continuer le monitoring.")
        
        return recommendations


# Instances globales
query_optimizer = QueryOptimizer()
performance_monitor = PerformanceMonitor()
performance_optimizer = PerformanceOptimizer()
