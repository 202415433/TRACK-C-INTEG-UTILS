"""
Tests d'infrastructure pour INTEGRATION-HUB
Tests de connectivité réseau, IP publique et performance
"""

import asyncio
import aiohttp
import time
import socket
import psutil
import requests
from typing import Dict, List, Any
import logging
from datetime import datetime
import json

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import settings

logger = logging.getLogger(__name__)

class InfrastructureTests:
    """Tests d'infrastructure et performance"""
    
    def __init__(self):
        self.base_url = f"http://{settings.HOST}:{settings.PORT}"
        self.results = {}
        
    async def run_all_tests(self) -> Dict[str, Any]:
        """Exécute tous les tests d'infrastructure"""
        logger.info("🧪 Début des tests d'infrastructure")
        
        self.results = {
            "timestamp": datetime.now().isoformat(),
            "server_config": {
                "host": settings.HOST,
                "port": settings.PORT,
                "debug": settings.DEBUG
            },
            "tests": {}
        }
        
        # Tests de connectivité
        self.results["tests"]["connectivity"] = await self.test_connectivity()
        
        # Tests de performance
        self.results["tests"]["performance"] = await self.test_performance()
        
        # Tests d'authentification
        self.results["tests"]["authentication"] = await self.test_authentication()
        
        # Tests de rate limiting
        self.results["tests"]["rate_limiting"] = await self.test_rate_limiting()
        
        # Tests des endpoints
        self.results["tests"]["endpoints"] = await self.test_endpoints()
        
        # Tests système
        self.results["tests"]["system"] = await self.test_system_resources()
        
        # Résumé
        self.results["summary"] = self._generate_summary()
        
        logger.info("✅ Tests d'infrastructure terminés")
        return self.results
    
    async def test_connectivity(self) -> Dict[str, Any]:
        """Tests de connectivité réseau"""
        logger.info("🌐 Tests de connectivité réseau")
        
        results = {
            "network_interfaces": self._get_network_interfaces(),
            "port_binding": self._test_port_binding(),
            "external_access": await self._test_external_access(),
            "dns_resolution": self._test_dns_resolution()
        }
        
        return results
    
    def _get_network_interfaces(self) -> List[Dict[str, str]]:
        """Récupère les interfaces réseau disponibles"""
        interfaces = []
        
        try:
            for interface, addrs in psutil.net_if_addrs().items():
                for addr in addrs:
                    if addr.family == socket.AF_INET:  # IPv4
                        interfaces.append({
                            "interface": interface,
                            "ip": addr.address,
                            "netmask": addr.netmask,
                            "broadcast": addr.broadcast
                        })
        except Exception as e:
            logger.error(f"Erreur récupération interfaces: {e}")
        
        return interfaces
    
    def _test_port_binding(self) -> Dict[str, Any]:
        """Teste la liaison du port"""
        try:
            # Tester si le port est ouvert
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex((settings.HOST, settings.PORT))
            sock.close()
            
            return {
                "port": settings.PORT,
                "host": settings.HOST,
                "accessible": result == 0,
                "status": "success" if result == 0 else "failed"
            }
        except Exception as e:
            return {
                "port": settings.PORT,
                "host": settings.HOST,
                "accessible": False,
                "status": "error",
                "error": str(e)
            }
    
    async def _test_external_access(self) -> Dict[str, Any]:
        """Teste l'accès externe (IP publique)"""
        try:
            # Tester l'accès via localhost
            async with aiohttp.ClientSession() as session:
                start_time = time.time()
                async with session.get(f"http://localhost:{settings.PORT}/health") as response:
                    response_time = time.time() - start_time
                    
                    return {
                        "localhost_access": True,
                        "status_code": response.status,
                        "response_time": response_time,
                        "headers": dict(response.headers)
                    }
        except Exception as e:
            return {
                "localhost_access": False,
                "error": str(e)
            }
    
    def _test_dns_resolution(self) -> Dict[str, Any]:
        """Teste la résolution DNS"""
        try:
            hostname = socket.gethostname()
            local_ip = socket.gethostbyname(hostname)
            
            return {
                "hostname": hostname,
                "local_ip": local_ip,
                "status": "success"
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    async def test_performance(self) -> Dict[str, Any]:
        """Tests de performance"""
        logger.info("⚡ Tests de performance")
        
        results = {
            "response_times": await self._test_response_times(),
            "concurrent_requests": await self._test_concurrent_requests(),
            "memory_usage": self._get_memory_usage(),
            "cpu_usage": self._get_cpu_usage()
        }
        
        return results
    
    async def _test_response_times(self) -> Dict[str, Any]:
        """Teste les temps de réponse"""
        endpoints = [
            "/",
            "/health",
            "/tracks/status",
            "/docs"
        ]
        
        results = {}
        
        async with aiohttp.ClientSession() as session:
            for endpoint in endpoints:
                times = []
                
                # 10 requêtes par endpoint
                for _ in range(10):
                    try:
                        start_time = time.time()
                        async with session.get(f"http://localhost:{settings.PORT}{endpoint}") as response:
                            response_time = time.time() - start_time
                            times.append(response_time)
                    except Exception as e:
                        logger.error(f"Erreur test endpoint {endpoint}: {e}")
                
                if times:
                    results[endpoint] = {
                        "avg_response_time": sum(times) / len(times),
                        "min_response_time": min(times),
                        "max_response_time": max(times),
                        "requests_count": len(times)
                    }
        
        return results
    
    async def _test_concurrent_requests(self) -> Dict[str, Any]:
        """Teste les requêtes concurrentes"""
        concurrent_levels = [1, 5, 10, 20]
        results = {}
        
        async with aiohttp.ClientSession() as session:
            for level in concurrent_levels:
                start_time = time.time()
                
                # Créer des tâches concurrentes
                tasks = []
                for _ in range(level):
                    task = session.get(f"http://localhost:{settings.PORT}/health")
                    tasks.append(task)
                
                try:
                    responses = await asyncio.gather(*tasks, return_exceptions=True)
                    total_time = time.time() - start_time
                    
                    success_count = sum(1 for r in responses if not isinstance(r, Exception))
                    
                    results[f"concurrent_{level}"] = {
                        "total_requests": level,
                        "successful_requests": success_count,
                        "total_time": total_time,
                        "requests_per_second": level / total_time if total_time > 0 else 0,
                        "success_rate": success_count / level * 100
                    }
                    
                except Exception as e:
                    results[f"concurrent_{level}"] = {
                        "error": str(e)
                    }
        
        return results
    
    def _get_memory_usage(self) -> Dict[str, Any]:
        """Récupère l'utilisation mémoire"""
        try:
            memory = psutil.virtual_memory()
            return {
                "total_gb": round(memory.total / (1024**3), 2),
                "available_gb": round(memory.available / (1024**3), 2),
                "used_gb": round(memory.used / (1024**3), 2),
                "percentage": memory.percent
            }
        except Exception as e:
            return {"error": str(e)}
    
    def _get_cpu_usage(self) -> Dict[str, Any]:
        """Récupère l'utilisation CPU"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            
            return {
                "usage_percent": cpu_percent,
                "cpu_count": cpu_count,
                "load_average": psutil.getloadavg() if hasattr(psutil, 'getloadavg') else None
            }
        except Exception as e:
            return {"error": str(e)}
    
    async def test_authentication(self) -> Dict[str, Any]:
        """Tests d'authentification"""
        logger.info("🔐 Tests d'authentification")
        
        results = {}
        
        async with aiohttp.ClientSession() as session:
            # Test de login
            login_data = {
                "username": "admin",
                "password": "admin123"
            }
            
            try:
                async with session.post(
                    f"http://localhost:{settings.PORT}/auth/login",
                    json=login_data
                ) as response:
                    if response.status == 200:
                        token_data = await response.json()
                        results["login"] = {
                            "status": "success",
                            "has_access_token": "access_token" in token_data,
                            "has_refresh_token": "refresh_token" in token_data
                        }
                        
                        # Test d'accès avec token
                        if "access_token" in token_data:
                            headers = {"Authorization": f"Bearer {token_data['access_token']}"}
                            
                            async with session.get(
                                f"http://localhost:{settings.PORT}/auth/me",
                                headers=headers
                            ) as auth_response:
                                results["token_validation"] = {
                                    "status": "success" if auth_response.status == 200 else "failed",
                                    "status_code": auth_response.status
                                }
                    else:
                        results["login"] = {
                            "status": "failed",
                            "status_code": response.status
                        }
                        
            except Exception as e:
                results["login"] = {
                    "status": "error",
                    "error": str(e)
                }
        
        return results
    
    async def test_rate_limiting(self) -> Dict[str, Any]:
        """Tests de rate limiting"""
        logger.info("🚦 Tests de rate limiting")
        
        results = {}
        
        async with aiohttp.ClientSession() as session:
            # Faire plusieurs requêtes rapidement
            requests_count = 15  # Plus que la limite par défaut
            responses = []
            
            start_time = time.time()
            
            for i in range(requests_count):
                try:
                    async with session.get(f"http://localhost:{settings.PORT}/health") as response:
                        responses.append({
                            "request_number": i + 1,
                            "status_code": response.status,
                            "headers": dict(response.headers)
                        })
                except Exception as e:
                    responses.append({
                        "request_number": i + 1,
                        "error": str(e)
                    })
            
            total_time = time.time() - start_time
            
            # Analyser les réponses
            success_responses = [r for r in responses if r.get("status_code") == 200]
            rate_limited_responses = [r for r in responses if r.get("status_code") == 429]
            
            results = {
                "total_requests": requests_count,
                "successful_requests": len(success_responses),
                "rate_limited_requests": len(rate_limited_responses),
                "total_time": total_time,
                "rate_limiting_active": len(rate_limited_responses) > 0
            }
        
        return results
    
    async def test_endpoints(self) -> Dict[str, Any]:
        """Tests des endpoints principaux"""
        logger.info("🔗 Tests des endpoints")
        
        endpoints = {
            "GET /": {"method": "GET", "auth": False},
            "GET /health": {"method": "GET", "auth": False},
            "GET /tracks/status": {"method": "GET", "auth": False},
            "GET /docs": {"method": "GET", "auth": False},
            "GET /auth/test-tokens": {"method": "GET", "auth": False},
            "GET /api/v1/face/health": {"method": "GET", "auth": False},
            "GET /api/v1/mapaq/health": {"method": "GET", "auth": False},
            "GET /api/v1/integration/health": {"method": "GET", "auth": False}
        }
        
        results = {}
        
        async with aiohttp.ClientSession() as session:
            for endpoint, config in endpoints.items():
                try:
                    method = config["method"]
                    url = f"http://localhost:{settings.PORT}{endpoint.split(' ')[1]}"
                    
                    if method == "GET":
                        async with session.get(url) as response:
                            results[endpoint] = {
                                "status_code": response.status,
                                "accessible": response.status < 500,
                                "response_time": response.headers.get("X-Process-Time", "unknown")
                            }
                            
                except Exception as e:
                    results[endpoint] = {
                        "status_code": None,
                        "accessible": False,
                        "error": str(e)
                    }
        
        return results
    
    async def test_system_resources(self) -> Dict[str, Any]:
        """Tests des ressources système"""
        logger.info("💻 Tests des ressources système")
        
        return {
            "disk_usage": self._get_disk_usage(),
            "network_io": self._get_network_io(),
            "process_info": self._get_process_info()
        }
    
    def _get_disk_usage(self) -> Dict[str, Any]:
        """Récupère l'utilisation disque"""
        try:
            disk = psutil.disk_usage('.')
            return {
                "total_gb": round(disk.total / (1024**3), 2),
                "used_gb": round(disk.used / (1024**3), 2),
                "free_gb": round(disk.free / (1024**3), 2),
                "percentage": round((disk.used / disk.total) * 100, 2)
            }
        except Exception as e:
            return {"error": str(e)}
    
    def _get_network_io(self) -> Dict[str, Any]:
        """Récupère les statistiques réseau"""
        try:
            net_io = psutil.net_io_counters()
            return {
                "bytes_sent": net_io.bytes_sent,
                "bytes_recv": net_io.bytes_recv,
                "packets_sent": net_io.packets_sent,
                "packets_recv": net_io.packets_recv
            }
        except Exception as e:
            return {"error": str(e)}
    
    def _get_process_info(self) -> Dict[str, Any]:
        """Récupère les informations du processus"""
        try:
            process = psutil.Process()
            return {
                "pid": process.pid,
                "memory_mb": round(process.memory_info().rss / (1024**2), 2),
                "cpu_percent": process.cpu_percent(),
                "num_threads": process.num_threads(),
                "create_time": datetime.fromtimestamp(process.create_time()).isoformat()
            }
        except Exception as e:
            return {"error": str(e)}
    
    def _generate_summary(self) -> Dict[str, Any]:
        """Génère un résumé des tests"""
        total_tests = 0
        passed_tests = 0
        
        for category, tests in self.results["tests"].items():
            if isinstance(tests, dict):
                for test_name, test_result in tests.items():
                    total_tests += 1
                    
                    # Déterminer si le test a réussi
                    if isinstance(test_result, dict):
                        if test_result.get("status") == "success":
                            passed_tests += 1
                        elif test_result.get("accessible") is True:
                            passed_tests += 1
                        elif test_result.get("status_code") == 200:
                            passed_tests += 1
        
        return {
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "failed_tests": total_tests - passed_tests,
            "success_rate": round((passed_tests / total_tests) * 100, 2) if total_tests > 0 else 0,
            "overall_status": "PASS" if passed_tests == total_tests else "PARTIAL" if passed_tests > 0 else "FAIL"
        }

# Fonction utilitaire pour exécuter les tests
async def run_infrastructure_tests() -> Dict[str, Any]:
    """Exécute tous les tests d'infrastructure"""
    tester = InfrastructureTests()
    return await tester.run_all_tests()

# Script principal
if __name__ == "__main__":
    print("🧪 INTEGRATION-HUB - Tests d'Infrastructure")
    print("=" * 50)
    
    async def main():
        results = await run_infrastructure_tests()
        
        print("\n📊 RÉSULTATS DES TESTS")
        print("=" * 30)
        
        summary = results.get("summary", {})
        print(f"Tests totaux: {summary.get('total_tests', 0)}")
        print(f"Tests réussis: {summary.get('passed_tests', 0)}")
        print(f"Tests échoués: {summary.get('failed_tests', 0)}")
        print(f"Taux de réussite: {summary.get('success_rate', 0)}%")
        print(f"Statut global: {summary.get('overall_status', 'UNKNOWN')}")
        
        # Sauvegarder les résultats
        with open("test_results.json", "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"\n📄 Résultats détaillés sauvegardés dans: test_results.json")
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n⏹️ Tests interrompus par l'utilisateur")
    except Exception as e:
        print(f"\n❌ Erreur lors des tests: {e}")
