"""
Configuration centrale pour Track C Integration API
Inspiré de l'architecture Track-A-FACE
"""
import os
from pathlib import Path
from typing import List, Dict, Any
from pydantic_settings import BaseSettings


# Chemins du projet
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
LOGS_DIR = PROJECT_ROOT / "logs"
EXPORTS_DIR = PROJECT_ROOT / "exports"
TESTS_DIR = PROJECT_ROOT / "tests"


class Settings(BaseSettings):
    """Configuration de l'application basée sur les variables d'environnement"""
    
    # Configuration de l'application
    app_name: str = "Track C Integration API"
    app_version: str = "1.0.0"
    debug: bool = True
    environment: str = "development"
    
    # Configuration du serveur
    host: str = "0.0.0.0"
    port: int = 8000
    reload: bool = True
    
    # Configuration de la base de données
    database_url: str = f"sqlite:///{DATA_DIR}/track_c.db"
    
    # Configuration des logs
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Configuration CORS
    cors_origins: List[str] = ["*"]
    cors_credentials: bool = True
    
    # Clés secrètes
    secret_key: str = "track-c-secret-key-development"
    jwt_secret: str = "track-c-jwt-secret"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 30
    
    class Config:
        env_file = ".env"


# Configuration base de données (inspiré de Track-A-FACE)
DATABASE_CONFIG = {
    "type": "sqlite",
    "path": DATA_DIR / "track_c_integration.db",
    "backup_path": DATA_DIR / "backups"
}

# Configuration logging (inspiré de Track-A-FACE)
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": LOGS_DIR / "track_c_api.log"
}

# Constantes métier pour SPV et MAPAQ
BUSINESS_CONSTANTS = {
    # SPV Simulation
    "spv_base_monthly_cost": 4000.0,  # CAD$ par mois
    "spv_risk_multipliers": {
        "low": 0.8,
        "medium": 1.0,
        "high": 1.3
    },
    "spv_default_inflation": 0.02,
    "spv_default_contingency": 0.10,
    
    # MAPAQ Risk Prediction
    "mapaq_risk_factors": {
        "inspection_history": 0.4,
        "restaurant_type": 0.25,
        "location": 0.15,
        "years_operation": 0.1,
        "employee_count": 0.1
    },
    "mapaq_risk_thresholds": {
        "low": 0.3,
        "medium": 0.6,
        "high": 1.0
    },
    
    # Général
    "currency": "CAD",
    "default_confidence_margin": 0.1
}

# Types de restaurants (pour MAPAQ)
RESTAURANT_TYPES = [
    "fast_food",
    "restaurant",
    "cafe",
    "bar",
    "catering"
]

# Niveaux de risque
RISK_LEVELS = [
    "low",
    "medium", 
    "high"
]

# Villes à haut risque (pour MAPAQ)
HIGH_RISK_LOCATIONS = [
    "montreal",
    "toronto",
    "vancouver",
    "quebec",
    "ottawa"
]


def setup_directories():
    """Crée les dossiers nécessaires au projet (inspiré de Track-A-FACE)"""
    for directory in [DATA_DIR, LOGS_DIR, EXPORTS_DIR, TESTS_DIR]:
        directory.mkdir(exist_ok=True, parents=True)


def get_settings() -> Settings:
    """Retourne l'instance de configuration"""
    return Settings()


# Configuration des endpoints API
API_CONFIG = {
    "title": "Track C Integration API",
    "description": "API pour la simulation SPV et la prédiction de risque MAPAQ",
    "version": "1.0.0",
    "docs_url": "/docs",
    "redoc_url": "/redoc",
    "openapi_url": "/openapi.json"
}

# Configuration des services externes (pour extension future)
EXTERNAL_SERVICES = {
    "spv_external_api": {
        "enabled": False,
        "url": None,
        "api_key": None
    },
    "mapaq_external_api": {
        "enabled": False,
        "url": None,
        "api_key": None
    }
}


if __name__ == "__main__":
    setup_directories()
    settings = get_settings()
    print(f"Configuration initialisée pour {settings.app_name} v{settings.app_version}")
    print(f"Environnement: {settings.environment}")
    print(f"Base de données: {settings.database_url}")
