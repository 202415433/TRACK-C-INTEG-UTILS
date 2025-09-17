"""
Testeur de charge et monitoring pour Track-C Integration
Tests de performance et surveillance en temps réel
"""

import asyncio
import aiohttp
import time
import json
import statistics
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, asdict
from concurrent.futures import ThreadPoolExecutor
import threading
import random


@dataclass
class LoadTestConfig:
    """Configuration pour les tests de charge"""
    base_url: str = "http://127.0.0.1:8000"
    concurrent_users: int = 10
    test_duration: int = 60  # secondes
    ramp_up_time: int = 10   # secondes
    endpoints: List[Dict[str, Any]] = None
    
    def __post_init__(self):
        if self.endpoints is None:
            self.endpoints = [
                {"path": "/api/health", "method": "GET", "weight": 10},
                {"path": "/api/dashboard/stats", "method": "GET", "weight": 20},
                {"path": "/dashboard", "method": "GET", "weight": 15},
                {"path": "/simulate", "method": "GET", "weight": 10},
                {"path": "/predict", "method": "GET", "weight": 10},
                {
                    "path": "/api/simulate", 
                    "method": "POST", 
                    "weight": 20,
                    "data": {
                        "project_type": "web_development",
                        "duration": 12,
                        "budget": 75000,
                        "risk_level": "medium",
                        "team_size": 8,
                        "location": "Montreal, QC"
                    }
                },
                {
                    "path": "/api/predict",
                    "method": "POST", 
                    "weight": 15,
                    "data": {
                        "incidents_count": 2,
                        "team_experience": 6,
                        "project_type": "web_development",
                        "complexity": 7,
                        "budget": 95000,
                        "region": "north_america",
                        "regulatory_constraints": "PIPEDA, Loi 25"
                    }
                }
            ]


@dataclass
class RequestResult:
    """Résultat d'une requête de test"""
    endpoint: str
    method: str
    status_code: int
    response_time: float
    timestamp: datetime
    success: bool
    error_message: Optional[str] = None
    response_size: int = 0


@dataclass
class LoadTestResults:
    """Résultats complets d'un test de charge"""
    config: LoadTestConfig
    start_time: datetime
    end_time: datetime
    total_requests: int
    successful_requests: int
    failed_requests: int
    avg_response_time: float
    min_response_time: float
    max_response_time: float
    percentile_95: float
    percentile_99: float
    requests_per_second: float
    error_rate: float
    endpoint_stats: Dict[str, Dict[str, Any]]
    errors: List[Dict[str, Any]]


class LoadTestRunner:
    """Exécuteur de tests de charge"""
    
    def __init__(self, config: LoadTestConfig):
        self.config = config
        self.results: List[RequestResult] = []
        self.running = False
        self._lock = threading.Lock()
    
    async def _make_request(self, session: aiohttp.ClientSession, endpoint: Dict[str, Any]) -> RequestResult:
        """Effectue une requête HTTP"""
        url = f"{self.config.base_url}{endpoint['path']}"
        method = endpoint['method'].upper()
        data = endpoint.get('data')
        
        start_time = time.time()
        timestamp = datetime.now()
        
        try:
            if method == 'GET':
                async with session.get(url) as response:
                    content = await response.read()
                    response_time = time.time() - start_time
                    
                    return RequestResult(
                        endpoint=endpoint['path'],
                        method=method,
                        status_code=response.status,
                        response_time=response_time,
                        timestamp=timestamp,
                        success=200 <= response.status < 400,
                        response_size=len(content)
                    )
            
            elif method == 'POST':
                headers = {'Content-Type': 'application/json'}
                async with session.post(url, json=data, headers=headers) as response:
                    content = await response.read()
                    response_time = time.time() - start_time
                    
                    return RequestResult(
                        endpoint=endpoint['path'],
                        method=method,
                        status_code=response.status,
                        response_time=response_time,
                        timestamp=timestamp,
                        success=200 <= response.status < 400,
                        response_size=len(content)
                    )
        
        except Exception as e:
            response_time = time.time() - start_time
            return RequestResult(
                endpoint=endpoint['path'],
                method=method,
                status_code=0,
                response_time=response_time,
                timestamp=timestamp,
                success=False,
                error_message=str(e)
            )
    
    def _select_endpoint(self) -> Dict[str, Any]:
        """Sélectionne un endpoint basé sur les poids"""
        total_weight = sum(ep['weight'] for ep in self.config.endpoints)
        random_weight = random.randint(1, total_weight)
        
        current_weight = 0
        for endpoint in self.config.endpoints:
            current_weight += endpoint['weight']
            if random_weight <= current_weight:
                return endpoint
        
        return self.config.endpoints[0]  # Fallback
    
    async def _user_simulation(self, user_id: int, session: aiohttp.ClientSession):
        """Simule le comportement d'un utilisateur"""
        user_start_delay = (user_id * self.config.ramp_up_time) / self.config.concurrent_users
        await asyncio.sleep(user_start_delay)
        
        end_time = time.time() + self.config.test_duration
        
        while time.time() < end_time and self.running:
            endpoint = self._select_endpoint()
            result = await self._make_request(session, endpoint)
            
            with self._lock:
                self.results.append(result)
            
            # Pause aléatoire entre les requêtes (1-3 secondes)
            await asyncio.sleep(random.uniform(1, 3))
    
    async def run_load_test(self) -> LoadTestResults:
        """Exécute le test de charge"""
        print(f"🚀 Démarrage du test de charge...")
        print(f"   - Utilisateurs concurrents: {self.config.concurrent_users}")
        print(f"   - Durée: {self.config.test_duration}s")
        print(f"   - Endpoints: {len(self.config.endpoints)}")
        
        self.running = True
        self.results = []
        start_time = datetime.now()
        
        # Configuration de la session HTTP
        timeout = aiohttp.ClientTimeout(total=30)
        connector = aiohttp.TCPConnector(limit=100, limit_per_host=50)
        
        async with aiohttp.ClientSession(timeout=timeout, connector=connector) as session:
            # Créer les tâches pour simuler les utilisateurs
            tasks = [
                self._user_simulation(user_id, session)
                for user_id in range(self.config.concurrent_users)
            ]
            
            # Attendre la fin de toutes les tâches
            await asyncio.gather(*tasks, return_exceptions=True)
        
        self.running = False
        end_time = datetime.now()
        
        return self._analyze_results(start_time, end_time)
    
    def _analyze_results(self, start_time: datetime, end_time: datetime) -> LoadTestResults:
        """Analyse les résultats du test"""
        if not self.results:
            return LoadTestResults(
                config=self.config,
                start_time=start_time,
                end_time=end_time,
                total_requests=0,
                successful_requests=0,
                failed_requests=0,
                avg_response_time=0,
                min_response_time=0,
                max_response_time=0,
                percentile_95=0,
                percentile_99=0,
                requests_per_second=0,
                error_rate=0,
                endpoint_stats={},
                errors=[]
            )
        
        # Statistiques globales
        total_requests = len(self.results)
        successful_requests = sum(1 for r in self.results if r.success)
        failed_requests = total_requests - successful_requests
        
        response_times = [r.response_time for r in self.results]
        avg_response_time = statistics.mean(response_times)
        min_response_time = min(response_times)
        max_response_time = max(response_times)
        
        # Percentiles
        percentile_95 = statistics.quantiles(response_times, n=20)[18] if len(response_times) > 1 else 0
        percentile_99 = statistics.quantiles(response_times, n=100)[98] if len(response_times) > 1 else 0
        
        # Requêtes par seconde
        duration = (end_time - start_time).total_seconds()
        requests_per_second = total_requests / duration if duration > 0 else 0
        
        # Taux d'erreur
        error_rate = failed_requests / total_requests if total_requests > 0 else 0
        
        # Statistiques par endpoint
        endpoint_stats = {}
        for endpoint_config in self.config.endpoints:
            endpoint_path = endpoint_config['path']
            endpoint_results = [r for r in self.results if r.endpoint == endpoint_path]
            
            if endpoint_results:
                endpoint_response_times = [r.response_time for r in endpoint_results]
                endpoint_successful = sum(1 for r in endpoint_results if r.success)
                
                endpoint_stats[endpoint_path] = {
                    'total_requests': len(endpoint_results),
                    'successful_requests': endpoint_successful,
                    'failed_requests': len(endpoint_results) - endpoint_successful,
                    'avg_response_time': statistics.mean(endpoint_response_times),
                    'min_response_time': min(endpoint_response_times),
                    'max_response_time': max(endpoint_response_times),
                    'error_rate': (len(endpoint_results) - endpoint_successful) / len(endpoint_results)
                }
        
        # Erreurs
        errors = []
        for result in self.results:
            if not result.success:
                errors.append({
                    'endpoint': result.endpoint,
                    'method': result.method,
                    'status_code': result.status_code,
                    'error_message': result.error_message,
                    'timestamp': result.timestamp.isoformat()
                })
        
        return LoadTestResults(
            config=self.config,
            start_time=start_time,
            end_time=end_time,
            total_requests=total_requests,
            successful_requests=successful_requests,
            failed_requests=failed_requests,
            avg_response_time=avg_response_time,
            min_response_time=min_response_time,
            max_response_time=max_response_time,
            percentile_95=percentile_95,
            percentile_99=percentile_99,
            requests_per_second=requests_per_second,
            error_rate=error_rate,
            endpoint_stats=endpoint_stats,
            errors=errors[:50]  # Limiter à 50 erreurs
        )


class PerformanceMonitoringService:
    """Service de monitoring des performances en temps réel"""
    
    def __init__(self):
        self.metrics_history = []
        self.alerts = []
        self.monitoring = False
        self._lock = threading.Lock()
    
    async def start_monitoring(self, interval: int = 30, duration: int = 300):
        """Démarre le monitoring (durée en secondes)"""
        print(f"📊 Démarrage du monitoring des performances...")
        print(f"   - Intervalle: {interval}s")
        print(f"   - Durée: {duration}s")
        
        self.monitoring = True
        end_time = time.time() + duration
        
        while time.time() < end_time and self.monitoring:
            metrics = await self._collect_metrics()
            
            with self._lock:
                self.metrics_history.append(metrics)
                # Garder seulement les 1000 dernières métriques
                if len(self.metrics_history) > 1000:
                    self.metrics_history = self.metrics_history[-1000:]
            
            # Vérifier les alertes
            self._check_alerts(metrics)
            
            await asyncio.sleep(interval)
        
        self.monitoring = False
        print("✅ Monitoring terminé")
    
    async def _collect_metrics(self) -> Dict[str, Any]:
        """Collecte les métriques système"""
        timestamp = datetime.now()
        
        # Test de santé rapide
        health_check_time = await self._quick_health_check()
        
        # Métriques de base
        metrics = {
            'timestamp': timestamp.isoformat(),
            'health_check_time': health_check_time,
            'memory_usage': self._get_memory_usage(),
            'cpu_usage': self._get_cpu_usage(),
            'active_connections': self._get_active_connections()
        }
        
        return metrics
    
    async def _quick_health_check(self) -> float:
        """Effectue un test de santé rapide"""
        start_time = time.time()
        
        try:
            timeout = aiohttp.ClientTimeout(total=5)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get("http://127.0.0.1:8000/api/health") as response:
                    await response.read()
                    return time.time() - start_time
        except:
            return -1  # Erreur
    
    def _get_memory_usage(self) -> float:
        """Obtient l'utilisation mémoire (simulation)"""
        import psutil
        try:
            return psutil.virtual_memory().percent
        except:
            return random.uniform(20, 80)  # Simulation
    
    def _get_cpu_usage(self) -> float:
        """Obtient l'utilisation CPU (simulation)"""
        import psutil
        try:
            return psutil.cpu_percent(interval=1)
        except:
            return random.uniform(10, 60)  # Simulation
    
    def _get_active_connections(self) -> int:
        """Obtient le nombre de connexions actives (simulation)"""
        return random.randint(5, 50)  # Simulation
    
    def _check_alerts(self, metrics: Dict[str, Any]):
        """Vérifie et génère des alertes"""
        alerts = []
        
        # Alerte temps de réponse
        if metrics['health_check_time'] > 2.0:
            alerts.append({
                'type': 'high_response_time',
                'message': f"Temps de réponse élevé: {metrics['health_check_time']:.2f}s",
                'severity': 'warning',
                'timestamp': metrics['timestamp']
            })
        
        # Alerte mémoire
        if metrics['memory_usage'] > 85:
            alerts.append({
                'type': 'high_memory_usage',
                'message': f"Utilisation mémoire élevée: {metrics['memory_usage']:.1f}%",
                'severity': 'critical',
                'timestamp': metrics['timestamp']
            })
        
        # Alerte CPU
        if metrics['cpu_usage'] > 80:
            alerts.append({
                'type': 'high_cpu_usage',
                'message': f"Utilisation CPU élevée: {metrics['cpu_usage']:.1f}%",
                'severity': 'warning',
                'timestamp': metrics['timestamp']
            })
        
        # Alerte santé
        if metrics['health_check_time'] == -1:
            alerts.append({
                'type': 'health_check_failed',
                'message': "Échec du test de santé",
                'severity': 'critical',
                'timestamp': metrics['timestamp']
            })
        
        with self._lock:
            self.alerts.extend(alerts)
            # Garder seulement les 100 dernières alertes
            if len(self.alerts) > 100:
                self.alerts = self.alerts[-100:]
    
    def get_monitoring_report(self) -> Dict[str, Any]:
        """Génère un rapport de monitoring"""
        with self._lock:
            if not self.metrics_history:
                return {'error': 'Aucune donnée de monitoring disponible'}
            
            # Calculer les moyennes
            avg_response_time = statistics.mean([
                m['health_check_time'] for m in self.metrics_history 
                if m['health_check_time'] > 0
            ]) if any(m['health_check_time'] > 0 for m in self.metrics_history) else 0
            
            avg_memory = statistics.mean([m['memory_usage'] for m in self.metrics_history])
            avg_cpu = statistics.mean([m['cpu_usage'] for m in self.metrics_history])
            
            # Alertes récentes
            recent_alerts = [a for a in self.alerts if 
                           datetime.fromisoformat(a['timestamp']) > datetime.now() - timedelta(hours=1)]
            
            return {
                'monitoring_period': {
                    'start': self.metrics_history[0]['timestamp'],
                    'end': self.metrics_history[-1]['timestamp'],
                    'data_points': len(self.metrics_history)
                },
                'performance_summary': {
                    'avg_response_time': avg_response_time,
                    'avg_memory_usage': avg_memory,
                    'avg_cpu_usage': avg_cpu
                },
                'alerts_summary': {
                    'total_alerts': len(self.alerts),
                    'recent_alerts': len(recent_alerts),
                    'critical_alerts': len([a for a in recent_alerts if a['severity'] == 'critical'])
                },
                'recent_alerts': recent_alerts[-10:],  # 10 dernières alertes
                'metrics_trend': self.metrics_history[-20:]  # 20 derniers points
            }


class LoadTestManager:
    """Gestionnaire principal des tests de charge"""
    
    def __init__(self):
        self.monitoring_service = PerformanceMonitoringService()
        self.test_results_history = []
    
    async def run_comprehensive_test(self, 
                                   test_configs: Optional[List[LoadTestConfig]] = None) -> Dict[str, Any]:
        """Exécute une série complète de tests"""
        if test_configs is None:
            test_configs = [
                LoadTestConfig(concurrent_users=5, test_duration=30),   # Test léger
                LoadTestConfig(concurrent_users=10, test_duration=60),  # Test moyen
                LoadTestConfig(concurrent_users=20, test_duration=90),  # Test intensif
            ]
        
        print("🧪 TESTS DE CHARGE COMPLETS")
        print("=" * 40)
        
        all_results = []
        
        for i, config in enumerate(test_configs, 1):
            print(f"\n📊 Test {i}/{len(test_configs)}")
            
            runner = LoadTestRunner(config)
            results = await runner.run_load_test()
            all_results.append(results)
            
            # Pause entre les tests
            if i < len(test_configs):
                print("⏸️  Pause de 30s entre les tests...")
                await asyncio.sleep(30)
        
        # Sauvegarder l'historique
        self.test_results_history.extend(all_results)
        
        return {
            'test_summary': {
                'total_tests': len(all_results),
                'test_date': datetime.now().isoformat(),
                'overall_success_rate': statistics.mean([
                    r.successful_requests / r.total_requests 
                    for r in all_results if r.total_requests > 0
                ]) if all_results else 0
            },
            'individual_results': [asdict(result) for result in all_results],
            'recommendations': self._generate_load_test_recommendations(all_results)
        }
    
    def _generate_load_test_recommendations(self, results: List[LoadTestResults]) -> List[str]:
        """Génère des recommandations basées sur les tests"""
        recommendations = []
        
        if not results:
            return ["Aucun test effectué"]
        
        # Analyser les temps de réponse
        avg_response_times = [r.avg_response_time for r in results]
        max_avg_response_time = max(avg_response_times)
        
        if max_avg_response_time > 2.0:
            recommendations.append(
                f"Temps de réponse moyen élevé ({max_avg_response_time:.2f}s). "
                "Optimiser les requêtes lentes et augmenter la mise en cache."
            )
        
        # Analyser les taux d'erreur
        error_rates = [r.error_rate for r in results]
        max_error_rate = max(error_rates)
        
        if max_error_rate > 0.05:
            recommendations.append(
                f"Taux d'erreur élevé ({max_error_rate:.1%}). "
                "Vérifier la stabilité des endpoints et la gestion des erreurs."
            )
        
        # Analyser la scalabilité
        rps_values = [r.requests_per_second for r in results]
        if len(rps_values) > 1:
            rps_decline = (rps_values[0] - rps_values[-1]) / rps_values[0]
            if rps_decline > 0.3:
                recommendations.append(
                    "Dégradation des performances avec l'augmentation de la charge. "
                    "Considérer l'optimisation de l'architecture."
                )
        
        if not recommendations:
            recommendations.append(
                "Performances satisfaisantes sous charge. Continuer le monitoring."
            )
        
        return recommendations


# Instance globale
load_test_manager = LoadTestManager()
