"""
Tests d'intégration pour Track A - FACE
Validation des endpoints API et de l'intégration avec PostgreSQL
"""

import asyncio
import aiohttp
import json
import logging
from datetime import datetime
from typing import Dict, Any

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FaceIntegrationTests:
    """Tests d'intégration pour FACE"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = None
        self.admin_token = None
        self.user_token = None
        
    async def run_all_tests(self) -> Dict[str, Any]:
        """Exécute tous les tests d'intégration FACE"""
        logger.info("🧪 Début des tests d'intégration FACE")
        
        results = {
            "timestamp": datetime.now().isoformat(),
            "tests": {},
            "summary": {}
        }
        
        async with aiohttp.ClientSession() as session:
            self.session = session
            
            try:
                # 1. Récupérer les tokens de test
                results["tests"]["auth_tokens"] = await self.test_get_auth_tokens()
                
                # 2. Tester le health check FACE
                results["tests"]["face_health"] = await self.test_face_health()
                
                # 3. Tester la simulation FACE
                results["tests"]["face_simulation"] = await self.test_face_simulation()
                
                # 4. Tester la récupération des scénarios
                results["tests"]["face_scenarios"] = await self.test_face_scenarios()
                
                # 5. Tester l'export
                results["tests"]["face_export"] = await self.test_face_export()
                
                # 6. Tester la migration (admin uniquement)
                if self.admin_token:
                    results["tests"]["face_migration"] = await self.test_face_migration()
                
                # Générer le résumé
                results["summary"] = self._generate_test_summary(results["tests"])
                
            except Exception as e:
                logger.error(f"Erreur lors des tests: {e}")
                results["error"] = str(e)
        
        logger.info("✅ Tests d'intégration FACE terminés")
        return results
    
    async def test_get_auth_tokens(self) -> Dict[str, Any]:
        """Récupère les tokens d'authentification de test"""
        try:
            async with self.session.get(f"{self.base_url}/auth/test-tokens") as response:
                if response.status == 200:
                    data = await response.json()
                    self.admin_token = data.get("admin_token")
                    self.user_token = data.get("user_token")
                    
                    return {
                        "status": "success",
                        "has_admin_token": bool(self.admin_token),
                        "has_user_token": bool(self.user_token)
                    }
                else:
                    return {
                        "status": "failed",
                        "status_code": response.status,
                        "error": await response.text()
                    }
                    
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    async def test_face_health(self) -> Dict[str, Any]:
        """Teste le health check FACE"""
        try:
            async with self.session.get(f"{self.base_url}/api/v1/face/health") as response:
                data = await response.json()
                
                return {
                    "status": "success" if response.status == 200 else "failed",
                    "status_code": response.status,
                    "engine_available": data.get("engine_available"),
                    "database_status": data.get("database_status"),
                    "track_status": data.get("status")
                }
                
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    async def test_face_simulation(self) -> Dict[str, Any]:
        """Teste la simulation FACE"""
        if not self.user_token:
            return {"status": "skipped", "reason": "No user token"}
        
        simulation_data = {
            "session_name": "Test Integration FACE",
            "restaurant_theme": "casual_dining",
            "revenue_size": "medium",
            "kitchen_size_sqm": 80.0,
            "kitchen_workstations": 4,
            "daily_capacity": 120,
            "staff_count": 8,
            "staff_experience_level": "intermediate",
            "training_hours_needed": 40,
            "equipment_age_years": 3,
            "equipment_condition": "good",
            "equipment_value": 150000.0,
            "location_rent_sqm": 45.0
        }
        
        headers = {"Authorization": f"Bearer {self.user_token}"}
        
        try:
            async with self.session.post(
                f"{self.base_url}/api/v1/face/simulate",
                json=simulation_data,
                headers=headers
            ) as response:
                
                if response.status == 200:
                    data = await response.json()
                    
                    return {
                        "status": "success",
                        "simulation_id": data.get("simulation_id"),
                        "total_cost": data.get("results", {}).get("total_cost"),
                        "has_breakdowns": len(data.get("cost_breakdowns", [])) > 0,
                        "calculation_engine": data.get("calculation_engine"),
                        "response_time": response.headers.get("X-Process-Time")
                    }
                else:
                    error_data = await response.json()
                    return {
                        "status": "failed",
                        "status_code": response.status,
                        "error": error_data.get("detail", "Unknown error")
                    }
                    
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    async def test_face_scenarios(self) -> Dict[str, Any]:
        """Teste la récupération des scénarios FACE"""
        if not self.user_token:
            return {"status": "skipped", "reason": "No user token"}
        
        headers = {"Authorization": f"Bearer {self.user_token}"}
        
        try:
            async with self.session.get(
                f"{self.base_url}/api/v1/face/scenarios",
                headers=headers
            ) as response:
                
                if response.status == 200:
                    data = await response.json()
                    
                    return {
                        "status": "success",
                        "scenarios_count": len(data.get("scenarios", [])),
                        "total_count": data.get("total_count"),
                        "has_scenarios": len(data.get("scenarios", [])) > 0
                    }
                else:
                    error_data = await response.json()
                    return {
                        "status": "failed",
                        "status_code": response.status,
                        "error": error_data.get("detail", "Unknown error")
                    }
                    
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    async def test_face_export(self) -> Dict[str, Any]:
        """Teste l'export FACE"""
        if not self.user_token:
            return {"status": "skipped", "reason": "No user token"}
        
        # D'abord créer une simulation pour l'exporter
        simulation_result = await self.test_face_simulation()
        if simulation_result.get("status") != "success":
            return {"status": "skipped", "reason": "No simulation to export"}
        
        simulation_id = simulation_result.get("simulation_id")
        if not simulation_id:
            return {"status": "skipped", "reason": "No simulation ID"}
        
        export_data = {
            "simulation_id": simulation_id,
            "format": "csv",
            "include_details": True
        }
        
        headers = {"Authorization": f"Bearer {self.user_token}"}
        
        try:
            async with self.session.post(
                f"{self.base_url}/api/v1/face/export",
                json=export_data,
                headers=headers
            ) as response:
                
                if response.status == 200:
                    data = await response.json()
                    
                    return {
                        "status": "success",
                        "export_id": data.get("export_id"),
                        "filename": data.get("filename"),
                        "format": data.get("format"),
                        "size_bytes": data.get("size_bytes"),
                        "download_url": data.get("download_url")
                    }
                else:
                    error_data = await response.json()
                    return {
                        "status": "failed",
                        "status_code": response.status,
                        "error": error_data.get("detail", "Unknown error")
                    }
                    
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    async def test_face_migration(self) -> Dict[str, Any]:
        """Teste la migration SQLite vers PostgreSQL"""
        if not self.admin_token:
            return {"status": "skipped", "reason": "No admin token"}
        
        headers = {"Authorization": f"Bearer {self.admin_token}"}
        
        try:
            async with self.session.post(
                f"{self.base_url}/admin/face/migrate-sqlite",
                headers=headers
            ) as response:
                
                if response.status == 200:
                    data = await response.json()
                    
                    return {
                        "status": "success",
                        "migration_stats": data.get("migration_stats"),
                        "message": data.get("message")
                    }
                else:
                    error_data = await response.json()
                    return {
                        "status": "failed",
                        "status_code": response.status,
                        "error": error_data.get("detail", "Unknown error")
                    }
                    
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def _generate_test_summary(self, tests: Dict[str, Any]) -> Dict[str, Any]:
        """Génère un résumé des tests"""
        total_tests = len(tests)
        successful_tests = sum(1 for test in tests.values() if test.get("status") == "success")
        failed_tests = sum(1 for test in tests.values() if test.get("status") == "failed")
        error_tests = sum(1 for test in tests.values() if test.get("status") == "error")
        skipped_tests = sum(1 for test in tests.values() if test.get("status") == "skipped")
        
        return {
            "total_tests": total_tests,
            "successful_tests": successful_tests,
            "failed_tests": failed_tests,
            "error_tests": error_tests,
            "skipped_tests": skipped_tests,
            "success_rate": round((successful_tests / total_tests) * 100, 2) if total_tests > 0 else 0,
            "overall_status": "PASS" if failed_tests == 0 and error_tests == 0 else "PARTIAL" if successful_tests > 0 else "FAIL"
        }

async def run_face_integration_tests():
    """Fonction principale pour exécuter les tests"""
    tester = FaceIntegrationTests()
    return await tester.run_all_tests()

if __name__ == "__main__":
    print("🧪 INTEGRATION-HUB - Tests d'intégration FACE")
    print("=" * 50)
    
    async def main():
        results = await run_face_integration_tests()
        
        print("\n📊 RÉSULTATS DES TESTS FACE")
        print("=" * 30)
        
        summary = results.get("summary", {})
        print(f"Tests totaux: {summary.get('total_tests', 0)}")
        print(f"Tests réussis: {summary.get('successful_tests', 0)}")
        print(f"Tests échoués: {summary.get('failed_tests', 0)}")
        print(f"Tests en erreur: {summary.get('error_tests', 0)}")
        print(f"Tests ignorés: {summary.get('skipped_tests', 0)}")
        print(f"Taux de réussite: {summary.get('success_rate', 0)}%")
        print(f"Statut global: {summary.get('overall_status', 'UNKNOWN')}")
        
        # Détails des tests
        print(f"\n📋 DÉTAILS DES TESTS")
        print("-" * 20)
        for test_name, test_result in results.get("tests", {}).items():
            status_icon = {
                "success": "✅",
                "failed": "❌", 
                "error": "💥",
                "skipped": "⏭️"
            }.get(test_result.get("status"), "❓")
            
            print(f"{status_icon} {test_name}: {test_result.get('status', 'unknown')}")
            
            if test_result.get("error"):
                print(f"   Erreur: {test_result['error']}")
        
        # Sauvegarder les résultats
        with open("face_integration_test_results.json", "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"\n📄 Résultats détaillés sauvegardés dans: face_integration_test_results.json")
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n⏹️ Tests interrompus par l'utilisateur")
    except Exception as e:
        print(f"\n❌ Erreur lors des tests: {e}")
