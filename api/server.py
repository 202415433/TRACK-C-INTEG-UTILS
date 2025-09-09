# ===========================================
# File: api/server.py
# Purpose: REST API endpoints for simulation + prediction
# ===========================================
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
from datetime import datetime
from typing import Dict, Any

from .models import (
    SimulationRequest, SimulationResult, PredictionRequest, PredictionResult,
    APIResponse, HealthCheck
)
from .services import SPVSimulatorService, MAPAQRiskService, HealthService

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialisation de l'application FastAPI
app = FastAPI(
    title="Track C Integration API",
    description="API pour la simulation SPV et la prédiction de risque MAPAQ",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # À restreindre en production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialisation des services
spv_service = SPVSimulatorService()
mapaq_service = MAPAQRiskService()
health_service = HealthService()


@app.get("/", response_model=APIResponse)
async def root():
    """Endpoint racine de l'API"""
    return APIResponse(
        success=True,
        message="Bienvenue dans l'API Track C Integration",
        data={
            "version": "1.0.0",
            "endpoints": ["/simulate", "/predict", "/health"],
            "documentation": "/docs"
        }
    )


@app.get("/health", response_model=HealthCheck)
async def health_check():
    """Vérification de l'état de santé de l'API"""
    try:
        health_data = health_service.get_health_status()
        return HealthCheck(**health_data)
    except Exception as e:
        logger.error(f"Erreur lors du health check: {e}")
        raise HTTPException(status_code=500, detail="Erreur interne du serveur")


@app.post("/simulate", response_model=SimulationResult)
async def run_simulation(request: SimulationRequest):
    """
    Exécute une simulation des coûts SPV
    
    - **duration**: Durée en mois (1-60)
    - **budget**: Budget total en CAD (minimum 1000)
    - **risk_level**: Niveau de risque (low, medium, high)
    - **parameters**: Paramètres additionnels optionnels
    """
    try:
        logger.info(f"Démarrage simulation SPV - Durée: {request.duration} mois, Budget: {request.budget}")
        
        # Validation métier
        if request.budget < 1000:
            raise HTTPException(
                status_code=400, 
                detail="Le budget minimum est de 1000 CAD"
            )
        
        # Exécution de la simulation
        result = spv_service.run_simulation(request)
        
        logger.info(f"Simulation terminée - ID: {result.simulation_id}")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur lors de la simulation: {e}")
        raise HTTPException(
            status_code=500, 
            detail="Erreur lors de l'exécution de la simulation"
        )


@app.post("/predict", response_model=PredictionResult)
async def run_prediction(request: PredictionRequest):
    """
    Exécute une prédiction de risque MAPAQ pour un restaurant
    
    - **restaurant_data**: Données complètes du restaurant
    - **prediction_horizon**: Horizon de prédiction en mois (1-24)
    """
    try:
        restaurant_name = request.restaurant_data.name
        logger.info(f"Démarrage prédiction MAPAQ - Restaurant: {restaurant_name}")
        
        # Validation métier
        if request.prediction_horizon < 1 or request.prediction_horizon > 24:
            raise HTTPException(
                status_code=400,
                detail="L'horizon de prédiction doit être entre 1 et 24 mois"
            )
        
        # Exécution de la prédiction
        result = mapaq_service.predict_risk(request)
        
        logger.info(f"Prédiction terminée - ID: {result.prediction_id}")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur lors de la prédiction: {e}")
        raise HTTPException(
            status_code=500,
            detail="Erreur lors de l'exécution de la prédiction"
        )


@app.get("/simulate/{simulation_id}")
async def get_simulation_result(simulation_id: str):
    """Récupère le résultat d'une simulation par ID (à implémenter avec base de données)"""
    # TODO: Implémenter avec base de données
    raise HTTPException(status_code=501, detail="Fonctionnalité à implémenter")


@app.get("/predict/{prediction_id}")
async def get_prediction_result(prediction_id: str):
    """Récupère le résultat d'une prédiction par ID (à implémenter avec base de données)"""
    # TODO: Implémenter avec base de données
    raise HTTPException(status_code=501, detail="Fonctionnalité à implémenter")


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Gestionnaire global d'exceptions"""
    logger.error(f"Erreur non gérée: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Erreur interne du serveur",
            "error_code": "INTERNAL_ERROR"
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
