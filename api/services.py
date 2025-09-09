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


class SPVSimulatorService:
    """Service de simulation SPV"""
    
    def __init__(self):
        self.base_cost_per_month = 4000
        self.risk_multipliers = {
            RiskLevel.LOW: 0.8,
            RiskLevel.MEDIUM: 1.0,
            RiskLevel.HIGH: 1.3
        }
    
    def run_simulation(self, request: SimulationRequest) -> SimulationResult:
        """
        Exécute une simulation de coûts SPV
        """
        simulation_id = f"sim_{uuid.uuid4().hex[:10]}"
        
        # Calcul du coût de base
        base_monthly_cost = self.base_cost_per_month * self.risk_multipliers[request.risk_level]
        
        # Application des paramètres additionnels
        inflation_rate = request.parameters.get('inflation_rate', 0.02)
        contingency = request.parameters.get('contingency', 0.10)
        
        # Génération de la répartition mensuelle avec variation
        monthly_breakdown = []
        for month in range(request.duration):
            # Variation saisonnière simulée
            seasonal_factor = 1 + 0.1 * random.sin(month * 3.14159 / 6)
            # Inflation progressive
            inflation_factor = (1 + inflation_rate) ** (month / 12)
            
            monthly_cost = base_monthly_cost * seasonal_factor * inflation_factor
            monthly_breakdown.append(round(monthly_cost, 2))
        
        # Coût total avec contingence
        total_base_cost = sum(monthly_breakdown)
        total_cost = total_base_cost * (1 + contingency)
        
        # Évaluation du risque et confiance
        confidence_score = self._calculate_confidence(request)
        recommendations = self._generate_recommendations(request, total_cost)
        
        return SimulationResult(
            simulation_id=simulation_id,
            total_cost=round(total_cost, 2),
            monthly_breakdown=monthly_breakdown,
            risk_assessment=request.risk_level,
            confidence_score=confidence_score,
            recommendations=recommendations
        )
    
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
    """Service de prédiction de risque MAPAQ"""
    
    def __init__(self):
        self.risk_factors = {
            'inspection_history': 0.4,
            'restaurant_type': 0.25,
            'location': 0.15,
            'years_operation': 0.1,
            'employee_count': 0.1
        }
    
    def predict_risk(self, request: PredictionRequest) -> PredictionResult:
        """
        Prédit le risque pour un restaurant
        """
        prediction_id = f"pred_{uuid.uuid4().hex[:10]}"
        restaurant = request.restaurant_data
        
        # Calcul des scores par facteur
        factor_scores = self._calculate_factor_scores(restaurant)
        
        # Score de risque global
        risk_probability = sum(
            factor_scores[factor] * weight 
            for factor, weight in self.risk_factors.items()
        )
        
        # Catégorisation du risque
        risk_category = self._categorize_risk(risk_probability)
        
        # Intervalle de confiance
        confidence_interval = self._calculate_confidence_interval(risk_probability)
        
        # Prédiction de risque
        risk_prediction = RiskPrediction(
            risk_probability=round(risk_probability, 3),
            risk_category=risk_category,
            confidence_interval=confidence_interval,
            factors=factor_scores
        )
        
        # Recommandations
        recommendations = self._generate_risk_recommendations(restaurant, risk_prediction)
        
        # Prochaine inspection suggérée
        next_inspection = self._suggest_next_inspection(risk_category, request.prediction_horizon)
        
        return PredictionResult(
            prediction_id=prediction_id,
            restaurant_name=restaurant.name,
            risk_prediction=risk_prediction,
            recommendations=recommendations,
            next_inspection_suggested=next_inspection
        )
    
    def _calculate_factor_scores(self, restaurant) -> Dict[str, float]:
        """Calcule les scores pour chaque facteur de risque"""
        scores = {}
        
        # Score basé sur l'historique d'inspections
        if restaurant.inspection_history:
            avg_score = sum(insp.score for insp in restaurant.inspection_history) / len(restaurant.inspection_history)
            scores['inspection_history'] = max(0, (100 - avg_score) / 100)
        else:
            scores['inspection_history'] = 0.5  # Score neutre si pas d'historique
        
        # Score basé sur le type de restaurant
        type_risk = {
            'fast_food': 0.7,
            'restaurant': 0.5,
            'cafe': 0.3,
            'bar': 0.6,
            'catering': 0.8
        }
        scores['restaurant_type'] = type_risk.get(restaurant.restaurant_type.value, 0.5)
        
        # Score basé sur la localisation (simulé)
        high_risk_locations = ['montreal', 'toronto', 'vancouver']
        location_lower = restaurant.location.lower()
        if any(city in location_lower for city in high_risk_locations):
            scores['location'] = 0.6
        else:
            scores['location'] = 0.4
        
        # Score basé sur les années d'opération
        if restaurant.years_in_operation < 2:
            scores['years_operation'] = 0.7
        elif restaurant.years_in_operation < 5:
            scores['years_operation'] = 0.5
        else:
            scores['years_operation'] = 0.3
        
        # Score basé sur le nombre d'employés
        if restaurant.employee_count:
            if restaurant.employee_count > 20:
                scores['employee_count'] = 0.6
            elif restaurant.employee_count > 10:
                scores['employee_count'] = 0.4
            else:
                scores['employee_count'] = 0.3
        else:
            scores['employee_count'] = 0.4
        
        return scores
    
    def _categorize_risk(self, risk_probability: float) -> RiskLevel:
        """Catégorise le niveau de risque"""
        if risk_probability < 0.3:
            return RiskLevel.LOW
        elif risk_probability < 0.6:
            return RiskLevel.MEDIUM
        else:
            return RiskLevel.HIGH
    
    def _calculate_confidence_interval(self, risk_prob: float) -> tuple[float, float]:
        """Calcule l'intervalle de confiance"""
        margin = 0.1
        lower = max(0, risk_prob - margin)
        upper = min(1, risk_prob + margin)
        return (round(lower, 3), round(upper, 3))
    
    def _generate_risk_recommendations(self, restaurant, risk_prediction: RiskPrediction) -> List[str]:
        """Génère des recommandations basées sur le risque"""
        recommendations = []
        
        if risk_prediction.risk_category == RiskLevel.HIGH:
            recommendations.append("Inspection prioritaire recommandée")
            recommendations.append("Formation du personnel sur les bonnes pratiques")
        
        if risk_prediction.risk_category == RiskLevel.MEDIUM:
            recommendations.append("Surveillance accrue recommandée")
        
        # Recommandations spécifiques selon les facteurs
        factors = risk_prediction.factors
        
        if factors.get('inspection_history', 0) > 0.6:
            recommendations.append("Améliorer les scores d'inspection précédents")
        
        if factors.get('years_operation', 0) > 0.6:
            recommendations.append("Support additionnel pour nouveau établissement")
        
        if factors.get('employee_count', 0) > 0.5:
            recommendations.append("Formation étendue pour équipe nombreuse")
        
        return recommendations
    
    def _suggest_next_inspection(self, risk_category: RiskLevel, horizon_months: int) -> datetime:
        """Suggère la date de prochaine inspection"""
        base_date = datetime.now()
        
        if risk_category == RiskLevel.HIGH:
            days_ahead = 30  # 1 mois
        elif risk_category == RiskLevel.MEDIUM:
            days_ahead = 90  # 3 mois
        else:
            days_ahead = 180  # 6 mois
        
        # Ajustement selon l'horizon de prédiction
        days_ahead = min(days_ahead, horizon_months * 30)
        
        return base_date + timedelta(days=days_ahead)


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
