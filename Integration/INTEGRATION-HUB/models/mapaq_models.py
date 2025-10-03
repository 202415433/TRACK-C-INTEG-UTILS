"""
Modèles Pydantic pour Track B - MAPAQ
Validation et sérialisation des données pour le système prédictif de risques sanitaires
"""

from pydantic import BaseModel, Field, validator
from typing import Dict, List, Any, Optional
from datetime import datetime
from enum import Enum

class RiskCategory(str, Enum):
    """Catégories de risque MAPAQ"""
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"

class RestaurantTheme(str, Enum):
    """Thèmes de restaurants MAPAQ"""
    FAST_FOOD = "fast_food"
    RESTAURANT = "restaurant"
    BAR = "bar"
    CAFE = "cafe"
    BOULANGERIE = "boulangerie"
    PIZZERIA = "pizzeria"
    TRAITEUR = "traiteur"
    FOOD_TRUCK = "food_truck"
    AUTRE = "autre"

class RestaurantSize(str, Enum):
    """Tailles de restaurants"""
    PETIT = "petit"
    MOYEN = "moyen"
    GRAND = "grand"
    TRES_GRAND = "tres_grand"

class AnalysisType(str, Enum):
    """Types d'analyse disponibles"""
    RISK_ASSESSMENT = "risk_assessment"
    COMPLIANCE_CHECK = "compliance_check"
    TREND_ANALYSIS = "trend_analysis"
    GEOGRAPHIC_ANALYSIS = "geographic_analysis"

# ========== MODÈLES DE REQUÊTE ==========

class RestaurantInput(BaseModel):
    """Données d'entrée pour un restaurant"""
    id: Optional[str] = Field(None, description="ID unique du restaurant")
    nom: str = Field(..., description="Nom du restaurant", min_length=1, max_length=200)
    theme: RestaurantTheme = Field(..., description="Thème/type du restaurant")
    taille: RestaurantSize = Field(..., description="Taille du restaurant")
    zone: str = Field(..., description="Zone géographique", min_length=1, max_length=100)
    adresse: str = Field(..., description="Adresse complète", min_length=5, max_length=500)
    latitude: Optional[float] = Field(None, ge=-90, le=90, description="Latitude GPS")
    longitude: Optional[float] = Field(None, ge=-180, le=180, description="Longitude GPS")
    
    # Données historiques optionnelles
    derniere_inspection: Optional[str] = Field(None, description="Date dernière inspection (ISO format)")
    historique_infractions: Optional[List[str]] = Field(default_factory=list, description="Historique des infractions")
    nombre_employes: Optional[int] = Field(None, ge=0, le=1000, description="Nombre d'employés")
    chiffre_affaires_annuel: Optional[float] = Field(None, ge=0, description="CA annuel estimé")
    
    class Config:
        schema_extra = {
            "example": {
                "nom": "Restaurant Le Gourmet",
                "theme": "restaurant",
                "taille": "moyen",
                "zone": "Centre-ville",
                "adresse": "123 Rue Saint-Denis, Montréal, QC H2X 3K8",
                "latitude": 45.5088,
                "longitude": -73.5878,
                "nombre_employes": 12,
                "historique_infractions": ["Température réfrigération", "Nettoyage surfaces"]
            }
        }

class PredictionRequest(BaseModel):
    """Requête de prédiction de risque"""
    restaurant: RestaurantInput = Field(..., description="Données du restaurant")
    options: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Options de prédiction")
    
    @validator('options')
    def validate_options(cls, v):
        allowed_options = ['include_factors', 'include_recommendations', 'confidence_threshold']
        for key in v.keys():
            if key not in allowed_options:
                raise ValueError(f"Option non supportée: {key}")
        return v

class BatchAnalysisRequest(BaseModel):
    """Requête d'analyse en lot"""
    restaurants: List[RestaurantInput] = Field(..., min_items=1, max_items=100, description="Liste des restaurants")
    analysis_type: AnalysisType = Field(default=AnalysisType.RISK_ASSESSMENT, description="Type d'analyse")
    options: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Options d'analyse")
    
    @validator('restaurants')
    def validate_restaurants_count(cls, v):
        if len(v) > 100:
            raise ValueError("Maximum 100 restaurants par lot")
        return v

class DashboardFilters(BaseModel):
    """Filtres pour le dashboard"""
    zone: Optional[str] = Field(None, description="Filtrer par zone")
    theme: Optional[RestaurantTheme] = Field(None, description="Filtrer par thème")
    risk_category: Optional[RiskCategory] = Field(None, description="Filtrer par catégorie de risque")
    date_from: Optional[str] = Field(None, description="Date de début (ISO format)")
    date_to: Optional[str] = Field(None, description="Date de fin (ISO format)")
    limit: Optional[int] = Field(50, ge=1, le=1000, description="Nombre maximum de résultats")
    offset: Optional[int] = Field(0, ge=0, description="Décalage pour pagination")

# ========== MODÈLES DE RÉPONSE ==========

class RiskFactors(BaseModel):
    """Facteurs de risque détaillés"""
    theme_risk: float = Field(..., ge=0, le=1, description="Risque lié au thème")
    size_risk: float = Field(..., ge=0, le=1, description="Risque lié à la taille")
    location_risk: float = Field(..., ge=0, le=1, description="Risque lié à la localisation")
    history_risk: float = Field(..., ge=0, le=1, description="Risque lié à l'historique")
    temporal_risk: float = Field(..., ge=0, le=1, description="Risque temporel")

class PredictionResult(BaseModel):
    """Résultat de prédiction de risque"""
    score_risque: float = Field(..., ge=0, le=1, description="Score de risque (0-1)")
    categorie_risque: RiskCategory = Field(..., description="Catégorie de risque")
    probabilite_infraction: float = Field(..., ge=0, le=1, description="Probabilité d'infraction")
    confiance: float = Field(..., ge=0, le=1, description="Niveau de confiance")
    facteurs_risque: RiskFactors = Field(..., description="Facteurs de risque détaillés")
    recommandations: List[str] = Field(..., description="Recommandations d'action")

class PredictionResponse(BaseModel):
    """Réponse complète de prédiction"""
    prediction_id: str = Field(..., description="ID unique de la prédiction")
    restaurant_id: str = Field(..., description="ID du restaurant")
    user_id: str = Field(..., description="ID de l'utilisateur")
    input_data: RestaurantInput = Field(..., description="Données d'entrée")
    prediction: PredictionResult = Field(..., description="Résultat de prédiction")
    metadata: Dict[str, Any] = Field(..., description="Métadonnées de traitement")
    
    class Config:
        schema_extra = {
            "example": {
                "prediction_id": "pred_12345",
                "restaurant_id": "rest_67890",
                "user_id": "user_123",
                "prediction": {
                    "score_risque": 0.65,
                    "categorie_risque": "Medium",
                    "probabilite_infraction": 0.42,
                    "confiance": 0.87,
                    "facteurs_risque": {
                        "theme_risk": 0.6,
                        "size_risk": 0.4,
                        "location_risk": 0.7,
                        "history_risk": 0.8,
                        "temporal_risk": 0.3
                    },
                    "recommandations": [
                        "Inspection recommandée dans les 60 jours",
                        "Vérification des procédures de nettoyage"
                    ]
                }
            }
        }

class GeographicZone(BaseModel):
    """Zone géographique avec statistiques"""
    zone: str = Field(..., description="Nom de la zone")
    count: int = Field(..., ge=0, description="Nombre de restaurants")
    avg_risk: float = Field(..., ge=0, le=1, description="Risque moyen")
    latitude: Optional[float] = Field(None, description="Latitude centre zone")
    longitude: Optional[float] = Field(None, description="Longitude centre zone")

class TemporalTrend(BaseModel):
    """Tendance temporelle"""
    period: str = Field(..., description="Période (mois, semaine, etc.)")
    count: int = Field(..., ge=0, description="Nombre de prédictions")
    avg_risk: float = Field(..., ge=0, le=1, description="Risque moyen")
    timestamp: str = Field(..., description="Timestamp de la période")

class ActiveAlert(BaseModel):
    """Alerte active"""
    id: str = Field(..., description="ID de l'alerte")
    type: str = Field(..., description="Type d'alerte")
    message: str = Field(..., description="Message d'alerte")
    severity: str = Field(..., description="Niveau de sévérité")
    created_at: str = Field(..., description="Date de création")
    zone: Optional[str] = Field(None, description="Zone concernée")

class InspectionStats(BaseModel):
    """Statistiques d'inspection"""
    pending_inspections: int = Field(..., ge=0, description="Inspections en attente")
    completed_this_month: int = Field(..., ge=0, description="Inspections complétées ce mois")
    overdue_inspections: int = Field(..., ge=0, description="Inspections en retard")
    average_inspection_interval: float = Field(..., ge=0, description="Intervalle moyen entre inspections")

class DashboardData(BaseModel):
    """Données complètes du dashboard"""
    user_id: str = Field(..., description="ID de l'utilisateur")
    filters_applied: DashboardFilters = Field(..., description="Filtres appliqués")
    summary: Dict[str, Any] = Field(..., description="Résumé statistique")
    risk_distribution: Dict[str, int] = Field(..., description="Répartition des risques")
    geographic_data: Dict[str, List[GeographicZone]] = Field(..., description="Données géographiques")
    temporal_trends: Dict[str, List[TemporalTrend]] = Field(..., description="Tendances temporelles")
    active_alerts: List[ActiveAlert] = Field(..., description="Alertes actives")
    inspection_stats: InspectionStats = Field(..., description="Statistiques d'inspection")
    generated_at: str = Field(..., description="Date de génération")
    cache_info: Dict[str, Any] = Field(..., description="Informations de cache")

class BatchAnalysisResult(BaseModel):
    """Résultat d'analyse en lot"""
    batch_id: str = Field(..., description="ID du lot")
    user_id: str = Field(..., description="ID de l'utilisateur")
    analysis_type: AnalysisType = Field(..., description="Type d'analyse")
    input_count: int = Field(..., ge=0, description="Nombre d'entrées")
    results: List[PredictionResponse] = Field(..., description="Résultats de prédiction")
    errors: List[Dict[str, Any]] = Field(..., description="Erreurs rencontrées")
    statistics: Dict[str, Any] = Field(..., description="Statistiques du lot")
    metadata: Dict[str, Any] = Field(..., description="Métadonnées de traitement")

class HealthCheckResponse(BaseModel):
    """Réponse de vérification de santé"""
    service: str = Field(..., description="Nom du service")
    status: str = Field(..., description="Statut du service")
    track_b_available: bool = Field(..., description="Disponibilité Track B")
    components: Dict[str, bool] = Field(..., description="Statut des composants")
    timestamp: str = Field(..., description="Timestamp de vérification")
    version: str = Field(..., description="Version du service")

class ErrorResponse(BaseModel):
    """Réponse d'erreur standardisée"""
    error: bool = Field(True, description="Indicateur d'erreur")
    message: str = Field(..., description="Message d'erreur")
    error_code: Optional[str] = Field(None, description="Code d'erreur")
    details: Optional[Dict[str, Any]] = Field(None, description="Détails supplémentaires")
    timestamp: str = Field(..., description="Timestamp de l'erreur")

# ========== EXEMPLES DE DONNÉES ==========

PREDICTION_REQUEST_EXAMPLE = {
    "restaurant": {
        "nom": "Bistro du Quartier",
        "theme": "restaurant",
        "taille": "moyen",
        "zone": "Plateau Mont-Royal",
        "adresse": "456 Avenue Mont-Royal E, Montréal, QC H2T 1C8",
        "latitude": 45.5276,
        "longitude": -73.5785,
        "nombre_employes": 8,
        "historique_infractions": ["Température réfrigération"]
    },
    "options": {
        "include_factors": True,
        "include_recommendations": True,
        "confidence_threshold": 0.7
    }
}

BATCH_ANALYSIS_REQUEST_EXAMPLE = {
    "restaurants": [
        {
            "nom": "Pizza Express",
            "theme": "pizzeria",
            "taille": "petit",
            "zone": "Centre-ville",
            "adresse": "789 Rue Sainte-Catherine O, Montréal, QC H3B 1A8"
        },
        {
            "nom": "Café Artisan",
            "theme": "cafe",
            "taille": "petit",
            "zone": "Outremont",
            "adresse": "321 Avenue Laurier O, Montréal, QC H2V 2K3"
        }
    ],
    "analysis_type": "risk_assessment",
    "options": {
        "include_recommendations": True
    }
}

DASHBOARD_FILTERS_EXAMPLE = {
    "zone": "Centre-ville",
    "theme": "restaurant",
    "risk_category": "Medium",
    "date_from": "2025-01-01T00:00:00Z",
    "date_to": "2025-03-31T23:59:59Z",
    "limit": 100,
    "offset": 0
}
