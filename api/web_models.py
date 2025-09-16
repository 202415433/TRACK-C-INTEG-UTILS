# ===========================================
# File: api/web_models.py
# Purpose: Modèles adaptés pour les interfaces web
# ===========================================

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum
from datetime import datetime


class RiskLevel(str, Enum):
    """Niveaux de risque disponibles"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class WebSimulationRequest(BaseModel):
    """Modèle de requête pour la simulation SPV via interface web"""
    duration: int = Field(..., ge=1, le=60, description="Durée en mois")
    budget: float = Field(..., ge=1000, description="Budget total")
    risk_level: RiskLevel = Field(..., description="Niveau de risque accepté")
    team_size: Optional[int] = Field(default=5, ge=1, le=50, description="Taille de l'équipe")
    location: Optional[str] = Field(default="", description="Localisation du projet")
    
    class Config:
        json_schema_extra = {
            "example": {
                "duration": 12,
                "budget": 50000,
                "risk_level": "medium",
                "team_size": 5,
                "location": "Paris, France"
            }
        }


class WebPredictionRequest(BaseModel):
    """Modèle de requête pour la prédiction MAPAQ via interface web"""
    historical_incidents: int = Field(..., ge=0, le=100, description="Nombre d'incidents passés")
    team_experience: float = Field(..., ge=0, le=50, description="Expérience moyenne équipe en années")
    project_complexity: int = Field(..., ge=1, le=10, description="Complexité du projet (1-10)")
    budget: float = Field(..., ge=1000, description="Budget du projet")
    project_type: str = Field(..., description="Type de projet")
    geographical_region: str = Field(..., description="Région géographique")
    regulatory_constraints: Optional[str] = Field(default="", description="Contraintes réglementaires")
    
    class Config:
        json_schema_extra = {
            "example": {
                "historical_incidents": 3,
                "team_experience": 5.5,
                "project_complexity": 7,
                "budget": 100000,
                "project_type": "software",
                "geographical_region": "europe",
                "regulatory_constraints": "RGPD, SOX"
            }
        }


class WebSimulationResult(BaseModel):
    """Résultat de simulation SPV pour interface web"""
    simulation_id: str = Field(..., description="ID unique de la simulation")
    total_cost: float = Field(..., description="Coût total estimé")
    confidence_score: float = Field(..., ge=0, le=1, description="Score de confiance")
    estimated_duration: int = Field(..., description="Durée estimée en mois")
    cost_breakdown: Dict[str, float] = Field(..., description="Répartition des coûts")
    risk_assessment: Dict[str, Any] = Field(..., description="Évaluation des risques")
    recommendations: List[str] = Field(default=[], description="Recommandations")
    created_at: datetime = Field(default_factory=datetime.now)


class WebPredictionResult(BaseModel):
    """Résultat de prédiction MAPAQ pour interface web"""
    prediction_id: str = Field(..., description="ID unique de la prédiction")
    risk_score: float = Field(..., ge=0, le=1, description="Score de risque")
    risk_level: RiskLevel = Field(..., description="Niveau de risque")
    confidence_interval: Dict[str, float] = Field(..., description="Intervalle de confiance")
    risk_factors: Dict[str, float] = Field(..., description="Facteurs de risque")
    recommendations: List[str] = Field(default=[], description="Recommandations")
    created_at: datetime = Field(default_factory=datetime.now)
