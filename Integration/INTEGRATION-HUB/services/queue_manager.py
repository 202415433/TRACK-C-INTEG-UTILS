"""
INTEGRATION-HUB - Gestionnaire de Queue
Système de queue avancé pour tâches longues et traitement asynchrone
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Callable, Union
from dataclasses import dataclass, asdict
from enum import Enum
import heapq
import pickle
from pathlib import Path
import aiofiles

logger = logging.getLogger(__name__)

class QueuePriority(Enum):
    """Priorités de queue"""
    CRITICAL = 1
    HIGH = 2
    NORMAL = 3
    LOW = 4
    BACKGROUND = 5

class JobStatus(Enum):
    """États d'un job"""
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RETRYING = "retrying"

@dataclass
class Job:
    """Représentation d'un job dans la queue"""
    id: str
    type: str
    payload: Dict[str, Any]
    priority: QueuePriority
    status: JobStatus
    created_at: datetime
    scheduled_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3
    timeout: int = 300  # 5 minutes par défaut
    callback_url: Optional[str] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
        if self.scheduled_at is None:
            self.scheduled_at = self.created_at
    
    def __lt__(self, other):
        """Comparaison pour le heap (priorité + timestamp)"""
        if self.priority.value != other.priority.value:
            return self.priority.value < other.priority.value
        return self.scheduled_at < other.scheduled_at

class QueueManager:
    """Gestionnaire de queue avancé"""
    
    def __init__(self, persistence_path: str = "queue_data"):
        self.persistence_path = Path(persistence_path)
        self.persistence_path.mkdir(exist_ok=True)
        
        # Queues par priorité
        self.queues: Dict[QueuePriority, List[Job]] = {
            priority: [] for priority in QueuePriority
        }
        
        # Jobs actifs et historique
        self.active_jobs: Dict[str, Job] = {}
        self.completed_jobs: Dict[str, Job] = {}
        self.failed_jobs: Dict[str, Job] = {}
        
        # Workers et configuration
        self.workers: List[asyncio.Task] = []
        self.max_workers = 5
        self.running = False
        
        # Handlers pour différents types de jobs
        self.job_handlers: Dict[str, Callable] = {}
        
        # Métriques
        self.metrics = {
            'total_jobs': 0,
            'queued_jobs': 0,
            'processing_jobs': 0,
            'completed_jobs': 0,
            'failed_jobs': 0,
            'average_processing_time': 0.0,
            'throughput_per_minute': 0.0
        }
        
        # Callbacks pour événements
        self.event_callbacks: Dict[str, List[Callable]] = {
            'job_queued': [],
            'job_started': [],
            'job_completed': [],
            'job_failed': [],
            'job_cancelled': []
        }
        
        # Chargement de la persistance
        asyncio.create_task(self._load_persistence())
    
    async def start(self, max_workers: int = 5):
        """Démarre le gestionnaire de queue"""
        if self.running:
            return
        
        self.running = True
        self.max_workers = max_workers
        
        # Démarrer les workers
        for i in range(max_workers):
            worker = asyncio.create_task(self._worker(f"queue-worker-{i}"))
            self.workers.append(worker)
        
        # Démarrer le scheduler pour les tâches programmées
        asyncio.create_task(self._scheduler())
        
        # Démarrer la sauvegarde périodique
        asyncio.create_task(self._periodic_save())
        
        # Démarrer le calcul des métriques
        asyncio.create_task(self._metrics_calculator())
        
        logger.info(f"🚀 Queue Manager démarré avec {max_workers} workers")
    
    async def stop(self):
        """Arrête le gestionnaire de queue"""
        if not self.running:
            return
        
        self.running = False
        
        # Arrêter tous les workers
        for worker in self.workers:
            worker.cancel()
        
        await asyncio.gather(*self.workers, return_exceptions=True)
        self.workers.clear()
        
        # Sauvegarder l'état
        await self._save_persistence()
        
        logger.info("🛑 Queue Manager arrêté")
    
    async def _worker(self, worker_name: str):
        """Worker pour traiter les jobs"""
        logger.info(f"👷 {worker_name} démarré")
        
        while self.running:
            try:
                # Récupérer le prochain job
                job = await self._get_next_job()
                if not job:
                    await asyncio.sleep(1)
                    continue
                
                logger.info(f"🔄 {worker_name} traite le job {job.id}")
                
                # Traiter le job
                await self._process_job(job)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"❌ Erreur dans {worker_name}: {e}")
                await asyncio.sleep(1)
    
    async def _scheduler(self):
        """Scheduler pour les tâches programmées"""
        while self.running:
            try:
                now = datetime.now()
                
                # Vérifier toutes les queues pour les jobs programmés
                for priority, queue in self.queues.items():
                    ready_jobs = []
                    remaining_jobs = []
                    
                    for job in queue:
                        if job.scheduled_at <= now:
                            ready_jobs.append(job)
                        else:
                            remaining_jobs.append(job)
                    
                    # Remettre les jobs prêts dans la queue normale
                    self.queues[priority] = remaining_jobs
                    for job in ready_jobs:
                        heapq.heappush(self.queues[priority], job)
                
                await asyncio.sleep(10)  # Vérifier toutes les 10 secondes
                
            except Exception as e:
                logger.error(f"❌ Erreur scheduler: {e}")
                await asyncio.sleep(5)
    
    async def _get_next_job(self) -> Optional[Job]:
        """Récupère le prochain job à traiter"""
        # Parcourir les queues par ordre de priorité
        for priority in QueuePriority:
            queue = self.queues[priority]
            if queue:
                job = heapq.heappop(queue)
                if job.scheduled_at <= datetime.now():
                    return job
                else:
                    # Remettre le job dans la queue s'il n'est pas encore prêt
                    heapq.heappush(queue, job)
        
        return None
    
    async def _process_job(self, job: Job):
        """Traite un job"""
        job.status = JobStatus.PROCESSING
        job.started_at = datetime.now()
        self.active_jobs[job.id] = job
        
        await self._emit_event('job_started', {'job_id': job.id, 'type': job.type})
        
        try:
            # Timeout pour le job
            result = await asyncio.wait_for(
                self._execute_job(job),
                timeout=job.timeout
            )
            
            # Job terminé avec succès
            job.status = JobStatus.COMPLETED
            job.completed_at = datetime.now()
            job.result = result
            
            # Déplacer vers les jobs terminés
            self.completed_jobs[job.id] = job
            del self.active_jobs[job.id]
            
            await self._emit_event('job_completed', {
                'job_id': job.id,
                'type': job.type,
                'result': result
            })
            
            logger.info(f"✅ Job {job.id} terminé avec succès")
            
        except asyncio.TimeoutError:
            await self._fail_job(job, f"Timeout après {job.timeout}s")
        except Exception as e:
            await self._fail_job(job, str(e))
    
    async def _execute_job(self, job: Job) -> Dict[str, Any]:
        """Exécute un job selon son type"""
        handler = self.job_handlers.get(job.type)
        if not handler:
            raise ValueError(f"Aucun handler pour le type de job: {job.type}")
        
        if asyncio.iscoroutinefunction(handler):
            return await handler(job.payload)
        else:
            return handler(job.payload)
    
    async def _fail_job(self, job: Job, error: str):
        """Marque un job comme échoué"""
        job.error = error
        
        # Retry si possible
        if job.retry_count < job.max_retries:
            job.retry_count += 1
            job.status = JobStatus.RETRYING
            job.scheduled_at = datetime.now() + timedelta(seconds=2 ** job.retry_count)  # Backoff exponentiel
            
            # Remettre dans la queue
            heapq.heappush(self.queues[job.priority], job)
            del self.active_jobs[job.id]
            
            logger.info(f"🔄 Retry job {job.id} (tentative {job.retry_count})")
        else:
            # Échec définitif
            job.status = JobStatus.FAILED
            job.completed_at = datetime.now()
            
            self.failed_jobs[job.id] = job
            del self.active_jobs[job.id]
            
            await self._emit_event('job_failed', {
                'job_id': job.id,
                'type': job.type,
                'error': error
            })
            
            logger.error(f"❌ Job {job.id} échoué définitivement: {error}")
    
    async def _emit_event(self, event_type: str, data: Dict[str, Any]):
        """Émet un événement"""
        callbacks = self.event_callbacks.get(event_type, [])
        for callback in callbacks:
            try:
                if asyncio.iscoroutinefunction(callback):
                    await callback(data)
                else:
                    callback(data)
            except Exception as e:
                logger.error(f"Erreur callback {event_type}: {e}")
    
    async def _periodic_save(self):
        """Sauvegarde périodique de l'état"""
        while self.running:
            try:
                await self._save_persistence()
                await asyncio.sleep(300)  # Sauvegarder toutes les 5 minutes
            except Exception as e:
                logger.error(f"Erreur sauvegarde périodique: {e}")
                await asyncio.sleep(60)
    
    async def _metrics_calculator(self):
        """Calcule les métriques en temps réel"""
        while self.running:
            try:
                self._update_metrics()
                await asyncio.sleep(30)  # Mettre à jour toutes les 30 secondes
            except Exception as e:
                logger.error(f"Erreur calcul métriques: {e}")
                await asyncio.sleep(10)
    
    def _update_metrics(self):
        """Met à jour les métriques"""
        # Compter les jobs par statut
        queued_count = sum(len(queue) for queue in self.queues.values())
        processing_count = len(self.active_jobs)
        completed_count = len(self.completed_jobs)
        failed_count = len(self.failed_jobs)
        
        self.metrics.update({
            'total_jobs': queued_count + processing_count + completed_count + failed_count,
            'queued_jobs': queued_count,
            'processing_jobs': processing_count,
            'completed_jobs': completed_count,
            'failed_jobs': failed_count
        })
        
        # Temps de traitement moyen
        if self.completed_jobs:
            processing_times = []
            for job in self.completed_jobs.values():
                if job.started_at and job.completed_at:
                    duration = (job.completed_at - job.started_at).total_seconds()
                    processing_times.append(duration)
            
            if processing_times:
                self.metrics['average_processing_time'] = sum(processing_times) / len(processing_times)
        
        # Throughput (jobs terminés dans la dernière minute)
        one_minute_ago = datetime.now() - timedelta(minutes=1)
        recent_completions = sum(
            1 for job in self.completed_jobs.values()
            if job.completed_at and job.completed_at >= one_minute_ago
        )
        self.metrics['throughput_per_minute'] = recent_completions
    
    async def _save_persistence(self):
        """Sauvegarde l'état sur disque"""
        try:
            # Sauvegarder les queues
            queues_data = {}
            for priority, queue in self.queues.items():
                queues_data[priority.name] = [asdict(job) for job in queue]
            
            async with aiofiles.open(self.persistence_path / "queues.json", "w") as f:
                await f.write(json.dumps(queues_data, default=str, indent=2))
            
            # Sauvegarder les jobs actifs
            active_data = {job_id: asdict(job) for job_id, job in self.active_jobs.items()}
            async with aiofiles.open(self.persistence_path / "active_jobs.json", "w") as f:
                await f.write(json.dumps(active_data, default=str, indent=2))
            
            logger.debug("💾 État sauvegardé")
            
        except Exception as e:
            logger.error(f"Erreur sauvegarde: {e}")
    
    async def _load_persistence(self):
        """Charge l'état depuis le disque"""
        try:
            # Charger les queues
            queues_file = self.persistence_path / "queues.json"
            if queues_file.exists():
                async with aiofiles.open(queues_file, "r") as f:
                    content = await f.read()
                    queues_data = json.loads(content)
                
                for priority_name, jobs_data in queues_data.items():
                    priority = QueuePriority[priority_name]
                    for job_data in jobs_data:
                        job = self._dict_to_job(job_data)
                        heapq.heappush(self.queues[priority], job)
            
            # Charger les jobs actifs
            active_file = self.persistence_path / "active_jobs.json"
            if active_file.exists():
                async with aiofiles.open(active_file, "r") as f:
                    content = await f.read()
                    active_data = json.loads(content)
                
                for job_id, job_data in active_data.items():
                    job = self._dict_to_job(job_data)
                    # Remettre les jobs actifs dans la queue (ils ont été interrompus)
                    job.status = JobStatus.QUEUED
                    heapq.heappush(self.queues[job.priority], job)
            
            logger.info("📂 État chargé depuis la persistance")
            
        except Exception as e:
            logger.error(f"Erreur chargement persistance: {e}")
    
    def _dict_to_job(self, job_data: Dict[str, Any]) -> Job:
        """Convertit un dictionnaire en Job"""
        # Convertir les dates
        for date_field in ['created_at', 'scheduled_at', 'started_at', 'completed_at']:
            if job_data.get(date_field):
                job_data[date_field] = datetime.fromisoformat(job_data[date_field])
        
        # Convertir les enums
        job_data['priority'] = QueuePriority[job_data['priority']]
        job_data['status'] = JobStatus[job_data['status']]
        
        return Job(**job_data)
    
    # ========== API PUBLIQUE ==========
    
    def register_handler(self, job_type: str, handler: Callable):
        """Enregistre un handler pour un type de job"""
        self.job_handlers[job_type] = handler
        logger.info(f"📝 Handler enregistré pour le type: {job_type}")
    
    async def submit_job(self, job_type: str, payload: Dict[str, Any], 
                        priority: QueuePriority = QueuePriority.NORMAL,
                        scheduled_at: Optional[datetime] = None,
                        timeout: int = 300,
                        max_retries: int = 3,
                        callback_url: Optional[str] = None,
                        metadata: Optional[Dict[str, Any]] = None) -> str:
        """Soumet un nouveau job"""
        
        job_id = f"{job_type}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
        
        job = Job(
            id=job_id,
            type=job_type,
            payload=payload,
            priority=priority,
            status=JobStatus.QUEUED,
            created_at=datetime.now(),
            scheduled_at=scheduled_at or datetime.now(),
            timeout=timeout,
            max_retries=max_retries,
            callback_url=callback_url,
            metadata=metadata or {}
        )
        
        # Ajouter à la queue appropriée
        heapq.heappush(self.queues[priority], job)
        
        await self._emit_event('job_queued', {
            'job_id': job_id,
            'type': job_type,
            'priority': priority.name
        })
        
        logger.info(f"📝 Job {job_id} ajouté à la queue ({priority.name})")
        return job_id
    
    def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Récupère le statut d'un job"""
        # Chercher dans les jobs actifs
        if job_id in self.active_jobs:
            job = self.active_jobs[job_id]
        elif job_id in self.completed_jobs:
            job = self.completed_jobs[job_id]
        elif job_id in self.failed_jobs:
            job = self.failed_jobs[job_id]
        else:
            # Chercher dans les queues
            for queue in self.queues.values():
                for job in queue:
                    if job.id == job_id:
                        break
                else:
                    continue
                break
            else:
                return None
        
        return {
            'id': job.id,
            'type': job.type,
            'status': job.status.value,
            'priority': job.priority.name,
            'created_at': job.created_at.isoformat(),
            'scheduled_at': job.scheduled_at.isoformat() if job.scheduled_at else None,
            'started_at': job.started_at.isoformat() if job.started_at else None,
            'completed_at': job.completed_at.isoformat() if job.completed_at else None,
            'result': job.result,
            'error': job.error,
            'retry_count': job.retry_count,
            'metadata': job.metadata
        }
    
    async def cancel_job(self, job_id: str) -> bool:
        """Annule un job"""
        # Chercher dans les jobs actifs
        if job_id in self.active_jobs:
            job = self.active_jobs[job_id]
            job.status = JobStatus.CANCELLED
            job.completed_at = datetime.now()
            
            del self.active_jobs[job_id]
            
            await self._emit_event('job_cancelled', {'job_id': job_id})
            logger.info(f"🚫 Job {job_id} annulé")
            return True
        
        # Chercher dans les queues
        for priority, queue in self.queues.items():
            for i, job in enumerate(queue):
                if job.id == job_id:
                    job.status = JobStatus.CANCELLED
                    queue.pop(i)
                    heapq.heapify(queue)
                    
                    await self._emit_event('job_cancelled', {'job_id': job_id})
                    logger.info(f"🚫 Job {job_id} annulé")
                    return True
        
        return False
    
    def get_queue_stats(self) -> Dict[str, Any]:
        """Récupère les statistiques des queues"""
        stats = {}
        for priority, queue in self.queues.items():
            stats[priority.name] = {
                'count': len(queue),
                'oldest_job': min(job.created_at for job in queue).isoformat() if queue else None
            }
        
        return {
            'queues': stats,
            'active_jobs': len(self.active_jobs),
            'metrics': self.metrics
        }
    
    def register_callback(self, event_type: str, callback: Callable):
        """Enregistre un callback pour un événement"""
        if event_type in self.event_callbacks:
            self.event_callbacks[event_type].append(callback)

# Instance globale
queue_manager = QueueManager()

# Fonctions utilitaires
async def start_queue_manager():
    """Démarre le gestionnaire de queue global"""
    await queue_manager.start()

async def stop_queue_manager():
    """Arrête le gestionnaire de queue global"""
    await queue_manager.stop()

def get_queue_manager() -> QueueManager:
    """Récupère l'instance du gestionnaire de queue"""
    return queue_manager
