"""
Moteur de prédiction MAPAQ pour l'évaluation des risques alimentaires
Inspiré de l'architecture SPVSimulationEngine du Jour 3
"""
import uuid
import random
import math
from datetime import datetime, timedelta
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass

from .models import (
    PredictionRequest, PredictionResult, RiskPrediction, 
    RiskLevel, RestaurantType, InspectionHistory
)


@dataclass
class PredictionContext:
    """Contexte de prédiction pour un restaurant"""
    restaurant_name: str
    restaurant_type: RestaurantType
    years_in_operation: int
    employee_count: int
    location: str
    inspection_history: List[InspectionHistory]
    prediction_horizon: int
    additional_info: Dict[str, Any]


@dataclass
class RiskFactor:
    """Facteur de risque avec son poids et sa valeur"""
    name: str
    weight: float
    value: float
    description: str


class MAPAQPredictionEngine:
    """
    Moteur de prédiction MAPAQ pour l'évaluation des risques alimentaires
    
    Utilise un modèle multi-facteurs pour prédire la probabilité de violations
    lors des prochaines inspections.
    """
    
    def __init__(self):
        """Initialisation du moteur de prédiction"""
        self.risk_weights = {
            'inspection_history': 0.35,     # Historique le plus important
            'restaurant_type': 0.20,        # Type d'établissement
            'location_risk': 0.15,          # Risque géographique
            'operational_factors': 0.15,    # Facteurs opérationnels
            'temporal_factors': 0.15        # Facteurs temporels
        }
        
        # Facteurs de risque par type de restaurant
        self.restaurant_risk_factors = {
            RestaurantType.FAST_FOOD: 1.3,     # Risque plus élevé
            RestaurantType.RESTAURANT: 1.0,    # Risque de base
            RestaurantType.CAFE: 0.8,          # Risque plus faible
            RestaurantType.BAR: 1.1,           # Risque modéré
            RestaurantType.CATERING: 1.4       # Risque le plus élevé
        }
        
        # Zones géographiques à risque (simulées)
        self.high_risk_locations = [
            'montreal', 'quebec', 'laval', 'gatineau', 'longueuil'
        ]
        
        # Seuils de classification des risques
        self.risk_thresholds = {
            RiskLevel.LOW: (0.0, 0.3),
            RiskLevel.MEDIUM: (0.3, 0.7),
            RiskLevel.HIGH: (0.7, 1.0)
        }
    
    def predict_risk(self, request: PredictionRequest) -> PredictionResult:
        """
        Exécute une prédiction de risque complète pour un restaurant
        
        Args:
            request: Requête de prédiction avec données restaurant
            
        Returns:
            Résultat de prédiction avec probabilité et recommandations
        """
        # Initialisation du contexte
        context = self._initialize_context(request)
        
        # Calcul des facteurs de risque
        risk_factors = self._calculate_risk_factors(context)
        
        # Calcul de la probabilité de risque
        risk_probability = self._calculate_risk_probability(risk_factors)
        
        # Classification du risque
        risk_category = self._classify_risk(risk_probability)
        
        # Calcul de l'intervalle de confiance
        confidence_interval = self._calculate_confidence_interval(
            risk_probability, risk_factors
        )
        
        # Génération des recommandations
        recommendations = self._generate_recommendations(
            context, risk_factors, risk_probability
        )
        
        # Suggestion de prochaine inspection
        next_inspection = self._suggest_next_inspection(
            context, risk_category
        )
        
        # Construction du résultat
        prediction_id = f"pred_{uuid.uuid4().hex[:10]}"
        
        risk_prediction = RiskPrediction(
            risk_probability=round(risk_probability, 3),
            risk_category=risk_category,
            confidence_interval=confidence_interval,
            factors={factor.name: round(factor.value, 3) for factor in risk_factors}
        )
        
        return PredictionResult(
            prediction_id=prediction_id,
            restaurant_name=context.restaurant_name,
            risk_prediction=risk_prediction,
            recommendations=recommendations,
            next_inspection_suggested=next_inspection,
            created_at=datetime.now()
        )
    
    def _initialize_context(self, request: PredictionRequest) -> PredictionContext:
        """Initialise le contexte de prédiction"""
        restaurant_data = request.restaurant_data
        
        return PredictionContext(
            restaurant_name=restaurant_data.name,
            restaurant_type=restaurant_data.restaurant_type,
            years_in_operation=restaurant_data.years_in_operation,
            employee_count=restaurant_data.employee_count or 5,  # Valeur par défaut
            location=restaurant_data.location.lower(),
            inspection_history=restaurant_data.inspection_history,
            prediction_horizon=request.prediction_horizon,
            additional_info=restaurant_data.additional_info or {}
        )
    
    def _calculate_risk_factors(self, context: PredictionContext) -> List[RiskFactor]:
        """Calcule tous les facteurs de risque"""
        factors = []
        
        # 1. Facteur historique des inspections
        inspection_factor = self._calculate_inspection_history_factor(context)
        factors.append(RiskFactor(
            name="inspection_history",
            weight=self.risk_weights['inspection_history'],
            value=inspection_factor,
            description="Basé sur l'historique des inspections passées"
        ))
        
        # 2. Facteur type de restaurant
        restaurant_type_factor = self._calculate_restaurant_type_factor(context)
        factors.append(RiskFactor(
            name="restaurant_type",
            weight=self.risk_weights['restaurant_type'],
            value=restaurant_type_factor,
            description=f"Risque associé au type {context.restaurant_type.value}"
        ))
        
        # 3. Facteur géographique
        location_factor = self._calculate_location_factor(context)
        factors.append(RiskFactor(
            name="location_risk",
            weight=self.risk_weights['location_risk'],
            value=location_factor,
            description="Risque basé sur la localisation géographique"
        ))
        
        # 4. Facteurs opérationnels
        operational_factor = self._calculate_operational_factors(context)
        factors.append(RiskFactor(
            name="operational_factors",
            weight=self.risk_weights['operational_factors'],
            value=operational_factor,
            description="Années d'opération et taille de l'équipe"
        ))
        
        # 5. Facteurs temporels
        temporal_factor = self._calculate_temporal_factors(context)
        factors.append(RiskFactor(
            name="temporal_factors",
            weight=self.risk_weights['temporal_factors'],
            value=temporal_factor,
            description="Facteurs liés au temps et à la saisonnalité"
        ))
        
        return factors
    
    def _calculate_inspection_history_factor(self, context: PredictionContext) -> float:
        """Calcule le facteur de risque basé sur l'historique des inspections"""
        if not context.inspection_history:
            return 0.6  # Risque modéré si pas d'historique
        
        # Analyse des scores d'inspection
        recent_inspections = sorted(
            context.inspection_history, 
            key=lambda x: x.date, 
            reverse=True
        )[:5]  # 5 dernières inspections
        
        if not recent_inspections:
            return 0.6
        
        # Calcul du score moyen
        avg_score = sum(insp.score for insp in recent_inspections) / len(recent_inspections)
        
        # Conversion score (0-100) vers risque (0-1)
        # Score élevé = risque faible
        base_risk = 1.0 - (avg_score / 100.0)
        
        # Ajustement pour nombre de violations
        violation_penalty = 0
        for inspection in recent_inspections:
            violation_count = len(inspection.violations)
            violation_penalty += min(violation_count * 0.05, 0.2)  # Max 20% de pénalité
        
        violation_penalty = min(violation_penalty / len(recent_inspections), 0.3)
        
        # Facteur de récence (inspections récentes ont plus de poids)
        recency_factor = self._calculate_recency_factor(recent_inspections[0].date)
        
        final_risk = base_risk + violation_penalty
        final_risk = final_risk * recency_factor
        
        return min(max(final_risk, 0.0), 1.0)
    
    def _calculate_restaurant_type_factor(self, context: PredictionContext) -> float:
        """Calcule le facteur de risque basé sur le type de restaurant"""
        base_factor = self.restaurant_risk_factors.get(context.restaurant_type, 1.0)
        
        # Normalisation vers 0-1
        normalized = (base_factor - 0.8) / (1.4 - 0.8)
        return min(max(normalized, 0.0), 1.0)
    
    def _calculate_location_factor(self, context: PredictionContext) -> float:
        """Calcule le facteur de risque géographique"""
        location_lower = context.location.lower()
        
        # Vérification si c'est une zone à haut risque
        is_high_risk = any(city in location_lower for city in self.high_risk_locations)
        
        if is_high_risk:
            base_risk = 0.7
        else:
            base_risk = 0.3
        
        # Ajustement aléatoire pour simuler des variations locales
        variation = random.uniform(-0.1, 0.1)
        
        return min(max(base_risk + variation, 0.0), 1.0)
    
    def _calculate_operational_factors(self, context: PredictionContext) -> float:
        """Calcule les facteurs opérationnels"""
        # Facteur années d'opération (plus d'expérience = moins de risque)
        years_factor = 1.0 / (1.0 + context.years_in_operation * 0.05)
        
        # Facteur taille équipe (plus d'employés = plus de complexité)
        if context.employee_count <= 5:
            size_factor = 0.3
        elif context.employee_count <= 15:
            size_factor = 0.5
        elif context.employee_count <= 30:
            size_factor = 0.7
        else:
            size_factor = 0.9
        
        # Combinaison pondérée
        combined_factor = (years_factor * 0.6) + (size_factor * 0.4)
        
        return min(max(combined_factor, 0.0), 1.0)
    
    def _calculate_temporal_factors(self, context: PredictionContext) -> float:
        """Calcule les facteurs temporels et saisonniers"""
        current_date = datetime.now()
        
        # Facteur saisonnier (été = plus de risque)
        month = current_date.month
        if month in [6, 7, 8]:  # Été
            seasonal_factor = 0.8
        elif month in [12, 1, 2]:  # Hiver
            seasonal_factor = 0.4
        else:  # Printemps/Automne
            seasonal_factor = 0.6
        
        # Facteur horizon de prédiction (plus loin = plus d'incertitude)
        horizon_factor = min(context.prediction_horizon / 24.0, 1.0)
        
        # Combinaison
        combined = (seasonal_factor * 0.7) + (horizon_factor * 0.3)
        
        return min(max(combined, 0.0), 1.0)
    
    def _calculate_recency_factor(self, last_inspection_date: datetime) -> float:
        """Calcule le facteur de récence de la dernière inspection"""
        days_since = (datetime.now() - last_inspection_date).days
        
        if days_since <= 30:
            return 1.0
        elif days_since <= 90:
            return 0.9
        elif days_since <= 180:
            return 0.8
        elif days_since <= 365:
            return 0.7
        else:
            return 0.6
    
    def _calculate_risk_probability(self, risk_factors: List[RiskFactor]) -> float:
        """Calcule la probabilité finale de risque"""
        weighted_sum = sum(factor.weight * factor.value for factor in risk_factors)
        
        # Application d'une fonction sigmoïde pour lisser la probabilité
        probability = 1 / (1 + math.exp(-5 * (weighted_sum - 0.5)))
        
        return min(max(probability, 0.0), 1.0)
    
    def _classify_risk(self, probability: float) -> RiskLevel:
        """Classifie le niveau de risque basé sur la probabilité"""
        for risk_level, (min_prob, max_prob) in self.risk_thresholds.items():
            if min_prob <= probability < max_prob:
                return risk_level
        
        return RiskLevel.HIGH  # Par défaut si > 0.7
    
    def _calculate_confidence_interval(
        self, 
        probability: float, 
        risk_factors: List[RiskFactor]
    ) -> Tuple[float, float]:
        """Calcule l'intervalle de confiance de la prédiction"""
        # Calcul de l'incertitude basée sur la variance des facteurs
        factor_values = [factor.value for factor in risk_factors]
        variance = sum((v - probability) ** 2 for v in factor_values) / len(factor_values)
        
        # Largeur de l'intervalle basée sur la variance
        interval_width = min(math.sqrt(variance) * 0.5, 0.2)
        
        lower_bound = max(probability - interval_width, 0.0)
        upper_bound = min(probability + interval_width, 1.0)
        
        return (round(lower_bound, 3), round(upper_bound, 3))
    
    def _generate_recommendations(
        self, 
        context: PredictionContext, 
        risk_factors: List[RiskFactor], 
        probability: float
    ) -> List[str]:
        """Génère des recommandations personnalisées"""
        recommendations = []
        
        # Recommandations basées sur le niveau de risque
        if probability >= 0.7:
            recommendations.extend([
                "Inspection prioritaire recommandée dans les 30 jours",
                "Surveillance accrue des pratiques d'hygiène alimentaire",
                "Formation obligatoire du personnel sur la sécurité alimentaire"
            ])
        elif probability >= 0.4:
            recommendations.extend([
                "Inspection de routine dans les 60-90 jours",
                "Vérification des procédures de contrôle des températures",
                "Révision des protocoles de nettoyage et désinfection"
            ])
        else:
            recommendations.extend([
                "Maintenir les bonnes pratiques actuelles",
                "Inspection de routine selon le calendrier standard"
            ])
        
        # Recommandations spécifiques par facteur de risque
        for factor in risk_factors:
            if factor.value > 0.7:
                if factor.name == "inspection_history":
                    recommendations.append("Amélioration urgente requise suite aux inspections précédentes")
                elif factor.name == "restaurant_type":
                    recommendations.append(f"Attention particulière aux risques liés au type {context.restaurant_type.value}")
                elif factor.name == "location_risk":
                    recommendations.append("Surveillance renforcée due à la localisation à risque")
                elif factor.name == "operational_factors":
                    recommendations.append("Révision des procédures opérationnelles recommandée")
        
        # Recommandations saisonnières
        current_month = datetime.now().month
        if current_month in [6, 7, 8]:
            recommendations.append("Vigilance accrue pendant la période estivale")
        
        # Limitation du nombre de recommandations
        return recommendations[:6]
    
    def _suggest_next_inspection(
        self, 
        context: PredictionContext, 
        risk_category: RiskLevel
    ) -> datetime:
        """Suggère la date de la prochaine inspection"""
        base_date = datetime.now()
        
        # Délais selon le niveau de risque
        if risk_category == RiskLevel.HIGH:
            days_to_add = random.randint(15, 45)
        elif risk_category == RiskLevel.MEDIUM:
            days_to_add = random.randint(60, 120)
        else:  # LOW
            days_to_add = random.randint(180, 365)
        
        # Ajustement selon l'historique
        if context.inspection_history:
            last_inspection = max(context.inspection_history, key=lambda x: x.date)
            days_since_last = (datetime.now() - last_inspection.date).days
            
            if days_since_last > 365:  # Plus d'un an
                days_to_add = min(days_to_add, 60)
        
        return base_date + timedelta(days=days_to_add)
