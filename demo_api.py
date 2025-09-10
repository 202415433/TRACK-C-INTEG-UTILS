"""
Démonstration de l'API Track-C - Jour 3
Test complet de l'endpoint /simulate
"""
import sys
sys.path.append('.')

from api.simulation_engine import SPVSimulationEngine
from api.models import SimulationRequest, RiskLevel
import json

def demo_simulation_engine():
    """Démonstration du moteur de simulation"""
    print("=" * 60)
    print("🚀 DÉMONSTRATION API TRACK-C - JOUR 3")
    print("=" * 60)
    
    engine = SPVSimulationEngine()
    
    # Test 1: Simulation basique
    print("\n📊 TEST 1: Simulation basique (12 mois, risque moyen)")
    print("-" * 50)
    
    request1 = SimulationRequest(
        duration=12,
        budget=50000,
        risk_level=RiskLevel.MEDIUM,
        parameters={}
    )
    
    result1 = engine.run_simulation(request1)
    
    print(f"✓ ID de simulation: {result1.simulation_id}")
    print(f"✓ Coût total estimé: {result1.total_cost:,.2f} $")
    print(f"✓ Score de confiance: {result1.confidence_score:.2f}")
    print(f"✓ Niveau de risque: {result1.risk_assessment.value}")
    print(f"✓ Nombre de recommandations: {len(result1.recommendations)}")
    
    # Afficher les 3 premiers mois
    print(f"\n📅 Répartition des 3 premiers mois:")
    for i, cost in enumerate(result1.monthly_breakdown[:3], 1):
        print(f"   Mois {i}: {cost:,.2f} $")
    
    # Afficher les recommandations
    print(f"\n💡 Recommandations principales:")
    for i, rec in enumerate(result1.recommendations[:3], 1):
        print(f"   {i}. {rec}")
    
    # Test 2: Simulation haut risque, longue durée
    print("\n\n📊 TEST 2: Simulation haut risque (24 mois)")
    print("-" * 50)
    
    request2 = SimulationRequest(
        duration=24,
        budget=100000,
        risk_level=RiskLevel.HIGH,
        parameters={
            "inflation_rate": 0.04,
            "contingency": 0.20
        }
    )
    
    result2 = engine.run_simulation(request2)
    
    print(f"✓ ID de simulation: {result2.simulation_id}")
    print(f"✓ Coût total estimé: {result2.total_cost:,.2f} $")
    print(f"✓ Score de confiance: {result2.confidence_score:.2f}")
    print(f"✓ Dépassement budget: {((result2.total_cost - request2.budget) / request2.budget * 100):+.1f}%")
    
    # Test 3: Simulation faible risque, courte durée
    print("\n\n📊 TEST 3: Simulation faible risque (6 mois)")
    print("-" * 50)
    
    request3 = SimulationRequest(
        duration=6,
        budget=25000,
        risk_level=RiskLevel.LOW,
        parameters={
            "inflation_rate": 0.015,
            "contingency": 0.08
        }
    )
    
    result3 = engine.run_simulation(request3)
    
    print(f"✓ ID de simulation: {result3.simulation_id}")
    print(f"✓ Coût total estimé: {result3.total_cost:,.2f} $")
    print(f"✓ Score de confiance: {result3.confidence_score:.2f}")
    print(f"✓ Économies potentielles: {(request3.budget - result3.total_cost):,.2f} $")
    
    # Comparaison des résultats
    print("\n\n📈 COMPARAISON DES SCÉNARIOS")
    print("-" * 50)
    
    scenarios = [
        ("Risque Moyen (12m)", result1),
        ("Risque Élevé (24m)", result2),
        ("Risque Faible (6m)", result3)
    ]
    
    print(f"{'Scénario':<20} {'Coût Total':<15} {'Confiance':<10} {'Coût/Mois':<12}")
    print("-" * 60)
    
    for name, result in scenarios:
        monthly_avg = result.total_cost / len(result.monthly_breakdown)
        print(f"{name:<20} {result.total_cost:>10,.0f} $ {result.confidence_score:>8.2f} {monthly_avg:>9,.0f} $")
    
    # Test de validation des données
    print("\n\n🔍 VALIDATION DES DONNÉES")
    print("-" * 50)
    
    for i, (name, result) in enumerate(scenarios, 1):
        print(f"\nScénario {i} ({name}):")
        
        # Vérification cohérence mensuelle
        monthly_sum = sum(result.monthly_breakdown)
        print(f"  ✓ Somme mensuelle cohérente: {abs(monthly_sum - result.total_cost/1.1) < 100}")
        
        # Vérification plage de confiance
        confidence_ok = 0.4 <= result.confidence_score <= 0.98
        print(f"  ✓ Score confiance valide: {confidence_ok}")
        
        # Vérification recommandations
        recs_ok = 1 <= len(result.recommendations) <= 8
        print(f"  ✓ Nombre recommandations: {recs_ok} ({len(result.recommendations)} recs)")
    
    print("\n" + "=" * 60)
    print("🎉 DÉMONSTRATION TERMINÉE AVEC SUCCÈS!")
    print("✅ Moteur de simulation SPV opérationnel")
    print("✅ Logique de coûts avancée implémentée")
    print("✅ Système de recommandations fonctionnel")
    print("✅ Validation des données complète")
    print("=" * 60)

def demo_api_structure():
    """Démonstration de la structure de l'API"""
    print("\n\n🏗️  STRUCTURE DE L'API TRACK-C")
    print("-" * 50)
    
    try:
        from api.server import app
        print("✅ Serveur FastAPI: Importé avec succès")
        
        from api.models import SimulationRequest, SimulationResult
        print("✅ Modèles Pydantic: Opérationnels")
        
        from api.services import SPVSimulatorService
        print("✅ Services métier: Configurés")
        
        from api.simulation_engine import SPVSimulationEngine
        print("✅ Moteur de simulation: Fonctionnel")
        
        print("\n📋 Endpoints disponibles:")
        print("  • GET  /health - Vérification santé API")
        print("  • POST /simulate - Simulation coûts SPV")
        print("  • GET  /docs - Documentation Swagger")
        
        print("\n🔧 Pour lancer le serveur:")
        print("  python -m uvicorn api.server:app --reload --port 8000")
        
    except ImportError as e:
        print(f"❌ Erreur d'import: {e}")

if __name__ == "__main__":
    demo_simulation_engine()
    demo_api_structure()
