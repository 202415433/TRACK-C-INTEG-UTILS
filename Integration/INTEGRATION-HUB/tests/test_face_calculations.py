"""
Tests de validation des calculs FACE
Vérification de la cohérence des calculs financiers
"""

import asyncio
import aiohttp
import json
import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class FaceCalculationValidator:
    """Validateur des calculs FACE"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.user_token = None
        
    async def run_calculation_tests(self) -> Dict[str, Any]:
        """Exécute les tests de validation des calculs"""
        logger.info("🧮 Validation des calculs FACE")
        
        results = {
            "timestamp": "2025-09-29T12:20:00",
            "calculation_tests": {},
            "validation_summary": {}
        }
        
        async with aiohttp.ClientSession() as session:
            # Récupérer le token utilisateur
            await self._get_user_token(session)
            
            if not self.user_token:
                results["error"] = "Impossible de récupérer le token utilisateur"
                return results
            
            # Tests de calculs avec différents scénarios
            test_scenarios = self._get_test_scenarios()
            
            for scenario_name, scenario_data in test_scenarios.items():
                logger.info(f"Test scénario: {scenario_name}")
                results["calculation_tests"][scenario_name] = await self._test_scenario(
                    session, scenario_name, scenario_data
                )
            
            # Validation de cohérence
            results["validation_summary"] = self._validate_calculation_coherence(
                results["calculation_tests"]
            )
        
        return results
    
    async def _get_user_token(self, session):
        """Récupère le token utilisateur"""
        try:
            async with session.get(f"{self.base_url}/auth/test-tokens") as response:
                if response.status == 200:
                    data = await response.json()
                    self.user_token = data.get("user_token")
        except Exception as e:
            logger.error(f"Erreur récupération token: {e}")
    
    def _get_test_scenarios(self) -> Dict[str, Dict[str, Any]]:
        """Définit les scénarios de test"""
        return {
            "fast_food_small": {
                "session_name": "Test Fast Food Small",
                "restaurant_theme": "fast_food",
                "revenue_size": "small",
                "kitchen_size_sqm": 40.0,
                "daily_capacity": 150,
                "staff_count": 5,
                "equipment_value": 80000.0,
                "location_rent_sqm": 35.0,
                "expected_ranges": {
                    "total_cost": (100000, 300000),
                    "staff_costs": (50000, 150000),
                    "equipment_costs": (10000, 50000)
                }
            },
            "casual_dining_medium": {
                "session_name": "Test Casual Dining Medium",
                "restaurant_theme": "casual_dining",
                "revenue_size": "medium",
                "kitchen_size_sqm": 80.0,
                "daily_capacity": 120,
                "staff_count": 8,
                "equipment_value": 150000.0,
                "location_rent_sqm": 45.0,
                "expected_ranges": {
                    "total_cost": (200000, 500000),
                    "staff_costs": (100000, 250000),
                    "equipment_costs": (15000, 75000)
                }
            },
            "fine_dining_large": {
                "session_name": "Test Fine Dining Large",
                "restaurant_theme": "fine_dining",
                "revenue_size": "large",
                "kitchen_size_sqm": 120.0,
                "daily_capacity": 80,
                "staff_count": 15,
                "equipment_value": 300000.0,
                "location_rent_sqm": 85.0,
                "expected_ranges": {
                    "total_cost": (400000, 800000),
                    "staff_costs": (200000, 500000),
                    "equipment_costs": (30000, 150000)
                }
            },
            "cloud_kitchen_medium": {
                "session_name": "Test Cloud Kitchen Medium",
                "restaurant_theme": "cloud_kitchen",
                "revenue_size": "medium",
                "kitchen_size_sqm": 60.0,
                "daily_capacity": 200,
                "staff_count": 6,
                "equipment_value": 120000.0,
                "location_rent_sqm": 25.0,
                "expected_ranges": {
                    "total_cost": (150000, 400000),
                    "staff_costs": (80000, 200000),
                    "equipment_costs": (12000, 60000)
                }
            }
        }
    
    async def _test_scenario(self, session, scenario_name: str, scenario_data: Dict[str, Any]) -> Dict[str, Any]:
        """Teste un scénario spécifique"""
        headers = {"Authorization": f"Bearer {self.user_token}"}
        
        # Extraire les données de simulation (sans expected_ranges)
        simulation_data = {k: v for k, v in scenario_data.items() if k != "expected_ranges"}
        expected_ranges = scenario_data.get("expected_ranges", {})
        
        try:
            async with session.post(
                f"{self.base_url}/api/v1/face/simulate",
                json=simulation_data,
                headers=headers
            ) as response:
                
                if response.status != 200:
                    return {
                        "status": "failed",
                        "error": f"HTTP {response.status}",
                        "details": await response.text()
                    }
                
                data = await response.json()
                results = data.get("results", {})
                
                # Validation des résultats
                validation_results = {}
                
                for cost_type, expected_range in expected_ranges.items():
                    actual_value = results.get(cost_type, 0)
                    min_expected, max_expected = expected_range
                    
                    is_in_range = min_expected <= actual_value <= max_expected
                    validation_results[cost_type] = {
                        "actual_value": actual_value,
                        "expected_range": expected_range,
                        "in_range": is_in_range,
                        "deviation_percent": self._calculate_deviation(
                            actual_value, min_expected, max_expected
                        )
                    }
                
                # Validation de cohérence interne
                coherence_check = self._check_internal_coherence(results)
                
                return {
                    "status": "success",
                    "simulation_id": data.get("simulation_id"),
                    "results": results,
                    "validation": validation_results,
                    "coherence": coherence_check,
                    "calculation_engine": data.get("calculation_engine"),
                    "cost_breakdowns_count": len(data.get("cost_breakdowns", []))
                }
                
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def _calculate_deviation(self, actual: float, min_expected: float, max_expected: float) -> float:
        """Calcule la déviation par rapport à la plage attendue"""
        if min_expected <= actual <= max_expected:
            return 0.0
        
        mid_point = (min_expected + max_expected) / 2
        return abs((actual - mid_point) / mid_point) * 100
    
    def _check_internal_coherence(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Vérifie la cohérence interne des calculs"""
        total_cost = results.get("total_cost", 0)
        staff_costs = results.get("staff_costs", 0)
        equipment_costs = results.get("equipment_costs", 0)
        location_costs = results.get("location_costs", 0)
        operational_costs = results.get("operational_costs", 0)
        
        calculated_total = staff_costs + equipment_costs + location_costs + operational_costs
        
        # Tolérance de 0.01 pour les erreurs d'arrondi
        is_coherent = abs(total_cost - calculated_total) < 0.01
        
        return {
            "is_coherent": is_coherent,
            "declared_total": total_cost,
            "calculated_total": calculated_total,
            "difference": total_cost - calculated_total,
            "components": {
                "staff_costs": staff_costs,
                "equipment_costs": equipment_costs,
                "location_costs": location_costs,
                "operational_costs": operational_costs
            }
        }
    
    def _validate_calculation_coherence(self, test_results: Dict[str, Any]) -> Dict[str, Any]:
        """Valide la cohérence globale des calculs"""
        total_tests = len(test_results)
        successful_tests = sum(1 for test in test_results.values() if test.get("status") == "success")
        coherent_tests = sum(
            1 for test in test_results.values() 
            if test.get("status") == "success" and test.get("coherence", {}).get("is_coherent", False)
        )
        
        # Validation des plages
        in_range_validations = []
        for test_name, test_result in test_results.items():
            if test_result.get("status") == "success":
                validation = test_result.get("validation", {})
                for cost_type, validation_data in validation.items():
                    in_range_validations.append(validation_data.get("in_range", False))
        
        range_accuracy = (sum(in_range_validations) / len(in_range_validations) * 100) if in_range_validations else 0
        
        return {
            "total_scenarios": total_tests,
            "successful_scenarios": successful_tests,
            "coherent_scenarios": coherent_tests,
            "coherence_rate": round((coherent_tests / successful_tests) * 100, 2) if successful_tests > 0 else 0,
            "range_accuracy": round(range_accuracy, 2),
            "overall_validation": "PASS" if coherent_tests == successful_tests and range_accuracy > 80 else "PARTIAL",
            "recommendations": self._generate_recommendations(test_results)
        }
    
    def _generate_recommendations(self, test_results: Dict[str, Any]) -> List[str]:
        """Génère des recommandations basées sur les résultats"""
        recommendations = []
        
        # Vérifier les incohérences
        incoherent_tests = [
            name for name, result in test_results.items()
            if result.get("status") == "success" and not result.get("coherence", {}).get("is_coherent", True)
        ]
        
        if incoherent_tests:
            recommendations.append(f"Corriger les incohérences de calcul dans: {', '.join(incoherent_tests)}")
        
        # Vérifier les déviations importantes
        high_deviation_tests = []
        for name, result in test_results.items():
            if result.get("status") == "success":
                validation = result.get("validation", {})
                for cost_type, validation_data in validation.items():
                    if validation_data.get("deviation_percent", 0) > 50:
                        high_deviation_tests.append(f"{name}.{cost_type}")
        
        if high_deviation_tests:
            recommendations.append(f"Réviser les calculs avec forte déviation: {', '.join(high_deviation_tests)}")
        
        # Vérifier la disponibilité du moteur Track A
        track_a_available = any(
            result.get("calculation_engine") == "Track-A-FACE"
            for result in test_results.values()
            if result.get("status") == "success"
        )
        
        if not track_a_available:
            recommendations.append("Intégrer le moteur Track A réel pour des calculs plus précis")
        
        if not recommendations:
            recommendations.append("Tous les calculs sont cohérents et dans les plages attendues")
        
        return recommendations

async def run_face_calculation_validation():
    """Fonction principale pour la validation des calculs"""
    validator = FaceCalculationValidator()
    return await validator.run_calculation_tests()

if __name__ == "__main__":
    print("🧮 INTEGRATION-HUB - Validation des calculs FACE")
    print("=" * 50)
    
    async def main():
        results = await run_face_calculation_validation()
        
        print("\n📊 RÉSULTATS DE VALIDATION")
        print("=" * 30)
        
        summary = results.get("validation_summary", {})
        print(f"Scénarios testés: {summary.get('total_scenarios', 0)}")
        print(f"Scénarios réussis: {summary.get('successful_scenarios', 0)}")
        print(f"Scénarios cohérents: {summary.get('coherent_scenarios', 0)}")
        print(f"Taux de cohérence: {summary.get('coherence_rate', 0)}%")
        print(f"Précision des plages: {summary.get('range_accuracy', 0)}%")
        print(f"Validation globale: {summary.get('overall_validation', 'UNKNOWN')}")
        
        print(f"\n📋 RECOMMANDATIONS")
        print("-" * 20)
        for recommendation in summary.get("recommendations", []):
            print(f"• {recommendation}")
        
        # Sauvegarder les résultats
        with open("face_calculation_validation.json", "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"\n📄 Résultats détaillés sauvegardés dans: face_calculation_validation.json")
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n⏹️ Validation interrompue par l'utilisateur")
    except Exception as e:
        print(f"\n❌ Erreur lors de la validation: {e}")
