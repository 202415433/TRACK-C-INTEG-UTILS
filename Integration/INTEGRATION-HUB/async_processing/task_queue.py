"""
Système de traitement asynchrone pour les gros calculs
Queue de tâches avec suivi du statut et notifications
"""

import asyncio
import uuid
import json
from typing import Dict, Any, Optional, Callable, List
from datetime import datetime, timedelta
from enum import Enum
from dataclasses import dataclass, asdict
import logging

from config import settings
from logging_config import get_logger

logger = get_logger(__name__)

class TaskStatus(str, Enum):
    """Statuts des tâches"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class TaskPriority(str, Enum):
    """Priorités des tâches"""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"

@dataclass
class AsyncTask:
    """Représentation d'une tâche asynchrone"""
    task_id: str
    task_type: str
    status: TaskStatus
    priority: TaskPriority
    user_id: str
    parameters: Dict[str, Any]
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    progress: float = 0.0
    created_at: datetime = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    estimated_duration: Optional[int] = None  # en secondes
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()

class AsyncTaskQueue:
    """Gestionnaire de queue de tâches asynchrones"""
    
    def __init__(self):
        self.tasks: Dict[str, AsyncTask] = {}
        self.running_tasks: Dict[str, asyncio.Task] = {}
        self.max_concurrent_tasks = getattr(settings, 'MAX_CONCURRENT_TASKS', 3)
        self.task_handlers: Dict[str, Callable] = {}
        self.is_running = False
        
    async def initialize(self):
        """Initialise le gestionnaire de tâches"""
        logger.info("Gestionnaire de tâches asynchrones initialisé")
        self.is_running = True
        
        # Démarrer le worker de traitement
        asyncio.create_task(self._process_queue())
    
    def register_task_handler(self, task_type: str, handler: Callable):
        """Enregistre un gestionnaire pour un type de tâche"""
        self.task_handlers[task_type] = handler
        logger.info(f"Gestionnaire enregistré pour le type de tâche: {task_type}")
    
    async def submit_task(self, task_type: str, user_id: str, parameters: Dict[str, Any],
                         priority: TaskPriority = TaskPriority.NORMAL,
                         estimated_duration: Optional[int] = None) -> str:
        """Soumet une nouvelle tâche à la queue"""
        
        task_id = str(uuid.uuid4())
        
        task = AsyncTask(
            task_id=task_id,
            task_type=task_type,
            status=TaskStatus.PENDING,
            priority=priority,
            user_id=user_id,
            parameters=parameters,
            estimated_duration=estimated_duration
        )
        
        self.tasks[task_id] = task
        
        logger.info(f"Tâche soumise: {task_id} (type: {task_type}, priorité: {priority})")
        
        return task_id
    
    async def get_task_status(self, task_id: str) -> Optional[AsyncTask]:
        """Récupère le statut d'une tâche"""
        return self.tasks.get(task_id)
    
    async def get_user_tasks(self, user_id: str, status_filter: Optional[TaskStatus] = None) -> List[AsyncTask]:
        """Récupère les tâches d'un utilisateur"""
        user_tasks = [
            task for task in self.tasks.values()
            if task.user_id == user_id
        ]
        
        if status_filter:
            user_tasks = [task for task in user_tasks if task.status == status_filter]
        
        # Trier par date de création (plus récent en premier)
        user_tasks.sort(key=lambda t: t.created_at, reverse=True)
        
        return user_tasks
    
    async def cancel_task(self, task_id: str, user_id: str) -> bool:
        """Annule une tâche"""
        task = self.tasks.get(task_id)
        
        if not task or task.user_id != user_id:
            return False
        
        if task.status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]:
            return False
        
        # Annuler la tâche en cours d'exécution
        if task_id in self.running_tasks:
            self.running_tasks[task_id].cancel()
            del self.running_tasks[task_id]
        
        task.status = TaskStatus.CANCELLED
        task.completed_at = datetime.now()
        
        logger.info(f"Tâche annulée: {task_id}")
        
        return True
    
    async def _process_queue(self):
        """Traite la queue de tâches en continu"""
        while self.is_running:
            try:
                # Vérifier s'il y a de la place pour de nouvelles tâches
                if len(self.running_tasks) >= self.max_concurrent_tasks:
                    await asyncio.sleep(1)
                    continue
                
                # Trouver la prochaine tâche à traiter
                next_task = self._get_next_pending_task()
                
                if not next_task:
                    await asyncio.sleep(1)
                    continue
                
                # Démarrer la tâche
                await self._start_task(next_task)
                
            except Exception as e:
                logger.error(f"Erreur dans le processeur de queue: {e}")
                await asyncio.sleep(5)
    
    def _get_next_pending_task(self) -> Optional[AsyncTask]:
        """Trouve la prochaine tâche en attente selon la priorité"""
        pending_tasks = [
            task for task in self.tasks.values()
            if task.status == TaskStatus.PENDING
        ]
        
        if not pending_tasks:
            return None
        
        # Trier par priorité puis par date de création
        priority_order = {
            TaskPriority.URGENT: 0,
            TaskPriority.HIGH: 1,
            TaskPriority.NORMAL: 2,
            TaskPriority.LOW: 3
        }
        
        pending_tasks.sort(
            key=lambda t: (priority_order[t.priority], t.created_at)
        )
        
        return pending_tasks[0]
    
    async def _start_task(self, task: AsyncTask):
        """Démarre l'exécution d'une tâche"""
        task.status = TaskStatus.RUNNING
        task.started_at = datetime.now()
        
        # Vérifier qu'un gestionnaire existe pour ce type de tâche
        if task.task_type not in self.task_handlers:
            task.status = TaskStatus.FAILED
            task.error = f"Aucun gestionnaire pour le type de tâche: {task.task_type}"
            task.completed_at = datetime.now()
            logger.error(f"Tâche échouée: {task.task_id} - {task.error}")
            return
        
        # Créer et démarrer la tâche asyncio
        handler = self.task_handlers[task.task_type]
        asyncio_task = asyncio.create_task(
            self._execute_task(task, handler)
        )
        
        self.running_tasks[task.task_id] = asyncio_task
        
        logger.info(f"Tâche démarrée: {task.task_id}")
    
    async def _execute_task(self, task: AsyncTask, handler: Callable):
        """Exécute une tâche avec gestion d'erreurs"""
        try:
            # Créer un callback de progression
            async def update_progress(progress: float):
                task.progress = min(100.0, max(0.0, progress))
            
            # Exécuter le gestionnaire de tâche
            result = await handler(task.parameters, update_progress)
            
            # Marquer comme terminée
            task.status = TaskStatus.COMPLETED
            task.result = result
            task.progress = 100.0
            task.completed_at = datetime.now()
            
            logger.info(f"Tâche terminée avec succès: {task.task_id}")
            
        except asyncio.CancelledError:
            task.status = TaskStatus.CANCELLED
            task.completed_at = datetime.now()
            logger.info(f"Tâche annulée: {task.task_id}")
            
        except Exception as e:
            task.status = TaskStatus.FAILED
            task.error = str(e)
            task.completed_at = datetime.now()
            logger.error(f"Tâche échouée: {task.task_id} - {e}")
            
        finally:
            # Nettoyer la tâche en cours d'exécution
            if task.task_id in self.running_tasks:
                del self.running_tasks[task.task_id]
    
    async def get_queue_stats(self) -> Dict[str, Any]:
        """Récupère les statistiques de la queue"""
        status_counts = {}
        for status in TaskStatus:
            status_counts[status.value] = sum(
                1 for task in self.tasks.values()
                if task.status == status
            )
        
        # Calculer le temps d'attente moyen
        pending_tasks = [
            task for task in self.tasks.values()
            if task.status == TaskStatus.PENDING
        ]
        
        avg_wait_time = 0
        if pending_tasks:
            total_wait = sum(
                (datetime.now() - task.created_at).total_seconds()
                for task in pending_tasks
            )
            avg_wait_time = total_wait / len(pending_tasks)
        
        return {
            "total_tasks": len(self.tasks),
            "running_tasks": len(self.running_tasks),
            "max_concurrent": self.max_concurrent_tasks,
            "status_counts": status_counts,
            "avg_wait_time_seconds": round(avg_wait_time, 2),
            "registered_handlers": list(self.task_handlers.keys()),
            "is_running": self.is_running
        }
    
    async def cleanup_old_tasks(self, max_age_hours: int = 24):
        """Nettoie les anciennes tâches terminées"""
        cutoff_time = datetime.now() - timedelta(hours=max_age_hours)
        
        tasks_to_remove = [
            task_id for task_id, task in self.tasks.items()
            if task.status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]
            and task.completed_at and task.completed_at < cutoff_time
        ]
        
        for task_id in tasks_to_remove:
            del self.tasks[task_id]
        
        if tasks_to_remove:
            logger.info(f"Nettoyage: {len(tasks_to_remove)} anciennes tâches supprimées")
        
        return len(tasks_to_remove)
    
    async def shutdown(self):
        """Arrête proprement le gestionnaire de tâches"""
        logger.info("Arrêt du gestionnaire de tâches...")
        
        self.is_running = False
        
        # Annuler toutes les tâches en cours
        for task_id, asyncio_task in self.running_tasks.items():
            asyncio_task.cancel()
            
            # Marquer la tâche comme annulée
            if task_id in self.tasks:
                self.tasks[task_id].status = TaskStatus.CANCELLED
                self.tasks[task_id].completed_at = datetime.now()
        
        # Attendre que toutes les tâches se terminent
        if self.running_tasks:
            await asyncio.gather(*self.running_tasks.values(), return_exceptions=True)
        
        logger.info("Gestionnaire de tâches arrêté")

# Instance globale
task_queue = AsyncTaskQueue()

# Gestionnaires de tâches spécifiques

async def handle_face_simulation_task(parameters: Dict[str, Any], 
                                    update_progress: Callable[[float], None]) -> Dict[str, Any]:
    """Gestionnaire pour les simulations FACE lourdes"""
    from services.face_service import face_service
    
    try:
        await update_progress(10.0)
        
        # Simulation avec Track A réel (plus lente)
        simulation_data = parameters.get('simulation_data', {})
        user_id = parameters.get('user_id', 'system')
        
        await update_progress(30.0)
        
        # Exécuter la simulation
        result = await face_service.simulate_restaurant_costs(simulation_data, user_id)
        
        await update_progress(80.0)
        
        # Ajouter des calculs supplémentaires pour les gros volumes
        if parameters.get('detailed_analysis', False):
            # Simulation de calculs supplémentaires
            await asyncio.sleep(2)  # Simule des calculs complexes
            
            result['detailed_analysis'] = {
                'roi_analysis': 'Analyse ROI détaillée',
                'risk_assessment': 'Évaluation des risques',
                'market_comparison': 'Comparaison marché'
            }
        
        await update_progress(100.0)
        
        return result
        
    except Exception as e:
        logger.error(f"Erreur dans la tâche de simulation FACE: {e}")
        raise

async def handle_batch_export_task(parameters: Dict[str, Any],
                                 update_progress: Callable[[float], None]) -> Dict[str, Any]:
    """Gestionnaire pour les exports en lot"""
    from services.face_service import face_service
    
    try:
        simulation_ids = parameters.get('simulation_ids', [])
        export_format = parameters.get('format', 'pdf')
        user_id = parameters.get('user_id', 'system')
        
        if not simulation_ids:
            raise ValueError("Aucune simulation à exporter")
        
        exported_files = []
        total_simulations = len(simulation_ids)
        
        for i, simulation_id in enumerate(simulation_ids):
            try:
                # Exporter chaque simulation
                export_result = await face_service.export_simulation(
                    simulation_id, export_format, user_id
                )
                
                exported_files.append(export_result)
                
                # Mettre à jour le progrès
                progress = ((i + 1) / total_simulations) * 100
                await update_progress(progress)
                
                # Petite pause pour éviter la surcharge
                await asyncio.sleep(0.1)
                
            except Exception as e:
                logger.warning(f"Erreur export simulation {simulation_id}: {e}")
                continue
        
        return {
            'exported_files': exported_files,
            'total_requested': total_simulations,
            'total_exported': len(exported_files),
            'format': export_format
        }
        
    except Exception as e:
        logger.error(f"Erreur dans la tâche d'export en lot: {e}")
        raise
