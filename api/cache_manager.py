"""
Gestionnaire de cache pour Track-C Integration
Optimisation des performances avec mise en cache intelligente
"""

import json
import hashlib
import time
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, Callable, Union
from dataclasses import dataclass, asdict
from pathlib import Path
import threading
import pickle


@dataclass
class CacheEntry:
    """Entrée de cache avec métadonnées"""
    key: str
    data: Any
    created_at: datetime
    expires_at: datetime
    access_count: int = 0
    last_accessed: datetime = None
    size_bytes: int = 0
    
    def is_expired(self) -> bool:
        """Vérifie si l'entrée est expirée"""
        return datetime.now() > self.expires_at
    
    def is_valid(self) -> bool:
        """Vérifie si l'entrée est valide"""
        return not self.is_expired()
    
    def touch(self):
        """Met à jour les statistiques d'accès"""
        self.access_count += 1
        self.last_accessed = datetime.now()


class MemoryCache:
    """Cache en mémoire avec gestion LRU"""
    
    def __init__(self, max_size: int = 1000, default_ttl: int = 3600):
        self.max_size = max_size
        self.default_ttl = default_ttl  # secondes
        self._cache: Dict[str, CacheEntry] = {}
        self._lock = threading.RLock()
        self._stats = {
            'hits': 0,
            'misses': 0,
            'evictions': 0,
            'total_requests': 0
        }
    
    def _generate_key(self, key: Union[str, Dict, tuple]) -> str:
        """Génère une clé de cache normalisée"""
        if isinstance(key, str):
            return key
        elif isinstance(key, dict):
            # Tri des clés pour assurer la cohérence
            sorted_key = json.dumps(key, sort_keys=True, default=str)
            return hashlib.md5(sorted_key.encode()).hexdigest()
        else:
            return hashlib.md5(str(key).encode()).hexdigest()
    
    def _calculate_size(self, data: Any) -> int:
        """Calcule la taille approximative des données"""
        try:
            return len(pickle.dumps(data))
        except:
            return len(str(data).encode('utf-8'))
    
    def _evict_expired(self):
        """Supprime les entrées expirées"""
        now = datetime.now()
        expired_keys = [
            key for key, entry in self._cache.items()
            if entry.expires_at < now
        ]
        
        for key in expired_keys:
            del self._cache[key]
            self._stats['evictions'] += 1
    
    def _evict_lru(self):
        """Supprime les entrées les moins récemment utilisées"""
        if len(self._cache) <= self.max_size:
            return
        
        # Trier par dernière utilisation
        sorted_entries = sorted(
            self._cache.items(),
            key=lambda x: x[1].last_accessed or x[1].created_at
        )
        
        # Supprimer les plus anciennes
        to_remove = len(self._cache) - self.max_size + 1
        for i in range(to_remove):
            key = sorted_entries[i][0]
            del self._cache[key]
            self._stats['evictions'] += 1
    
    def get(self, key: Union[str, Dict, tuple]) -> Optional[Any]:
        """Récupère une valeur du cache"""
        with self._lock:
            self._stats['total_requests'] += 1
            cache_key = self._generate_key(key)
            
            if cache_key in self._cache:
                entry = self._cache[cache_key]
                
                if entry.is_valid():
                    entry.touch()
                    self._stats['hits'] += 1
                    return entry.data
                else:
                    # Entrée expirée
                    del self._cache[cache_key]
                    self._stats['evictions'] += 1
            
            self._stats['misses'] += 1
            return None
    
    def set(self, key: Union[str, Dict, tuple], data: Any, ttl: Optional[int] = None) -> bool:
        """Stocke une valeur dans le cache"""
        with self._lock:
            cache_key = self._generate_key(key)
            ttl = ttl or self.default_ttl
            
            now = datetime.now()
            expires_at = now + timedelta(seconds=ttl)
            size_bytes = self._calculate_size(data)
            
            entry = CacheEntry(
                key=cache_key,
                data=data,
                created_at=now,
                expires_at=expires_at,
                last_accessed=now,
                size_bytes=size_bytes
            )
            
            self._cache[cache_key] = entry
            
            # Nettoyage si nécessaire
            self._evict_expired()
            self._evict_lru()
            
            return True
    
    def delete(self, key: Union[str, Dict, tuple]) -> bool:
        """Supprime une entrée du cache"""
        with self._lock:
            cache_key = self._generate_key(key)
            if cache_key in self._cache:
                del self._cache[cache_key]
                return True
            return False
    
    def clear(self):
        """Vide complètement le cache"""
        with self._lock:
            self._cache.clear()
            self._stats = {
                'hits': 0,
                'misses': 0,
                'evictions': 0,
                'total_requests': 0
            }
    
    def get_stats(self) -> Dict[str, Any]:
        """Retourne les statistiques du cache"""
        with self._lock:
            total_size = sum(entry.size_bytes for entry in self._cache.values())
            hit_rate = (
                self._stats['hits'] / self._stats['total_requests']
                if self._stats['total_requests'] > 0 else 0
            )
            
            return {
                'entries_count': len(self._cache),
                'max_size': self.max_size,
                'total_size_bytes': total_size,
                'hit_rate': hit_rate,
                'hits': self._stats['hits'],
                'misses': self._stats['misses'],
                'evictions': self._stats['evictions'],
                'total_requests': self._stats['total_requests']
            }


class FileCache:
    """Cache sur disque pour les données persistantes"""
    
    def __init__(self, cache_dir: str = "cache", default_ttl: int = 86400):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self.default_ttl = default_ttl
        self._lock = threading.RLock()
    
    def _get_file_path(self, key: str) -> Path:
        """Génère le chemin du fichier de cache"""
        safe_key = hashlib.md5(key.encode()).hexdigest()
        return self.cache_dir / f"{safe_key}.cache"
    
    def _get_meta_path(self, key: str) -> Path:
        """Génère le chemin du fichier de métadonnées"""
        safe_key = hashlib.md5(key.encode()).hexdigest()
        return self.cache_dir / f"{safe_key}.meta"
    
    def get(self, key: str) -> Optional[Any]:
        """Récupère une valeur du cache disque"""
        with self._lock:
            file_path = self._get_file_path(key)
            meta_path = self._get_meta_path(key)
            
            if not file_path.exists() or not meta_path.exists():
                return None
            
            try:
                # Vérifier les métadonnées
                with open(meta_path, 'r') as f:
                    meta = json.load(f)
                
                expires_at = datetime.fromisoformat(meta['expires_at'])
                if datetime.now() > expires_at:
                    # Fichier expiré
                    file_path.unlink(missing_ok=True)
                    meta_path.unlink(missing_ok=True)
                    return None
                
                # Charger les données
                with open(file_path, 'rb') as f:
                    return pickle.load(f)
                    
            except Exception:
                # Fichier corrompu, le supprimer
                file_path.unlink(missing_ok=True)
                meta_path.unlink(missing_ok=True)
                return None
    
    def set(self, key: str, data: Any, ttl: Optional[int] = None) -> bool:
        """Stocke une valeur dans le cache disque"""
        with self._lock:
            try:
                file_path = self._get_file_path(key)
                meta_path = self._get_meta_path(key)
                ttl = ttl or self.default_ttl
                
                expires_at = datetime.now() + timedelta(seconds=ttl)
                
                # Sauvegarder les données
                with open(file_path, 'wb') as f:
                    pickle.dump(data, f)
                
                # Sauvegarder les métadonnées
                meta = {
                    'key': key,
                    'created_at': datetime.now().isoformat(),
                    'expires_at': expires_at.isoformat(),
                    'size_bytes': file_path.stat().st_size
                }
                
                with open(meta_path, 'w') as f:
                    json.dump(meta, f)
                
                return True
                
            except Exception:
                return False
    
    def delete(self, key: str) -> bool:
        """Supprime une entrée du cache disque"""
        with self._lock:
            file_path = self._get_file_path(key)
            meta_path = self._get_meta_path(key)
            
            deleted = False
            if file_path.exists():
                file_path.unlink()
                deleted = True
            
            if meta_path.exists():
                meta_path.unlink()
                deleted = True
            
            return deleted
    
    def clear(self):
        """Vide complètement le cache disque"""
        with self._lock:
            for file_path in self.cache_dir.glob("*.cache"):
                file_path.unlink(missing_ok=True)
            
            for meta_path in self.cache_dir.glob("*.meta"):
                meta_path.unlink(missing_ok=True)
    
    def cleanup_expired(self):
        """Nettoie les fichiers expirés"""
        with self._lock:
            now = datetime.now()
            
            for meta_path in self.cache_dir.glob("*.meta"):
                try:
                    with open(meta_path, 'r') as f:
                        meta = json.load(f)
                    
                    expires_at = datetime.fromisoformat(meta['expires_at'])
                    if now > expires_at:
                        # Supprimer les fichiers expirés
                        cache_file = meta_path.with_suffix('.cache')
                        meta_path.unlink(missing_ok=True)
                        cache_file.unlink(missing_ok=True)
                        
                except Exception:
                    # Fichier corrompu, le supprimer
                    meta_path.unlink(missing_ok=True)


class CacheManager:
    """Gestionnaire de cache hybride (mémoire + disque)"""
    
    def __init__(self, 
                 memory_size: int = 1000,
                 memory_ttl: int = 3600,
                 disk_ttl: int = 86400,
                 cache_dir: str = "cache"):
        
        self.memory_cache = MemoryCache(memory_size, memory_ttl)
        self.file_cache = FileCache(cache_dir, disk_ttl)
        self._lock = threading.RLock()
    
    def get(self, key: Union[str, Dict, tuple], use_disk: bool = True) -> Optional[Any]:
        """Récupère une valeur (mémoire puis disque)"""
        with self._lock:
            # Essayer d'abord le cache mémoire
            data = self.memory_cache.get(key)
            if data is not None:
                return data
            
            # Essayer le cache disque si activé
            if use_disk:
                cache_key = self.memory_cache._generate_key(key)
                data = self.file_cache.get(cache_key)
                if data is not None:
                    # Remettre en cache mémoire
                    self.memory_cache.set(key, data)
                    return data
            
            return None
    
    def set(self, key: Union[str, Dict, tuple], data: Any, 
            memory_ttl: Optional[int] = None,
            disk_ttl: Optional[int] = None,
            use_disk: bool = True) -> bool:
        """Stocke une valeur (mémoire + disque optionnel)"""
        with self._lock:
            # Stocker en mémoire
            memory_success = self.memory_cache.set(key, data, memory_ttl)
            
            # Stocker sur disque si activé
            disk_success = True
            if use_disk:
                cache_key = self.memory_cache._generate_key(key)
                disk_success = self.file_cache.set(cache_key, data, disk_ttl)
            
            return memory_success and disk_success
    
    def delete(self, key: Union[str, Dict, tuple], from_disk: bool = True) -> bool:
        """Supprime une entrée des deux caches"""
        with self._lock:
            memory_deleted = self.memory_cache.delete(key)
            
            disk_deleted = True
            if from_disk:
                cache_key = self.memory_cache._generate_key(key)
                disk_deleted = self.file_cache.delete(cache_key)
            
            return memory_deleted or disk_deleted
    
    def clear(self, clear_disk: bool = True):
        """Vide les deux caches"""
        with self._lock:
            self.memory_cache.clear()
            if clear_disk:
                self.file_cache.clear()
    
    def cleanup(self):
        """Nettoie les caches (expire les entrées)"""
        with self._lock:
            self.file_cache.cleanup_expired()
    
    def get_stats(self) -> Dict[str, Any]:
        """Retourne les statistiques combinées"""
        memory_stats = self.memory_cache.get_stats()
        
        # Statistiques du cache disque
        disk_files = list(self.file_cache.cache_dir.glob("*.cache"))
        disk_size = sum(f.stat().st_size for f in disk_files if f.exists())
        
        return {
            'memory': memory_stats,
            'disk': {
                'files_count': len(disk_files),
                'total_size_bytes': disk_size,
                'cache_dir': str(self.file_cache.cache_dir)
            }
        }


def cache_result(ttl: int = 3600, use_disk: bool = False):
    """Décorateur pour mettre en cache les résultats de fonction"""
    def decorator(func: Callable) -> Callable:
        def wrapper(*args, **kwargs):
            # Créer une clé basée sur la fonction et ses arguments
            cache_key = {
                'function': func.__name__,
                'args': args,
                'kwargs': kwargs
            }
            
            # Vérifier le cache global
            if hasattr(wrapper, '_cache_manager'):
                cached_result = wrapper._cache_manager.get(cache_key, use_disk)
                if cached_result is not None:
                    return cached_result
            
            # Exécuter la fonction et mettre en cache
            result = func(*args, **kwargs)
            
            if hasattr(wrapper, '_cache_manager'):
                wrapper._cache_manager.set(
                    cache_key, result, 
                    memory_ttl=ttl, 
                    disk_ttl=ttl*2 if use_disk else None,
                    use_disk=use_disk
                )
            
            return result
        
        # Attacher un gestionnaire de cache à la fonction
        wrapper._cache_manager = CacheManager()
        wrapper.cache_stats = lambda: wrapper._cache_manager.get_stats()
        wrapper.cache_clear = lambda: wrapper._cache_manager.clear()
        
        return wrapper
    return decorator


# Instance globale du gestionnaire de cache
global_cache = CacheManager(
    memory_size=2000,
    memory_ttl=1800,  # 30 minutes
    disk_ttl=86400,   # 24 heures
    cache_dir="cache"
)
