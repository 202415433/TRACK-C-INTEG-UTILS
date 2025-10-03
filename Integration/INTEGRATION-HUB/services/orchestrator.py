"""
INTEGRATION-HUB - Service d'Orchestration
Gestion de la communication inter-modules et coordination des services
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, asdict
from enum import Enum
import aiohttp
from pathlib import Path

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ServiceStatus(Enum):
    """États possibles d'un service"""
    ONLINE = "online"
    OFFLINE = "offline"
    DEGRADED = "degraded"
    MAINTENANCE = "maintenance"

class TaskStatus(Enum):
    """États possibles d'une tâche"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

@dataclass
class ServiceInfo:
    """Informations sur un service"""
    name: str
    url: str
    status: ServiceStatus
    last_check: datetime
    response_time: float = 0.0
    error_count: int = 0
    dependencies: List[str] = None
    
    def __post_init__(self):
        if self.dependencies is None:
            self.dependencies = []

@dataclass
class Task:
    """Représentation d'une tâche dans le système"""
    id: str
    type: str
    service: str
    payload: Dict[str, Any]
    status: TaskStatus
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3
    priority: int = 1  # 1 = haute, 5 = basse

class ServiceOrchestrator:
    """Orchestrateur principal des services"""
    
    def __init__(self):
        self.services: Dict[str, ServiceInfo] = {}
        self.tasks: Dict[str, Task] = {}
        self.task_queue: asyncio.Queue = asyncio.Queue()
        self.workers: List[asyncio.Task] = []
        self.running = False
        self.session: Optional[aiohttp.ClientSession] = None
        
        # Callbacks pour les événements
        self.event_callbacks: Dict[str, List[Callable]] = {
            'service_status_changed': [],
            'task_completed': [],
            'task_failed': [],
            'dependency_failed': []
        }
        
        # Métriques
        self.metrics = {
            'total_tasks': 0,
            'completed_tasks': 0,
            'failed_tasks': 0,
            'average_response_time': 0.0,
            'services_online': 0
        }
        
        self._initialize_services()
    
    def _initialize_services(self):
        """Initialise les services connus"""
        self.services = {
            'face': ServiceInfo(
                name='Track A - FACE',
                url='http://localhost:8000/api/v1/face',
                status=ServiceStatus.OFFLINE,
                last_check=datetime.now(),
                dependencies=[]
            ),
            'mapaq': ServiceInfo(
                name='Track B - MAPAQ',
                url='http://localhost:8000/api/v1/mapaq',
                status=ServiceStatus.OFFLINE,
                last_check=datetime.now(),
                dependencies=[]
            ),
            'unified': ServiceInfo(
                name='Dashboard Unifié',
                url='http://localhost:8000/dashboard/unified',
                status=ServiceStatus.OFFLINE,
                last_check=datetime.now(),
                dependencies=['face', 'mapaq']
            )
        }
    
    async def start(self, num_workers: int = 3):
        """Démarre l'orchestrateur"""
        if self.running:
            return
        
        self.running = True
        self.session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=30))
        
        # Démarrer les workers
        for i in range(num_workers):
            worker = asyncio.create_task(self._worker(f"worker-{i}"))
            self.workers.append(worker)
        
        # Démarrer le monitoring des services
        asyncio.create_task(self._monitor_services())
        
        logger.info(f"🚀 Orchestrateur démarré avec {num_workers} workers")
    
    async def stop(self):
        """Arrête l'orchestrateur"""
        if not self.running:
            return
        
        self.running = False
        
        # Arrêter les workers
        for worker in self.workers:
            worker.cancel()
        
        await asyncio.gather(*self.workers, return_exceptions=True)
        self.workers.clear()
        
        # Fermer la session HTTP
        if self.session:
            await self.session.close()
        
        logger.info("🛑 Orchestrateur arrêté")
    
    async def _worker(self, worker_name: str):
        """Worker pour traiter les tâches"""
        logger.info(f"👷 Worker {worker_name} démarré")
        
        while self.running:
            try:
                # Récupérer une tâche de la queue
                task = await asyncio.wait_for(self.task_queue.get(), timeout=1.0)
                
                logger.info(f"🔄 {worker_name} traite la tâche {task.id}")
                
                # Vérifier les dépendances
                if not await self._check_dependencies(task.service):
                    await self._fail_task(task, "Dépendances non satisfaites")
                    continue
                
                # Exécuter la tâche
                await self._execute_task(task)
                
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                logger.error(f"❌ Erreur dans worker {worker_name}: {e}")
    
    async def _monitor_services(self):
        """Surveille l'état des services"""
        while self.running:
            try:
                for service_name, service in self.services.items():
                    await self._check_service_health(service_name)
                
                # Mettre à jour les métriques
                self._update_metrics()
                
                await asyncio.sleep(30)  # Vérifier toutes les 30 secondes
                
            except Exception as e:
                logger.error(f"❌ Erreur monitoring services: {e}")
                await asyncio.sleep(5)
    
    async def _check_service_health(self, service_name: str):
        """Vérifie la santé d'un service"""
        service = self.services.get(service_name)
        if not service:
            return
        
        start_time = datetime.now()
        old_status = service.status
        
        try:
            health_url = f"{service.url}/health"
            async with self.session.get(health_url) as response:
                service.response_time = (datetime.now() - start_time).total_seconds()
                
                if response.status == 200:
                    service.status = ServiceStatus.ONLINE
                    service.error_count = 0
                else:
                    service.status = ServiceStatus.DEGRADED
                    service.error_count += 1
                    
        except Exception as e:
            service.status = ServiceStatus.OFFLINE
            service.error_count += 1
            logger.warning(f"⚠️ Service {service_name} inaccessible: {e}")
        
        service.last_check = datetime.now()
        
        # Notifier si le statut a changé
        if old_status != service.status:
            await self._emit_event('service_status_changed', {
                'service': service_name,
                'old_status': old_status.value,
                'new_status': service.status.value
            })
    
    async def _check_dependencies(self, service_name: str) -> bool:
        """Vérifie si les dépendances d'un service sont satisfaites"""
        service = self.services.get(service_name)
        if not service or not service.dependencies:
            return True
        
        for dep in service.dependencies:
            dep_service = self.services.get(dep)
            if not dep_service or dep_service.status != ServiceStatus.ONLINE:
                logger.warning(f"⚠️ Dépendance {dep} non satisfaite pour {service_name}")
                return False
        
        return True
    
    async def _execute_task(self, task: Task):
        """Exécute une tâche"""
        task.status = TaskStatus.RUNNING
        task.started_at = datetime.now()
        
        try:
            # Router vers le bon service
            if task.service == 'face':
                result = await self._execute_face_task(task)
            elif task.service == 'mapaq':
                result = await self._execute_mapaq_task(task)
            elif task.service == 'unified':
                result = await self._execute_unified_task(task)
            else:
                raise ValueError(f"Service inconnu: {task.service}")
            
            # Marquer comme terminée
            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.now()
            task.result = result
            
            await self._emit_event('task_completed', {
                'task_id': task.id,
                'service': task.service,
                'result': result
            })
            
            logger.info(f"✅ Tâche {task.id} terminée avec succès")
            
        except Exception as e:
            await self._fail_task(task, str(e))
    
    async def _execute_face_task(self, task: Task) -> Dict[str, Any]:
        """Exécute une tâche FACE"""
        if task.type == 'simulation':
            url = f"{self.services['face'].url}/simulate"
            async with self.session.post(url, json=task.payload) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    raise Exception(f"Erreur FACE: {response.status}")
        
        elif task.type == 'scenarios':
            url = f"{self.services['face'].url}/scenarios"
            async with self.session.get(url) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    raise Exception(f"Erreur FACE: {response.status}")
        
        else:
            raise ValueError(f"Type de tâche FACE inconnu: {task.type}")
    
    async def _execute_mapaq_task(self, task: Task) -> Dict[str, Any]:
        """Exécute une tâche MAPAQ"""
        if task.type == 'prediction':
            url = f"{self.services['mapaq'].url}/predict"
            async with self.session.post(url, json=task.payload) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    raise Exception(f"Erreur MAPAQ: {response.status}")
        
        elif task.type == 'dashboard':
            url = f"{self.services['mapaq'].url}/dashboard"
            async with self.session.get(url) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    raise Exception(f"Erreur MAPAQ: {response.status}")
        
        else:
            raise ValueError(f"Type de tâche MAPAQ inconnu: {task.type}")
    
    async def _execute_unified_task(self, task: Task) -> Dict[str, Any]:
        """Exécute une tâche unifiée (combinant plusieurs services)"""
        if task.type == 'combined_analysis':
            # Exécuter simulation FACE et prédiction MAPAQ en parallèle
            face_task = Task(
                id=f"{task.id}_face",
                type='simulation',
                service='face',
                payload=task.payload.get('face_data', {}),
                status=TaskStatus.PENDING,
                created_at=datetime.now()
            )
            
            mapaq_task = Task(
                id=f"{task.id}_mapaq",
                type='prediction',
                service='mapaq',
                payload=task.payload.get('mapaq_data', {}),
                status=TaskStatus.PENDING,
                created_at=datetime.now()
            )
            
            # Exécuter en parallèle
            face_result = await self._execute_face_task(face_task)
            mapaq_result = await self._execute_mapaq_task(mapaq_task)
            
            # Combiner les résultats
            return {
                'face_analysis': face_result,
                'mapaq_analysis': mapaq_result,
                'combined_score': self._calculate_combined_score(face_result, mapaq_result)
            }
        
        else:
            raise ValueError(f"Type de tâche unifiée inconnu: {task.type}")
    
    def _calculate_combined_score(self, face_result: Dict, mapaq_result: Dict) -> Dict[str, Any]:
        """Calcule un score combiné FACE + MAPAQ"""
        try:
            # Extraire les données pertinentes
            face_cost = face_result.get('results', {}).get('cout_total', 0)
            mapaq_risk = mapaq_result.get('prediction', {}).get('score_risque', 0)
            
            # Calculer un score de viabilité (0-100)
            # Plus le coût est élevé et le risque élevé, plus le score est bas
            cost_factor = min(face_cost / 1000000, 1.0)  # Normaliser sur 1M€
            risk_factor = mapaq_risk
            
            viability_score = max(0, 100 - (cost_factor * 50) - (risk_factor * 50))
            
            return {
                'viability_score': round(viability_score, 2),
                'cost_factor': round(cost_factor, 3),
                'risk_factor': round(risk_factor, 3),
                'recommendation': self._get_recommendation(viability_score)
            }
            
        except Exception as e:
            logger.error(f"Erreur calcul score combiné: {e}")
            return {'error': str(e)}
    
    def _get_recommendation(self, score: float) -> str:
        """Génère une recommandation basée sur le score"""
        if score >= 80:
            return "Projet très viable - Recommandé"
        elif score >= 60:
            return "Projet viable avec quelques ajustements"
        elif score >= 40:
            return "Projet risqué - Révision nécessaire"
        else:
            return "Projet non viable - Non recommandé"
    
    async def _fail_task(self, task: Task, error: str):
        """Marque une tâche comme échouée"""
        task.status = TaskStatus.FAILED
        task.completed_at = datetime.now()
        task.error = error
        
        # Retry si possible
        if task.retry_count < task.max_retries:
            task.retry_count += 1
            task.status = TaskStatus.PENDING
            await self.task_queue.put(task)
            logger.info(f"🔄 Retry tâche {task.id} (tentative {task.retry_count})")
        else:
            await self._emit_event('task_failed', {
                'task_id': task.id,
                'service': task.service,
                'error': error
            })
            logger.error(f"❌ Tâche {task.id} échouée définitivement: {error}")
    
    async def _emit_event(self, event_type: str, data: Dict[str, Any]):
        """Émet un événement vers les callbacks enregistrés"""
        callbacks = self.event_callbacks.get(event_type, [])
        for callback in callbacks:
            try:
                if asyncio.iscoroutinefunction(callback):
                    await callback(data)
                else:
                    callback(data)
            except Exception as e:
                logger.error(f"Erreur callback {event_type}: {e}")
    
    def _update_metrics(self):
        """Met à jour les métriques système"""
        self.metrics['services_online'] = sum(
            1 for service in self.services.values() 
            if service.status == ServiceStatus.ONLINE
        )
        
        completed_tasks = [t for t in self.tasks.values() if t.status == TaskStatus.COMPLETED]
        failed_tasks = [t for t in self.tasks.values() if t.status == TaskStatus.FAILED]
        
        self.metrics['completed_tasks'] = len(completed_tasks)
        self.metrics['failed_tasks'] = len(failed_tasks)
        self.metrics['total_tasks'] = len(self.tasks)
        
        # Temps de réponse moyen
        if self.services:
            avg_response = sum(s.response_time for s in self.services.values()) / len(self.services)
            self.metrics['average_response_time'] = round(avg_response, 3)
    
    # ========== API PUBLIQUE ==========
    
    async def submit_task(self, task_type: str, service: str, payload: Dict[str, Any], 
                         priority: int = 1) -> str:
        """Soumet une nouvelle tâche"""
        task_id = f"{service}_{task_type}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
        
        task = Task(
            id=task_id,
            type=task_type,
            service=service,
            payload=payload,
            status=TaskStatus.PENDING,
            created_at=datetime.now(),
            priority=priority
        )
        
        self.tasks[task_id] = task
        await self.task_queue.put(task)
        
        logger.info(f"📝 Tâche {task_id} soumise ({service}/{task_type})")
        return task_id
    
    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Récupère le statut d'une tâche"""
        task = self.tasks.get(task_id)
        if not task:
            return None
        
        return {
            'id': task.id,
            'type': task.type,
            'service': task.service,
            'status': task.status.value,
            'created_at': task.created_at.isoformat(),
            'started_at': task.started_at.isoformat() if task.started_at else None,
            'completed_at': task.completed_at.isoformat() if task.completed_at else None,
            'result': task.result,
            'error': task.error,
            'retry_count': task.retry_count
        }
    
    def get_services_status(self) -> Dict[str, Any]:
        """Récupère le statut de tous les services"""
        return {
            name: {
                'name': service.name,
                'status': service.status.value,
                'last_check': service.last_check.isoformat(),
                'response_time': service.response_time,
                'error_count': service.error_count,
                'dependencies': service.dependencies
            }
            for name, service in self.services.items()
        }
    
    def get_metrics(self) -> Dict[str, Any]:
        """Récupère les métriques système"""
        return self.metrics.copy()
    
    def register_callback(self, event_type: str, callback: Callable):
        """Enregistre un callback pour un type d'événement"""
        if event_type in self.event_callbacks:
            self.event_callbacks[event_type].append(callback)
    
    async def force_service_check(self, service_name: str = None):
        """Force la vérification d'un ou tous les services"""
        if service_name:
            await self._check_service_health(service_name)
        else:
            for name in self.services.keys():
                await self._check_service_health(name)

# Instance globale de l'orchestrateur
orchestrator = ServiceOrchestrator()

# Fonctions utilitaires
async def start_orchestrator():
    """Démarre l'orchestrateur global"""
    await orchestrator.start()

async def stop_orchestrator():
    """Arrête l'orchestrateur global"""
    await orchestrator.stop()

def get_orchestrator() -> ServiceOrchestrator:
    """Récupère l'instance de l'orchestrateur"""
    return orchestrator
