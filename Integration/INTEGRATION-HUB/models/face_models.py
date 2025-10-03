"""
Modèles Pydantic pour Track A - FACE
Validation des données d'entrée et de sortie
"""

from pydantic import BaseModel, Field, validator
from typing import Dict, Any, List, Optional
from datetime import datetime
from enum import Enum

class RestaurantTheme(str, Enum):
    """Thèmes de restaurant supportés"""
    FAST_FOOD = "fast_food"
    CASUAL_DINING = "casual_dining"
    FINE_DINING = "fine_dining"
    CLOUD_KITCHEN = "cloud_kitchen"
    FOOD_TRUCK = "food_truck"

class RevenueSize(str, Enum):
    """Tailles de revenus"""
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"
    ENTERPRISE = "enterprise"

class EquipmentCondition(str, Enum):
    """États d'équipement"""
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"

class StaffExperienceLevel(str, Enum):
    """Niveaux d'expérience du personnel"""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    EXPERIENCED = "experienced"
    EXPERT = "expert"

class ExportFormat(str, Enum):
    """Formats d'export supportés"""
    PDF = "pdf"
    CSV = "csv"

class SimulationRequest(BaseModel):
    """Requête de simulation financière"""
    
    session_name: Optional[str] = Field(
        None,
        description="Nom de la session de simulation",
        max_length=100
    )
    
    restaurant_theme: RestaurantTheme = Field(
        ...,
        description="Thème du restaurant"
    )
    
    revenue_size: RevenueSize = Field(
        ...,
        description="Taille de revenus de l'entreprise"
    )
    
    kitchen_size_sqm: float = Field(
        ...,
        description="Taille de la cuisine en m²",
        gt=0,
        le=1000
    )
    
    kitchen_workstations: Optional[int] = Field(
        4,
        description="Nombre de postes de travail en cuisine",
        ge=1,
        le=20
    )
    
    daily_capacity: int = Field(
        ...,
        description="Capacité quotidienne (nombre de couverts)",
        gt=0,
        le=2000
    )
    
    staff_count: int = Field(
        ...,
        description="Nombre d'employés",
        gt=0,
        le=100
    )
    
    staff_experience_level: StaffExperienceLevel = Field(
        StaffExperienceLevel.INTERMEDIATE,
        description="Niveau d'expérience moyen du personnel"
    )
    
    training_hours_needed: Optional[int] = Field(
        40,
        description="Heures de formation nécessaires",
        ge=0,
        le=200
    )
    
    equipment_age_years: Optional[int] = Field(
        3,
        description="Âge de l'équipement en années",
        ge=0,
        le=20
    )
    
    equipment_condition: EquipmentCondition = Field(
        EquipmentCondition.GOOD,
        description="État de l'équipement"
    )
    
    equipment_value: float = Field(
        ...,
        description="Valeur de l'équipement en CAD$",
        ge=0,
        le=1000000
    )
    
    location_rent_sqm: float = Field(
        ...,
        description="Loyer par m² par mois en CAD$",
        ge=0,
        le=200
    )
    
    @validator('session_name', pre=True, always=True)
    def generate_session_name(cls, v, values):
        """Génère un nom de session si non fourni"""
        if not v:
            theme = values.get('restaurant_theme', 'restaurant')
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            return f"Simulation_{theme}_{timestamp}"
        return v
    
    @validator('daily_capacity')
    def validate_capacity_vs_staff(cls, v, values):
        """Valide la cohérence capacité/personnel"""
        staff_count = values.get('staff_count')
        if staff_count and v / staff_count > 100:
            raise ValueError("Capacité trop élevée par rapport au personnel (max 100 couverts/employé)")
        return v
    
    @validator('kitchen_size_sqm')
    def validate_kitchen_size_vs_capacity(cls, v, values):
        """Valide la cohérence taille cuisine/capacité"""
        daily_capacity = values.get('daily_capacity')
        if daily_capacity and daily_capacity / v > 10:
            raise ValueError("Capacité trop élevée pour la taille de cuisine (max 10 couverts/m²)")
        return v

class CostBreakdownResponse(BaseModel):
    """Détail d'un calcul de coût"""
    
    category: str = Field(..., description="Catégorie de coût")
    subcategory: str = Field(..., description="Sous-catégorie")
    amount: float = Field(..., description="Montant calculé")
    formula: str = Field(..., description="Formule utilisée")
    details: Dict[str, Any] = Field(default_factory=dict, description="Détails du calcul")

class SimulationResults(BaseModel):
    """Résultats financiers de la simulation"""
    
    total_cost: float = Field(..., description="Coût total annuel")
    staff_costs: float = Field(..., description="Coûts de personnel")
    equipment_costs: float = Field(..., description="Coûts d'équipement")
    location_costs: float = Field(..., description="Coûts immobiliers")
    operational_costs: float = Field(..., description="Coûts opérationnels")

class SimulationResponse(BaseModel):
    """Réponse complète de simulation"""
    
    simulation_id: str = Field(..., description="ID unique de la simulation")
    user_id: str = Field(..., description="ID de l'utilisateur")
    parameters: SimulationRequest = Field(..., description="Paramètres utilisés")
    results: SimulationResults = Field(..., description="Résultats financiers")
    cost_breakdowns: List[CostBreakdownResponse] = Field(..., description="Détails des calculs")
    status: str = Field(..., description="Statut de la simulation")
    created_at: str = Field(..., description="Date de création")
    calculation_engine: str = Field(..., description="Moteur de calcul utilisé")
    version: str = Field(..., description="Version du moteur")
    warning: Optional[str] = Field(None, description="Avertissement éventuel")

class ScenarioResponse(BaseModel):
    """Réponse pour un scénario de comparaison"""
    
    scenario_id: str = Field(..., description="ID du scénario")
    comparison_name: str = Field(..., description="Nom de la comparaison")
    scenario_name: str = Field(..., description="Nom du scénario")
    session_name: str = Field(..., description="Nom de la session")
    restaurant_theme: str = Field(..., description="Thème du restaurant")
    total_cost: float = Field(..., description="Coût total")
    created_at: str = Field(..., description="Date de création")

class ScenariosListResponse(BaseModel):
    """Liste de scénarios"""
    
    scenarios: List[ScenarioResponse] = Field(..., description="Liste des scénarios")
    total_count: int = Field(..., description="Nombre total de scénarios")
    comparison_name: Optional[str] = Field(None, description="Nom de comparaison filtré")

class ExportRequest(BaseModel):
    """Requête d'export"""
    
    simulation_id: str = Field(..., description="ID de la simulation à exporter")
    format: ExportFormat = Field(..., description="Format d'export")
    include_details: bool = Field(True, description="Inclure les détails des calculs")
    
class ExportResponse(BaseModel):
    """Réponse d'export"""
    
    export_id: str = Field(..., description="ID unique de l'export")
    simulation_id: str = Field(..., description="ID de la simulation")
    format: str = Field(..., description="Format de l'export")
    filename: str = Field(..., description="Nom du fichier généré")
    filepath: str = Field(..., description="Chemin du fichier")
    size_bytes: int = Field(..., description="Taille du fichier en octets")
    created_at: str = Field(..., description="Date de création")
    download_url: str = Field(..., description="URL de téléchargement")
    status: str = Field(..., description="Statut de l'export")

class ErrorResponse(BaseModel):
    """Réponse d'erreur standardisée"""
    
    error: bool = Field(True, description="Indicateur d'erreur")
    message: str = Field(..., description="Message d'erreur")
    details: Optional[Dict[str, Any]] = Field(None, description="Détails de l'erreur")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    
class HealthCheckResponse(BaseModel):
    """Réponse de health check Track A"""
    
    track: str = Field("A - FACE", description="Nom du track")
    status: str = Field(..., description="Statut du service")
    engine_available: bool = Field(..., description="Moteur de calcul disponible")
    database_status: str = Field(..., description="Statut de la base de données")
    last_calculation: Optional[str] = Field(None, description="Dernière simulation")
    version: str = Field("1.0.0", description="Version du service")
    uptime_seconds: Optional[float] = Field(None, description="Temps de fonctionnement")
    
# Modèles pour la validation des paramètres de requête
class ScenariosQueryParams(BaseModel):
    """Paramètres de requête pour les scénarios"""
    
    comparison_name: Optional[str] = Field(
        None,
        description="Nom de la comparaison à filtrer",
        max_length=100
    )
    
    limit: Optional[int] = Field(
        50,
        description="Nombre maximum de scénarios à retourner",
        ge=1,
        le=200
    )
    
    offset: Optional[int] = Field(
        0,
        description="Décalage pour la pagination",
        ge=0
    )

# Exemples pour la documentation
SIMULATION_REQUEST_EXAMPLE = {
    "session_name": "Restaurant Demo 2025",
    "restaurant_theme": "casual_dining",
    "revenue_size": "medium",
    "kitchen_size_sqm": 85.0,
    "kitchen_workstations": 5,
    "daily_capacity": 120,
    "staff_count": 10,
    "staff_experience_level": "intermediate",
    "training_hours_needed": 40,
    "equipment_age_years": 3,
    "equipment_condition": "good",
    "equipment_value": 150000.0,
    "location_rent_sqm": 45.0
}

SIMULATION_RESPONSE_EXAMPLE = {
    "simulation_id": "550e8400-e29b-41d4-a716-446655440000",
    "user_id": "user-123",
    "parameters": SIMULATION_REQUEST_EXAMPLE,
    "results": {
        "total_cost": 287500.50,
        "staff_costs": 125000.00,
        "equipment_costs": 32500.00,
        "location_costs": 48000.00,
        "operational_costs": 82000.50
    },
    "cost_breakdowns": [
        {
            "category": "staff",
            "subcategory": "salaires_annuels",
            "amount": 125000.00,
            "formula": "10 × 45000 × 1.0 × 1.0 × 1.05 × 1.15",
            "details": {
                "staff_count": 10,
                "base_salary": 45000,
                "theme_multiplier": 1.0,
                "revenue_multiplier": 1.0
            }
        }
    ],
    "status": "completed",
    "created_at": "2025-09-29T11:55:32-04:00",
    "calculation_engine": "Track-A-FACE",
    "version": "1.0.0"
}
