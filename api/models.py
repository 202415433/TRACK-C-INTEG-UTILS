"""
Models et schémas Pydantic pour l'API Track C Integration
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum
from datetime import datetime


class RiskLevel(str, Enum):
    """Niveaux de risque disponibles"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class RestaurantType(str, Enum):
    """Types de restaurants"""
    FAST_FOOD = "fast_food"
    RESTAURANT = "restaurant"
    CAFE = "cafe"
    BAR = "bar"
    CATERING = "catering"


class SimulationRequest(BaseModel):
    """Modèle de requête pour la simulation SPV"""
    duration: int = Field(..., ge=1, le=60, description="Durée en mois")
    budget: float = Field(..., ge=1000, description="Budget total en CAD")
    risk_level: RiskLevel = Field(..., description="Niveau de risque accepté")
    parameters: Optional[Dict[str, Any]] = Field(default={}, description="Paramètres additionnels")
    
    class Config:
        schema_extra = {
            "example": {
                "duration": 12,
                "budget": 50000,
                "risk_level": "medium",
                "parameters": {
                    "inflation_rate": 0.03,
                    "contingency": 0.15
                }
            }
        }


class SimulationResult(BaseModel):
    """Modèle de réponse pour la simulation SPV"""
    simulation_id: str = Field(..., description="ID unique de la simulation")
    total_cost: float = Field(..., description="Coût total estimé")
    monthly_breakdown: List[float] = Field(..., description="Répartition mensuelle des coûts")
    risk_assessment: RiskLevel = Field(..., description="Évaluation du risque")
    confidence_score: float = Field(..., ge=0, le=1, description="Score de confiance")
    recommendations: List[str] = Field(default=[], description="Recommandations")
    created_at: datetime = Field(default_factory=datetime.now)
    
    class Config:
        schema_extra = {
            "example": {
                "simulation_id": "sim_123456789",
                "total_cost": 52500.00,
                "monthly_breakdown": [4375.00] * 12,
                "risk_assessment": "medium",
                "confidence_score": 0.85,
                "recommendations": [
                    "Considérer une réserve de contingence de 15%",
                    "Réviser les coûts trimestriellement"
                ],
                "created_at": "2024-01-15T10:30:00"
            }
        }


class InspectionHistory(BaseModel):
    """Historique d'inspection d'un restaurant"""
    date: datetime = Field(..., description="Date de l'inspection")
    score: int = Field(..., ge=0, le=100, description="Score d'inspection")
    violations: List[str] = Field(default=[], description="Liste des violations")
    inspector_notes: Optional[str] = Field(None, description="Notes de l'inspecteur")


class RestaurantData(BaseModel):
    """Données d'un restaurant pour la prédiction"""
    name: str = Field(..., description="Nom du restaurant")
    location: str = Field(..., description="Localisation (ville, province)")
    restaurant_type: RestaurantType = Field(..., description="Type de restaurant")
    years_in_operation: int = Field(..., ge=0, description="Années d'opération")
    employee_count: Optional[int] = Field(None, ge=1, description="Nombre d'employés")
    inspection_history: List[InspectionHistory] = Field(default=[], description="Historique des inspections")
    additional_info: Optional[Dict[str, Any]] = Field(default={}, description="Informations additionnelles")


class PredictionRequest(BaseModel):
    """Modèle de requête pour la prédiction MAPAQ"""
    restaurant_data: RestaurantData = Field(..., description="Données du restaurant")
    prediction_horizon: int = Field(default=6, ge=1, le=24, description="Horizon de prédiction en mois")
    
    class Config:
        schema_extra = {
            "example": {
                "restaurant_data": {
                    "name": "Restaurant Chez Marie",
                    "location": "Montreal, QC",
                    "restaurant_type": "restaurant",
                    "years_in_operation": 5,
                    "employee_count": 12,
                    "inspection_history": [
                        {
                            "date": "2023-06-15T14:30:00",
                            "score": 85,
                            "violations": ["Température réfrigérateur"],
                            "inspector_notes": "Amélioration nécessaire"
                        }
                    ]
                },
                "prediction_horizon": 6
            }
        }


class RiskPrediction(BaseModel):
    """Résultat de prédiction de risque"""
    risk_probability: float = Field(..., ge=0, le=1, description="Probabilité de risque")
    risk_category: RiskLevel = Field(..., description="Catégorie de risque")
    confidence_interval: tuple[float, float] = Field(..., description="Intervalle de confiance")
    factors: Dict[str, float] = Field(..., description="Facteurs contributeurs")


class PredictionResult(BaseModel):
    """Modèle de réponse pour la prédiction MAPAQ"""
    prediction_id: str = Field(..., description="ID unique de la prédiction")
    restaurant_name: str = Field(..., description="Nom du restaurant")
    risk_prediction: RiskPrediction = Field(..., description="Prédiction de risque")
    recommendations: List[str] = Field(default=[], description="Recommandations")
    next_inspection_suggested: Optional[datetime] = Field(None, description="Date d'inspection suggérée")
    created_at: datetime = Field(default_factory=datetime.now)
    
    class Config:
        schema_extra = {
            "example": {
                "prediction_id": "pred_987654321",
                "restaurant_name": "Restaurant Chez Marie",
                "risk_prediction": {
                    "risk_probability": 0.35,
                    "risk_category": "medium",
                    "confidence_interval": [0.25, 0.45],
                    "factors": {
                        "inspection_history": 0.4,
                        "location": 0.2,
                        "restaurant_type": 0.3,
                        "years_operation": 0.1
                    }
                },
                "recommendations": [
                    "Surveillance accrue des températures",
                    "Formation du personnel recommandée"
                ],
                "next_inspection_suggested": "2024-03-15T10:00:00",
                "created_at": "2024-01-15T10:30:00"
            }
        }


class APIResponse(BaseModel):
    """Modèle de réponse API générique"""
    success: bool = Field(..., description="Statut de succès")
    message: str = Field(..., description="Message de réponse")
    data: Optional[Any] = Field(None, description="Données de réponse")
    error_code: Optional[str] = Field(None, description="Code d'erreur si applicable")


class HealthCheck(BaseModel):
    """Modèle pour le health check"""
    status: str = Field(..., description="Statut du service")
    version: str = Field(..., description="Version de l'API")
    timestamp: datetime = Field(default_factory=datetime.now)
    services: Dict[str, str] = Field(..., description="Statut des services")
