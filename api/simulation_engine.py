"""
Moteur de simulation SPV avancé pour Track C Integration
Inspiré de l'architecture Track-A-FACE
"""
import uuid
import math
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass
from enum import Enum

from .models import SimulationRequest, SimulationResult, RiskLevel
from .config import BUSINESS_CONSTANTS


class CostCategory(str, Enum):
    """Catégories de coûts SPV"""
    PERSONNEL = "personnel"
    EQUIPMENT = "equipment" 
    INFRASTRUCTURE = "infrastructure"
    OPERATIONS = "operations"
    CONTINGENCY = "contingency"


@dataclass
class CostComponent:
    """Composant de coût détaillé"""
    category: CostCategory
    name: str
    base_amount: float
    monthly_amounts: List[float]
    formula: str
    factors: Dict[str, Any]


@dataclass
class SimulationContext:
    """Contexte de simulation avec tous les paramètres calculés"""
    request: SimulationRequest
    simulation_id: str
    base_monthly_cost: float
    risk_multiplier: float
    inflation_rate: float
    contingency_rate: float
    seasonal_factors: List[float]
    market_conditions: Dict[str, float]


class SPVSimulationEngine:
    """Moteur de simulation SPV avancé"""
    
    def __init__(self):
        self.constants = BUSINESS_CONSTANTS
        self.cost_categories = {
            CostCategory.PERSONNEL: 0.45,      # 45% du coût total
            CostCategory.EQUIPMENT: 0.25,      # 25% du coût total
            CostCategory.INFRASTRUCTURE: 0.15, # 15% du coût total
            CostCategory.OPERATIONS: 0.15      # 15% du coût total
        }
        
    def run_simulation(self, request: SimulationRequest) -> SimulationResult:
        """
        Exécute une simulation complète de coûts SPV
        """
        # Initialisation du contexte
        context = self._initialize_context(request)
        
        # Calcul des composants de coût
        cost_components = self._calculate_cost_components(context)
        
        # Génération de la répartition mensuelle
        monthly_breakdown = self._generate_monthly_breakdown(context, cost_components)
        
        # Calcul du coût total
        total_cost = self._calculate_total_cost(monthly_breakdown, context.contingency_rate)
        
        # Évaluation de la confiance
        confidence_score = self._calculate_confidence_score(context, cost_components)
        
        # Génération des recommandations
        recommendations = self._generate_recommendations(context, cost_components, total_cost)
        
        return SimulationResult(
            simulation_id=context.simulation_id,
            total_cost=round(total_cost, 2),
            monthly_breakdown=monthly_breakdown,
            risk_assessment=request.risk_level,
            confidence_score=confidence_score,
            recommendations=recommendations
        )
    
    def _initialize_context(self, request: SimulationRequest) -> SimulationContext:
        """Initialise le contexte de simulation"""
        simulation_id = f"sim_{uuid.uuid4().hex[:10]}"
        
        # Coût de base selon les constantes métier
        base_monthly_cost = self.constants["spv_base_monthly_cost"]
        
        # Multiplicateur de risque
        risk_multiplier = self.constants["spv_risk_multipliers"][request.risk_level.value]
        
        # Paramètres de simulation
        inflation_rate = request.parameters.get('inflation_rate', self.constants["spv_default_inflation"])
        contingency_rate = request.parameters.get('contingency', self.constants["spv_default_contingency"])
        
        # Facteurs saisonniers (variation cyclique)
        seasonal_factors = self._calculate_seasonal_factors(request.duration)
        
        # Conditions de marché simulées
        market_conditions = self._simulate_market_conditions(request)
        
        return SimulationContext(
            request=request,
            simulation_id=simulation_id,
            base_monthly_cost=base_monthly_cost,
            risk_multiplier=risk_multiplier,
            inflation_rate=inflation_rate,
            contingency_rate=contingency_rate,
            seasonal_factors=seasonal_factors,
            market_conditions=market_conditions
        )
    
    def _calculate_seasonal_factors(self, duration: int) -> List[float]:
        """Calcule les facteurs saisonniers pour chaque mois"""
        factors = []
        for month in range(duration):
            # Variation saisonnière sinusoïdale avec pic en été/hiver
            seasonal = 1 + 0.08 * math.sin(month * 2 * math.pi / 12)
            # Ajout d'une variation aléatoire légère
            noise = random.uniform(-0.02, 0.02)
            factors.append(max(0.85, min(1.15, seasonal + noise)))
        return factors
    
    def _simulate_market_conditions(self, request: SimulationRequest) -> Dict[str, float]:
        """Simule les conditions de marché"""
        # Simulation basée sur le niveau de risque et la durée
        base_volatility = {
            RiskLevel.LOW: 0.02,
            RiskLevel.MEDIUM: 0.05,
            RiskLevel.HIGH: 0.08
        }[request.risk_level]
        
        # Ajustement selon la durée (plus long = plus volatil)
        duration_factor = min(1.5, 1 + (request.duration - 12) * 0.02)
        
        return {
            "market_volatility": base_volatility * duration_factor,
            "economic_stability": random.uniform(0.9, 1.1),
            "sector_growth": random.uniform(0.98, 1.05),
            "competition_factor": random.uniform(0.95, 1.08)
        }
    
    def _calculate_cost_components(self, context: SimulationContext) -> List[CostComponent]:
        """Calcule tous les composants de coût"""
        components = []
        
        # Coût de base ajusté
        adjusted_base_cost = (context.base_monthly_cost * 
                            context.risk_multiplier * 
                            context.market_conditions["economic_stability"])
        
        # Coûts par catégorie
        for category, percentage in self.cost_categories.items():
            base_amount = adjusted_base_cost * percentage
            
            # Calcul mensuel pour cette catégorie
            monthly_amounts = []
            for month in range(context.request.duration):
                # Facteur d'inflation progressive
                inflation_factor = (1 + context.inflation_rate) ** (month / 12)
                
                # Facteur saisonnier
                seasonal_factor = context.seasonal_factors[month]
                
                # Facteur de catégorie spécifique
                category_factor = self._get_category_factor(category, month, context)
                
                monthly_cost = (base_amount * 
                              inflation_factor * 
                              seasonal_factor * 
                              category_factor)
                
                monthly_amounts.append(round(monthly_cost, 2))
            
            # Création du composant
            component = CostComponent(
                category=category,
                name=self._get_category_name(category),
                base_amount=base_amount,
                monthly_amounts=monthly_amounts,
                formula=self._get_category_formula(category),
                factors={
                    "risk_multiplier": context.risk_multiplier,
                    "market_stability": context.market_conditions["economic_stability"],
                    "category_percentage": percentage
                }
            )
            components.append(component)
        
        return components
    
    def _get_category_factor(self, category: CostCategory, month: int, context: SimulationContext) -> float:
        """Calcule le facteur spécifique à une catégorie de coût"""
        factors = {
            CostCategory.PERSONNEL: 1.0 + (month * 0.005),  # Augmentation graduelle salaires
            CostCategory.EQUIPMENT: 1.0 - (month * 0.002),  # Dépréciation équipement
            CostCategory.INFRASTRUCTURE: 1.0 + random.uniform(-0.01, 0.02),  # Variation légère
            CostCategory.OPERATIONS: context.market_conditions["competition_factor"]  # Impact concurrence
        }
        return factors.get(category, 1.0)
    
    def _get_category_name(self, category: CostCategory) -> str:
        """Retourne le nom lisible de la catégorie"""
        names = {
            CostCategory.PERSONNEL: "Coûts de personnel",
            CostCategory.EQUIPMENT: "Équipement et matériel",
            CostCategory.INFRASTRUCTURE: "Infrastructure et locaux",
            CostCategory.OPERATIONS: "Opérations et maintenance"
        }
        return names[category]
    
    def _get_category_formula(self, category: CostCategory) -> str:
        """Retourne la formule de calcul pour la catégorie"""
        formulas = {
            CostCategory.PERSONNEL: "base_cost × risk_factor × (1 + monthly_increase)",
            CostCategory.EQUIPMENT: "base_cost × risk_factor × depreciation_factor",
            CostCategory.INFRASTRUCTURE: "base_cost × risk_factor × market_factor",
            CostCategory.OPERATIONS: "base_cost × risk_factor × competition_factor"
        }
        return formulas[category]
    
    def _generate_monthly_breakdown(self, context: SimulationContext, 
                                  components: List[CostComponent]) -> List[float]:
        """Génère la répartition mensuelle totale"""
        monthly_totals = []
        
        for month in range(context.request.duration):
            monthly_total = sum(comp.monthly_amounts[month] for comp in components)
            monthly_totals.append(round(monthly_total, 2))
        
        return monthly_totals
    
    def _calculate_total_cost(self, monthly_breakdown: List[float], contingency_rate: float) -> float:
        """Calcule le coût total avec contingence"""
        base_total = sum(monthly_breakdown)
        return base_total * (1 + contingency_rate)
    
    def _calculate_confidence_score(self, context: SimulationContext, 
                                  components: List[CostComponent]) -> float:
        """Calcule le score de confiance de la simulation"""
        base_confidence = 0.85
        
        # Facteurs d'ajustement
        duration_factor = self._get_duration_confidence_factor(context.request.duration)
        risk_factor = self._get_risk_confidence_factor(context.request.risk_level)
        market_factor = self._get_market_confidence_factor(context.market_conditions)
        budget_factor = self._get_budget_confidence_factor(context.request.budget, 
                                                         sum(comp.monthly_amounts[0] for comp in components))
        
        # Calcul final
        confidence = (base_confidence + 
                     duration_factor + 
                     risk_factor + 
                     market_factor + 
                     budget_factor)
        
        return max(0.4, min(0.98, confidence))
    
    def _get_duration_confidence_factor(self, duration: int) -> float:
        """Facteur de confiance basé sur la durée"""
        if duration <= 6:
            return 0.05  # Court terme = plus fiable
        elif duration <= 12:
            return 0.0   # Durée standard
        elif duration <= 24:
            return -0.05 # Long terme = moins fiable
        else:
            return -0.1  # Très long terme = incertain
    
    def _get_risk_confidence_factor(self, risk_level: RiskLevel) -> float:
        """Facteur de confiance basé sur le niveau de risque"""
        return {
            RiskLevel.LOW: 0.05,
            RiskLevel.MEDIUM: 0.0,
            RiskLevel.HIGH: -0.08
        }[risk_level]
    
    def _get_market_confidence_factor(self, market_conditions: Dict[str, float]) -> float:
        """Facteur de confiance basé sur les conditions de marché"""
        volatility = market_conditions["market_volatility"]
        stability = market_conditions["economic_stability"]
        
        # Plus de volatilité = moins de confiance
        volatility_impact = -volatility * 2
        
        # Plus de stabilité = plus de confiance
        stability_impact = (stability - 1.0) * 0.5
        
        return volatility_impact + stability_impact
    
    def _get_budget_confidence_factor(self, budget: float, estimated_monthly: float) -> float:
        """Facteur de confiance basé sur l'adéquation budget/estimation"""
        if budget <= 0:
            return 0.0
        
        monthly_budget = budget / 12  # Approximation budget mensuel
        ratio = estimated_monthly / monthly_budget
        
        if ratio <= 0.8:
            return 0.03  # Budget largement suffisant
        elif ratio <= 1.0:
            return 0.01  # Budget adéquat
        elif ratio <= 1.2:
            return -0.02 # Budget serré
        else:
            return -0.05 # Budget insuffisant
    
    def _generate_recommendations(self, context: SimulationContext, 
                                components: List[CostComponent], 
                                total_cost: float) -> List[str]:
        """Génère des recommandations personnalisées"""
        recommendations = []
        
        # Analyse budget vs coût
        if context.request.budget > 0:
            budget_ratio = total_cost / context.request.budget
            if budget_ratio > 1.1:
                recommendations.append(
                    f"⚠️ Budget insuffisant. Dépassement estimé: {(budget_ratio - 1) * 100:.1f}%"
                )
            elif budget_ratio > 1.0:
                recommendations.append(
                    f"⚠️ Budget serré. Risque de dépassement: {(budget_ratio - 1) * 100:.1f}%"
                )
            elif budget_ratio < 0.8:
                recommendations.append(
                    f"✅ Budget confortable. Marge disponible: {(1 - budget_ratio) * 100:.1f}%"
                )
        
        # Recommandations selon le niveau de risque
        if context.request.risk_level == RiskLevel.HIGH:
            recommendations.extend([
                "🔍 Surveillance renforcée recommandée pour projet à haut risque",
                "📊 Révision mensuelle des coûts conseillée",
                "🛡️ Considérer une assurance projet supplémentaire"
            ])
        
        # Recommandations selon la durée
        if context.request.duration > 18:
            recommendations.extend([
                "📅 Révision trimestrielle obligatoire pour projet long terme",
                "📈 Indexation des coûts sur l'inflation recommandée"
            ])
        
        # Recommandations selon les conditions de marché
        if context.market_conditions["market_volatility"] > 0.06:
            recommendations.append(
                "📊 Marché volatil détecté. Prévoir des ajustements fréquents"
            )
        
        # Recommandations sur la contingence
        if context.contingency_rate < 0.15:
            recommendations.append(
                "💰 Augmenter la réserve de contingence à 15% minimum"
            )
        
        # Recommandations par catégorie de coût dominante
        max_category = max(components, key=lambda c: sum(c.monthly_amounts))
        if max_category.category == CostCategory.PERSONNEL:
            recommendations.append(
                "👥 Coûts de personnel dominants. Optimiser la gestion RH"
            )
        elif max_category.category == CostCategory.EQUIPMENT:
            recommendations.append(
                "🔧 Coûts d'équipement élevés. Évaluer location vs achat"
            )
        
        return recommendations[:8]  # Limiter à 8 recommandations max
