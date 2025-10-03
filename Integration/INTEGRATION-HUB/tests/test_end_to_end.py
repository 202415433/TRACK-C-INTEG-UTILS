"""
Tests End-to-End complets pour Track A - FACE
Validation complète du workflow utilisateur et des performances
"""

import asyncio
import aiohttp
import json
import time
import logging
from typing import Dict, Any, List
from datetime import datetime
import statistics

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EndToEndTestSuite:
    """Suite de tests end-to-end pour FACE"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = None
        self.admin_token = None
        self.user_token = None
        self.test_results = {}
        self.performance_metrics = {}
        
    async def run_complete_test_suite(self) -> Dict[str, Any]:
        """Exécute la suite complète de tests end-to-end"""
        logger.info("🧪 DÉBUT DES TESTS END-TO-END COMPLETS")
        
        start_time = time.time()
        
        results = {
            "test_suite": "End-to-End Track A - FACE",
            "started_at": datetime.now().isoformat(),
            "tests": {},
            "performance": {},
            "summary": {}
        }
        
        async with aiohttp.ClientSession() as session:
            self.session = session
            
            try:
                # 1. Tests d'infrastructure
                results["tests"]["infrastructure"] = await self.test_infrastructure()
                
                # 2. Tests d'authentification
                results["tests"]["authentication"] = await self.test_authentication()
                
                # 3. Tests de simulation complète
                results["tests"]["simulation_workflow"] = await self.test_simulation_workflow()
                
                # 4. Tests de performance
                results["tests"]["performance"] = await self.test_performance()
                
                # 5. Tests d'export et reporting
                results["tests"]["export_reporting"] = await self.test_export_reporting()
                
                # 6. Tests de cache et optimisation
                results["tests"]["cache_optimization"] = await self.test_cache_optimization()
                
                # 7. Tests de tâches asynchrones
                results["tests"]["async_tasks"] = await self.test_async_tasks()
                
                # 8. Tests de l'interface web
                results["tests"]["web_interface"] = await self.test_web_interface()
                
                # Calculer les métriques finales
                results["performance"] = self.performance_metrics
                results["summary"] = self._generate_final_summary(results["tests"])
                results["completed_at"] = datetime.now().isoformat()
                results["total_duration"] = time.time() - start_time
                
            except Exception as e:
                logger.error(f"Erreur critique dans les tests: {e}")
                results["critical_error"] = str(e)
        
        logger.info("✅ TESTS END-TO-END TERMINÉS")
        return results
    
    async def test_infrastructure(self) -> Dict[str, Any]:
        """Tests d'infrastructure de base"""
        logger.info("🔧 Tests d'infrastructure")
        
        tests = {}
        
        # Test de connectivité serveur
        start_time = time.time()
        try:
            async with self.session.get(f"{self.base_url}/health") as response:
                tests["server_connectivity"] = {
                    "status": "success" if response.status == 200 else "failed",
                    "response_time": time.time() - start_time,
                    "status_code": response.status
                }
        except Exception as e:
            tests["server_connectivity"] = {"status": "error", "error": str(e)}
        
        # Test des endpoints de base
        endpoints_to_test = [
            "/docs",
            "/api/v1/face/health",
            "/tracks/status"
        ]
        
        tests["endpoints"] = {}
        for endpoint in endpoints_to_test:
            start_time = time.time()
            try:
                async with self.session.get(f"{self.base_url}{endpoint}") as response:
                    tests["endpoints"][endpoint] = {
                        "status": "success" if response.status == 200 else "failed",
                        "response_time": time.time() - start_time,
                        "status_code": response.status
                    }
            except Exception as e:
                tests["endpoints"][endpoint] = {"status": "error", "error": str(e)}
        
        return tests
    
    async def test_authentication(self) -> Dict[str, Any]:
        """Tests du système d'authentification"""
        logger.info("🔐 Tests d'authentification")
        
        tests = {}
        
        # Récupération des tokens de test
        try:
            async with self.session.get(f"{self.base_url}/auth/test-tokens") as response:
                if response.status == 200:
                    data = await response.json()
                    self.admin_token = data.get("admin_token")
                    self.user_token = data.get("user_token")
                    
                    tests["token_generation"] = {
                        "status": "success",
                        "has_admin_token": bool(self.admin_token),
                        "has_user_token": bool(self.user_token)
                    }
                else:
                    tests["token_generation"] = {"status": "failed", "status_code": response.status}
        except Exception as e:
            tests["token_generation"] = {"status": "error", "error": str(e)}
        
        # Test d'accès avec token utilisateur
        if self.user_token:
            headers = {"Authorization": f"Bearer {self.user_token}"}
            try:
                async with self.session.get(f"{self.base_url}/api/v1/face/scenarios", headers=headers) as response:
                    tests["user_access"] = {
                        "status": "success" if response.status == 200 else "failed",
                        "status_code": response.status
                    }
            except Exception as e:
                tests["user_access"] = {"status": "error", "error": str(e)}
        
        # Test d'accès admin
        if self.admin_token:
            headers = {"Authorization": f"Bearer {self.admin_token}"}
            try:
                async with self.session.get(f"{self.base_url}/admin/cache/stats", headers=headers) as response:
                    tests["admin_access"] = {
                        "status": "success" if response.status == 200 else "failed",
                        "status_code": response.status
                    }
            except Exception as e:
                tests["admin_access"] = {"status": "error", "error": str(e)}
        
        return tests
    
    async def test_simulation_workflow(self) -> Dict[str, Any]:
        """Tests du workflow complet de simulation"""
        logger.info("🧮 Tests du workflow de simulation")
        
        tests = {}
        
        if not self.user_token:
            return {"status": "skipped", "reason": "No user token"}
        
        headers = {"Authorization": f"Bearer {self.user_token}"}
        
        # Test de simulation standard
        simulation_data = {
            "session_name": "Test E2E Workflow",
            "restaurant_theme": "casual_dining",
            "revenue_size": "medium",
            "kitchen_size_sqm": 85.0,
            "daily_capacity": 120,
            "staff_count": 8,
            "equipment_value": 150000.0,
            "location_rent_sqm": 45.0
        }
        
        start_time = time.time()
        try:
            async with self.session.post(
                f"{self.base_url}/api/v1/face/simulate",
                json=simulation_data,
                headers=headers
            ) as response:
                
                simulation_time = time.time() - start_time
                
                if response.status == 200:
                    data = await response.json()
                    simulation_id = data.get("simulation_id")
                    
                    tests["standard_simulation"] = {
                        "status": "success",
                        "simulation_id": simulation_id,
                        "response_time": simulation_time,
                        "total_cost": data.get("results", {}).get("total_cost"),
                        "has_breakdowns": len(data.get("cost_breakdowns", [])) > 0
                    }
                    
                    # Test d'export de cette simulation
                    if simulation_id:
                        export_data = {"simulation_id": simulation_id, "format": "csv"}
                        try:
                            async with self.session.post(
                                f"{self.base_url}/api/v1/face/export",
                                json=export_data,
                                headers=headers
                            ) as export_response:
                                tests["simulation_export"] = {
                                    "status": "success" if export_response.status == 200 else "failed",
                                    "status_code": export_response.status
                                }
                        except Exception as e:
                            tests["simulation_export"] = {"status": "error", "error": str(e)}
                
                else:
                    tests["standard_simulation"] = {
                        "status": "failed",
                        "status_code": response.status,
                        "response_time": simulation_time
                    }
                    
        except Exception as e:
            tests["standard_simulation"] = {"status": "error", "error": str(e)}
        
        # Test de simulation avec gros volumes (asynchrone)
        large_simulation_data = {
            **simulation_data,
            "session_name": "Test E2E Large Volume",
            "daily_capacity": 600,  # Déclenche le traitement asynchrone
            "staff_count": 25
        }
        
        try:
            async with self.session.post(
                f"{self.base_url}/api/v1/face/simulate",
                json=large_simulation_data,
                headers=headers
            ) as response:
                
                if response.status == 200:
                    data = await response.json()
                    
                    if "task_id" in data:
                        tests["async_simulation"] = {
                            "status": "success",
                            "task_id": data["task_id"],
                            "processing_async": True
                        }
                    else:
                        tests["async_simulation"] = {
                            "status": "success",
                            "processing_async": False,
                            "note": "Processed synchronously despite large volume"
                        }
                else:
                    tests["async_simulation"] = {"status": "failed", "status_code": response.status}
                    
        except Exception as e:
            tests["async_simulation"] = {"status": "error", "error": str(e)}
        
        return tests
    
    async def test_performance(self) -> Dict[str, Any]:
        """Tests de performance"""
        logger.info("⚡ Tests de performance")
        
        tests = {}
        
        if not self.user_token:
            return {"status": "skipped", "reason": "No user token"}
        
        headers = {"Authorization": f"Bearer {self.user_token}"}
        
        # Test de charge - simulations multiples
        simulation_data = {
            "session_name": "Performance Test",
            "restaurant_theme": "fast_food",
            "revenue_size": "small",
            "kitchen_size_sqm": 60.0,
            "daily_capacity": 100,
            "staff_count": 5,
            "equipment_value": 80000.0,
            "location_rent_sqm": 30.0
        }
        
        # Exécuter 10 simulations en parallèle
        concurrent_simulations = 10
        start_time = time.time()
        
        tasks = []
        for i in range(concurrent_simulations):
            task_data = {**simulation_data, "session_name": f"Perf Test {i+1}"}
            task = self._simulate_async(task_data, headers)
            tasks.append(task)
        
        try:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            total_time = time.time() - start_time
            
            successful_results = [r for r in results if isinstance(r, dict) and r.get("status") == "success"]
            response_times = [r.get("response_time", 0) for r in successful_results]
            
            tests["concurrent_simulations"] = {
                "total_simulations": concurrent_simulations,
                "successful_simulations": len(successful_results),
                "total_time": total_time,
                "average_response_time": statistics.mean(response_times) if response_times else 0,
                "min_response_time": min(response_times) if response_times else 0,
                "max_response_time": max(response_times) if response_times else 0,
                "throughput_per_second": len(successful_results) / total_time if total_time > 0 else 0
            }
            
            # Stocker les métriques de performance
            self.performance_metrics.update(tests["concurrent_simulations"])
            
        except Exception as e:
            tests["concurrent_simulations"] = {"status": "error", "error": str(e)}
        
        return tests
    
    async def _simulate_async(self, simulation_data: Dict[str, Any], headers: Dict[str, str]) -> Dict[str, Any]:
        """Exécute une simulation de manière asynchrone pour les tests de performance"""
        start_time = time.time()
        try:
            async with self.session.post(
                f"{self.base_url}/api/v1/face/simulate",
                json=simulation_data,
                headers=headers
            ) as response:
                response_time = time.time() - start_time
                
                if response.status == 200:
                    data = await response.json()
                    return {
                        "status": "success",
                        "response_time": response_time,
                        "simulation_id": data.get("simulation_id"),
                        "total_cost": data.get("results", {}).get("total_cost")
                    }
                else:
                    return {
                        "status": "failed",
                        "response_time": response_time,
                        "status_code": response.status
                    }
        except Exception as e:
            return {
                "status": "error",
                "response_time": time.time() - start_time,
                "error": str(e)
            }
    
    async def test_export_reporting(self) -> Dict[str, Any]:
        """Tests des fonctionnalités d'export et reporting"""
        logger.info("📊 Tests d'export et reporting")
        
        tests = {}
        
        if not self.user_token:
            return {"status": "skipped", "reason": "No user token"}
        
        headers = {"Authorization": f"Bearer {self.user_token}"}
        
        # Test de l'historique des simulations
        try:
            async with self.session.get(f"{self.base_url}/api/v1/face/history", headers=headers) as response:
                tests["simulation_history"] = {
                    "status": "success" if response.status == 200 else "failed",
                    "status_code": response.status
                }
                
                if response.status == 200:
                    data = await response.json()
                    tests["simulation_history"]["simulations_count"] = len(data.get("simulations", []))
                    tests["simulation_history"]["has_statistics"] = bool(data.get("statistics"))
        except Exception as e:
            tests["simulation_history"] = {"status": "error", "error": str(e)}
        
        # Test du dashboard
        try:
            async with self.session.get(f"{self.base_url}/api/v1/face/reports/dashboard", headers=headers) as response:
                tests["dashboard"] = {
                    "status": "success" if response.status == 200 else "failed",
                    "status_code": response.status
                }
                
                if response.status == 200:
                    data = await response.json()
                    tests["dashboard"]["has_dashboard_data"] = bool(data.get("dashboard_data"))
                    tests["dashboard"]["has_quick_actions"] = bool(data.get("quick_actions"))
        except Exception as e:
            tests["dashboard"] = {"status": "error", "error": str(e)}
        
        return tests
    
    async def test_cache_optimization(self) -> Dict[str, Any]:
        """Tests du système de cache"""
        logger.info("🚀 Tests de cache et optimisation")
        
        tests = {}
        
        if not self.admin_token:
            return {"status": "skipped", "reason": "No admin token"}
        
        headers = {"Authorization": f"Bearer {self.admin_token}"}
        
        # Test des statistiques de cache
        try:
            async with self.session.get(f"{self.base_url}/admin/cache/stats", headers=headers) as response:
                tests["cache_stats"] = {
                    "status": "success" if response.status == 200 else "failed",
                    "status_code": response.status
                }
                
                if response.status == 200:
                    data = await response.json()
                    cache_stats = data.get("cache_stats", {})
                    tests["cache_stats"]["redis_available"] = cache_stats.get("redis_available", False)
                    tests["cache_stats"]["total_keys"] = cache_stats.get("total_keys", 0)
        except Exception as e:
            tests["cache_stats"] = {"status": "error", "error": str(e)}
        
        return tests
    
    async def test_async_tasks(self) -> Dict[str, Any]:
        """Tests du système de tâches asynchrones"""
        logger.info("⏳ Tests des tâches asynchrones")
        
        tests = {}
        
        if not self.admin_token:
            return {"status": "skipped", "reason": "No admin token"}
        
        headers = {"Authorization": f"Bearer {self.admin_token}"}
        
        # Test des statistiques de tâches
        try:
            async with self.session.get(f"{self.base_url}/admin/tasks/stats", headers=headers) as response:
                tests["task_stats"] = {
                    "status": "success" if response.status == 200 else "failed",
                    "status_code": response.status
                }
                
                if response.status == 200:
                    data = await response.json()
                    task_stats = data.get("task_stats", {})
                    tests["task_stats"]["total_tasks"] = task_stats.get("total_tasks", 0)
                    tests["task_stats"]["running_tasks"] = task_stats.get("running_tasks", 0)
                    tests["task_stats"]["is_running"] = task_stats.get("is_running", False)
        except Exception as e:
            tests["task_stats"] = {"status": "error", "error": str(e)}
        
        return tests
    
    async def test_web_interface(self) -> Dict[str, Any]:
        """Tests de l'interface web"""
        logger.info("🌐 Tests de l'interface web")
        
        tests = {}
        
        # Test de la page d'accueil
        try:
            async with self.session.get(f"{self.base_url}/") as response:
                tests["homepage"] = {
                    "status": "success" if response.status == 200 else "failed",
                    "status_code": response.status,
                    "content_type": response.headers.get("content-type", "")
                }
                
                if response.status == 200:
                    content = await response.text()
                    tests["homepage"]["has_vue_js"] = "vue.global.js" in content
                    tests["homepage"]["has_face_app"] = "face-app.js" in content
        except Exception as e:
            tests["homepage"] = {"status": "error", "error": str(e)}
        
        # Test des fichiers statiques
        static_files = ["/static/js/face-app.js"]
        tests["static_files"] = {}
        
        for file_path in static_files:
            try:
                async with self.session.get(f"{self.base_url}{file_path}") as response:
                    tests["static_files"][file_path] = {
                        "status": "success" if response.status == 200 else "failed",
                        "status_code": response.status
                    }
            except Exception as e:
                tests["static_files"][file_path] = {"status": "error", "error": str(e)}
        
        return tests
    
    def _generate_final_summary(self, tests: Dict[str, Any]) -> Dict[str, Any]:
        """Génère un résumé final des tests"""
        
        total_tests = 0
        successful_tests = 0
        failed_tests = 0
        error_tests = 0
        
        def count_tests(test_dict):
            nonlocal total_tests, successful_tests, failed_tests, error_tests
            
            for key, value in test_dict.items():
                if isinstance(value, dict):
                    if "status" in value:
                        total_tests += 1
                        if value["status"] == "success":
                            successful_tests += 1
                        elif value["status"] == "failed":
                            failed_tests += 1
                        elif value["status"] == "error":
                            error_tests += 1
                    else:
                        count_tests(value)
        
        count_tests(tests)
        
        success_rate = (successful_tests / total_tests * 100) if total_tests > 0 else 0
        
        # Déterminer le statut global
        if failed_tests == 0 and error_tests == 0:
            overall_status = "PASS"
        elif successful_tests > failed_tests + error_tests:
            overall_status = "PARTIAL"
        else:
            overall_status = "FAIL"
        
        return {
            "total_tests": total_tests,
            "successful_tests": successful_tests,
            "failed_tests": failed_tests,
            "error_tests": error_tests,
            "success_rate": round(success_rate, 2),
            "overall_status": overall_status,
            "performance_summary": {
                "average_response_time": self.performance_metrics.get("average_response_time", 0),
                "throughput_per_second": self.performance_metrics.get("throughput_per_second", 0),
                "concurrent_capacity": self.performance_metrics.get("successful_simulations", 0)
            },
            "recommendations": self._generate_recommendations(overall_status, tests)
        }
    
    def _generate_recommendations(self, overall_status: str, tests: Dict[str, Any]) -> List[str]:
        """Génère des recommandations basées sur les résultats des tests"""
        recommendations = []
        
        if overall_status == "PASS":
            recommendations.append("✅ Tous les tests passent - Le système est prêt pour la production")
            recommendations.append("🚀 Considérer l'ajout de tests de charge plus intensifs")
            recommendations.append("📊 Mettre en place un monitoring continu des performances")
        
        elif overall_status == "PARTIAL":
            recommendations.append("⚠️ Certains tests échouent - Réviser les composants défaillants")
            recommendations.append("🔧 Vérifier la configuration Redis et PostgreSQL")
            recommendations.append("📝 Documenter les limitations connues")
        
        else:  # FAIL
            recommendations.append("❌ Tests critiques échoués - Ne pas déployer en production")
            recommendations.append("🛠️ Réviser l'architecture et corriger les erreurs")
            recommendations.append("🔍 Effectuer un debugging approfondi")
        
        # Recommandations spécifiques basées sur les performances
        avg_response_time = self.performance_metrics.get("average_response_time", 0)
        if avg_response_time > 2.0:
            recommendations.append(f"⏱️ Temps de réponse élevé ({avg_response_time:.2f}s) - Optimiser les calculs")
        
        throughput = self.performance_metrics.get("throughput_per_second", 0)
        if throughput < 5:
            recommendations.append(f"📈 Débit faible ({throughput:.1f}/s) - Améliorer la concurrence")
        
        return recommendations

async def run_end_to_end_tests():
    """Fonction principale pour exécuter les tests end-to-end"""
    test_suite = EndToEndTestSuite()
    return await test_suite.run_complete_test_suite()

if __name__ == "__main__":
    print("🧪 INTEGRATION-HUB - Tests End-to-End Complets")
    print("=" * 60)
    
    async def main():
        results = await run_end_to_end_tests()
        
        print("\n📊 RÉSULTATS FINAUX")
        print("=" * 30)
        
        summary = results.get("summary", {})
        print(f"Tests totaux: {summary.get('total_tests', 0)}")
        print(f"Tests réussis: {summary.get('successful_tests', 0)}")
        print(f"Tests échoués: {summary.get('failed_tests', 0)}")
        print(f"Tests en erreur: {summary.get('error_tests', 0)}")
        print(f"Taux de réussite: {summary.get('success_rate', 0)}%")
        print(f"Statut global: {summary.get('overall_status', 'UNKNOWN')}")
        
        # Performance
        perf = summary.get("performance_summary", {})
        print(f"\n⚡ PERFORMANCES")
        print(f"Temps de réponse moyen: {perf.get('average_response_time', 0):.3f}s")
        print(f"Débit: {perf.get('throughput_per_second', 0):.1f} req/s")
        print(f"Capacité concurrente: {perf.get('concurrent_capacity', 0)} simulations")
        
        # Recommandations
        print(f"\n📋 RECOMMANDATIONS")
        print("-" * 20)
        for recommendation in summary.get("recommendations", []):
            print(f"{recommendation}")
        
        # Sauvegarder les résultats
        with open("end_to_end_test_results.json", "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"\n📄 Résultats complets sauvegardés dans: end_to_end_test_results.json")
        print(f"⏱️ Durée totale des tests: {results.get('total_duration', 0):.2f} secondes")
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n⏹️ Tests interrompus par l'utilisateur")
    except Exception as e:
        print(f"\n❌ Erreur lors des tests: {e}")
