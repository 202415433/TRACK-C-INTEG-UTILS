"""
Services métier pour l'API Track C Integration
"""
import uuid
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any
from .models import (
    SimulationRequest, SimulationResult, PredictionRequest, PredictionResult,
    RiskLevel, RiskPrediction, InspectionHistory
)
from .simulation_engine import SPVSimulationEngine


class SPVSimulatorService:
    """Service de simulation SPV avec moteur avancé"""
    
    def __init__(self):
        self.engine = SPVSimulationEngine()
    
    def run_simulation(self, request: SimulationRequest) -> SimulationResult:
        """
        Exécute une simulation de coûts SPV avec le moteur avancé
        """
        return self.engine.run_simulation(request)
    
    def _calculate_confidence(self, request: SimulationRequest) -> float:
        """Calcule le score de confiance basé sur les paramètres"""
        base_confidence = 0.8
        
        # Ajustement selon la durée
        if request.duration <= 6:
            duration_factor = 0.1
        elif request.duration <= 12:
            duration_factor = 0.05
        else:
            duration_factor = -0.05
        
        # Ajustement selon le niveau de risque
        risk_factor = {
            RiskLevel.LOW: 0.05,
            RiskLevel.MEDIUM: 0.0,
            RiskLevel.HIGH: -0.1
        }[request.risk_level]
        
        confidence = base_confidence + duration_factor + risk_factor
        return max(0.5, min(0.95, confidence))
    
    def _generate_recommendations(self, request: SimulationRequest, total_cost: float) -> List[str]:
        """Génère des recommandations basées sur la simulation"""
        recommendations = []
        
        if request.budget < total_cost:
            recommendations.append(f"Budget insuffisant. Écart: {total_cost - request.budget:.2f} CAD")
        
        if request.risk_level == RiskLevel.HIGH:
            recommendations.append("Considérer des mesures de mitigation des risques")
        
        if request.duration > 12:
            recommendations.append("Révision trimestrielle recommandée pour les projets long terme")
        
        contingency = request.parameters.get('contingency', 0.10)
        if contingency < 0.15:
            recommendations.append("Augmenter la réserve de contingence à 15% minimum")
        
        return recommendations


class MAPAQRiskService:
    """Service de prédiction de risque MAPAQ avec moteur avancé"""
    
    def __init__(self):
        from .prediction_engine import MAPAQPredictionEngine
        self.engine = MAPAQPredictionEngine()
    
    def predict_risk(self, request: PredictionRequest) -> PredictionResult:
        """
        Exécute une prédiction de risque avec le moteur avancé
        """
        return self.engine.predict_risk(request)


class HealthService:
    """Service de vérification de santé de l'API"""
    
    @staticmethod
    def get_health_status() -> Dict[str, Any]:
        """Retourne le statut de santé des services"""
        return {
            "status": "healthy",
            "version": "1.0.0",
            "timestamp": datetime.now(),
            "services": {
                "spv_simulator": "operational",
                "mapaq_predictor": "operational",
                "database": "operational"
            }
        }
