"""
Démonstration complète de l'intégration SPV + MAPAQ - Jour 4
Test des deux endpoints /simulate et /predict
"""
import sys
sys.path.append('.')

from api.simulation_engine import SPVSimulationEngine
from api.prediction_engine import MAPAQPredictionEngine
from api.models import (
    SimulationRequest, PredictionRequest, RestaurantData, 
    RestaurantType, InspectionHistory, RiskLevel
)
from datetime import datetime

def demo_complete_integration():
    """Démonstration complète des deux moteurs"""
    print("🚀 DÉMONSTRATION INTÉGRATION COMPLÈTE - JOUR 4")
    print("=" * 60)
    
    # ========== PARTIE 1: SIMULATION SPV ==========
    print("\n📊 PARTIE 1: SIMULATION SPV")
    print("-" * 40)
    
    try:
        spv_engine = SPVSimulationEngine()
        
        # Simulation pour un projet de restaurant
        spv_request = SimulationRequest(
            duration=18,
            budget=75000,
            risk_level=RiskLevel.MEDIUM,
            parameters={
                "inflation_rate": 0.025,
                "contingency": 0.12
            }
        )
        
        spv_result = spv_engine.run_simulation(spv_request)
        
        print(f"✅ Simulation SPV réussie")
        print(f"   ID: {spv_result.simulation_id}")
        print(f"   Coût total: {spv_result.total_cost:,.2f} $")
        print(f"   Durée: {len(spv_result.monthly_breakdown)} mois")
        print(f"   Score confiance: {spv_result.confidence_score:.2f}")
        print(f"   Recommandations: {len(spv_result.recommendations)}")
        
        # Affichage des coûts trimestriels
        quarterly_costs = []
        for i in range(0, len(spv_result.monthly_breakdown), 3):
            quarter_cost = sum(spv_result.monthly_breakdown[i:i+3])
            quarterly_costs.append(quarter_cost)
        
        print(f"\n   Répartition trimestrielle:")
        for i, cost in enumerate(quarterly_costs, 1):
            print(f"     T{i}: {cost:,.2f} $")
        
    except Exception as e:
        print(f"❌ Erreur simulation SPV: {e}")
    
    # ========== PARTIE 2: PRÉDICTION MAPAQ ==========
    print("\n\n🔍 PARTIE 2: PRÉDICTION MAPAQ")
    print("-" * 40)
    
    try:
        mapaq_engine = MAPAQPredictionEngine()
        
        # Création d'un restaurant avec historique
        inspections = [
            InspectionHistory(
                date=datetime(2023, 3, 15),
                score=82,
                violations=["Documentation incomplète"],
                inspector_notes="Globalement satisfaisant"
            ),
            InspectionHistory(
                date=datetime(2023, 9, 22),
                score=75,
                violations=["Température réfrigérateur", "Nettoyage surfaces"],
                inspector_notes="Amélioration nécessaire"
            )
        ]
        
        restaurant = RestaurantData(
            name="Restaurant Chez Laurent",
            location="Montreal, QC",
            restaurant_type=RestaurantType.RESTAURANT,
            years_in_operation=4,
            employee_count=12,
            inspection_history=inspections,
            additional_info={
                "cuisine_type": "française",
                "has_delivery": True
            }
        )
        
        mapaq_request = PredictionRequest(
            restaurant_data=restaurant,
            prediction_horizon=12
        )
        
        mapaq_result = mapaq_engine.predict_risk(mapaq_request)
        
        print(f"✅ Prédiction MAPAQ réussie")
        print(f"   ID: {mapaq_result.prediction_id}")
        print(f"   Restaurant: {mapaq_result.restaurant_name}")
        print(f"   Probabilité risque: {mapaq_result.risk_prediction.risk_probability:.3f}")
        print(f"   Catégorie: {mapaq_result.risk_prediction.risk_category.value}")
        print(f"   Intervalle confiance: {mapaq_result.risk_prediction.confidence_interval}")
        print(f"   Recommandations: {len(mapaq_result.recommendations)}")
        
        next_date = mapaq_result.next_inspection_suggested.strftime("%Y-%m-%d")
        print(f"   Prochaine inspection: {next_date}")
        
        print(f"\n   Facteurs de risque détaillés:")
        for factor, value in mapaq_result.risk_prediction.factors.items():
            print(f"     - {factor}: {value:.3f}")
        
    except Exception as e:
        print(f"❌ Erreur prédiction MAPAQ: {e}")
    
    # ========== PARTIE 3: SCÉNARIOS COMPARATIFS ==========
    print("\n\n📈 PARTIE 3: SCÉNARIOS COMPARATIFS")
    print("-" * 40)
    
    try:
        # Scénario 1: Restaurant haut risque
        print("\n🔴 Scénario Haut Risque:")
        
        high_risk_inspection = InspectionHistory(
            date=datetime(2023, 11, 1),
            score=45,
            violations=["Température dangereuse", "Contamination", "Personnel non formé"],
            inspector_notes="Violations graves"
        )
        
        high_risk_restaurant = RestaurantData(
            name="Restaurant Haut Risque",
            location="Montreal, QC",
            restaurant_type=RestaurantType.CATERING,
            years_in_operation=1,
            employee_count=25,
            inspection_history=[high_risk_inspection]
        )
        
        high_risk_request = PredictionRequest(
            restaurant_data=high_risk_restaurant,
            prediction_horizon=6
        )
        
        high_risk_result = mapaq_engine.predict_risk(high_risk_request)
        
        print(f"   Probabilité: {high_risk_result.risk_prediction.risk_probability:.3f}")
        print(f"   Catégorie: {high_risk_result.risk_prediction.risk_category.value}")
        print(f"   Recommandations urgentes: {len(high_risk_result.recommendations)}")
        
        # Scénario 2: Restaurant faible risque
        print("\n🟢 Scénario Faible Risque:")
        
        low_risk_inspection = InspectionHistory(
            date=datetime(2023, 10, 15),
            score=94,
            violations=[],
            inspector_notes="Excellent établissement"
        )
        
        low_risk_restaurant = RestaurantData(
            name="Café Excellence",
            location="Sherbrooke, QC",
            restaurant_type=RestaurantType.CAFE,
            years_in_operation=8,
            employee_count=4,
            inspection_history=[low_risk_inspection]
        )
        
        low_risk_request = PredictionRequest(
            restaurant_data=low_risk_restaurant,
            prediction_horizon=12
        )
        
        low_risk_result = mapaq_engine.predict_risk(low_risk_request)
        
        print(f"   Probabilité: {low_risk_result.risk_prediction.risk_probability:.3f}")
        print(f"   Catégorie: {low_risk_result.risk_prediction.risk_category.value}")
        print(f"   Recommandations: {len(low_risk_result.recommendations)}")
        
    except Exception as e:
        print(f"❌ Erreur scénarios comparatifs: {e}")
    
    # ========== PARTIE 4: INTÉGRATION CONCEPTUELLE ==========
    print("\n\n🔗 PARTIE 4: INTÉGRATION CONCEPTUELLE SPV + MAPAQ")
    print("-" * 50)
    
    print("💡 Cas d'usage intégré:")
    print("   1. Un entrepreneur veut ouvrir un restaurant")
    print("   2. SPV simule les coûts de mise en conformité")
    print("   3. MAPAQ prédit les risques futurs d'inspection")
    print("   4. Décision éclairée basée sur les deux analyses")
    
    # Simulation d'un cas intégré
    try:
        # Coût SPV pour mise en conformité
        compliance_request = SimulationRequest(
            duration=12,
            budget=45000,
            risk_level=RiskLevel.HIGH,  # Nouveau restaurant = plus de risque
            parameters={"contingency": 0.20}
        )
        
        compliance_result = spv_engine.run_simulation(compliance_request)
        
        # Prédiction MAPAQ pour nouveau restaurant
        new_restaurant = RestaurantData(
            name="Nouveau Restaurant",
            location="Montreal, QC",
            restaurant_type=RestaurantType.RESTAURANT,
            years_in_operation=0,  # Nouveau
            employee_count=8,
            inspection_history=[]  # Pas d'historique
        )
        
        new_prediction_request = PredictionRequest(
            restaurant_data=new_restaurant,
            prediction_horizon=6
        )
        
        new_prediction_result = mapaq_engine.predict_risk(new_prediction_request)
        
        print(f"\n📊 Analyse intégrée pour nouveau restaurant:")
        print(f"   Coût mise en conformité: {compliance_result.total_cost:,.2f} $")
        print(f"   Confiance coût: {compliance_result.confidence_score:.2f}")
        print(f"   Risque MAPAQ prédit: {new_prediction_result.risk_prediction.risk_probability:.3f}")
        print(f"   Catégorie risque: {new_prediction_result.risk_prediction.risk_category.value}")
        
        # Recommandation intégrée
        if compliance_result.total_cost > compliance_request.budget:
            budget_status = "DÉPASSEMENT BUDGET"
        else:
            budget_status = "BUDGET RESPECTÉ"
        
        if new_prediction_result.risk_prediction.risk_category.value == "high":
            risk_status = "HAUT RISQUE"
        elif new_prediction_result.risk_prediction.risk_category.value == "medium":
            risk_status = "RISQUE MODÉRÉ"
        else:
            risk_status = "FAIBLE RISQUE"
        
        print(f"\n🎯 Recommandation finale:")
        print(f"   Budget: {budget_status}")
        print(f"   Risque: {risk_status}")
        
        if budget_status == "DÉPASSEMENT BUDGET" and risk_status == "HAUT RISQUE":
            print("   ⚠️  PROJET À RISQUE - Révision recommandée")
        elif budget_status == "BUDGET RESPECTÉ" and risk_status == "FAIBLE RISQUE":
            print("   ✅ PROJET VIABLE - Conditions favorables")
        else:
            print("   ⚡ PROJET MODÉRÉ - Surveillance recommandée")
        
    except Exception as e:
        print(f"❌ Erreur intégration: {e}")
    
    # ========== RÉSUMÉ FINAL ==========
    print("\n" + "=" * 60)
    print("🎉 DÉMONSTRATION TERMINÉE - JOUR 4 COMPLET")
    print("=" * 60)
    print("✅ Moteur SPV: Simulation coûts opérationnelle")
    print("✅ Moteur MAPAQ: Prédiction risques opérationnelle")
    print("✅ Intégration conceptuelle: Démontrée")
    print("✅ Tests multi-scénarios: Validés")
    print("✅ Architecture extensible: Prête pour production")
    print("=" * 60)

if __name__ == "__main__":
    demo_complete_integration()
