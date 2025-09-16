# ===========================================
# File: api/web_server.py
# Purpose: Serveur web intégré API + UI
# ===========================================

import sys
sys.path.append('.')

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
from typing import Dict, Any

# Imports API
from api.simulation_engine import SPVSimulationEngine
from api.prediction_engine import MAPAQPredictionEngine
from api.web_models import WebSimulationRequest, WebPredictionRequest, WebSimulationResult, WebPredictionResult

# Imports interfaces web
from web.spv_interface import SPVInterface
from web.mapaq_interface import MAPAQInterface
from web.dashboard import Dashboard


# Configuration de l'application
app = FastAPI(
    title="Track-C Integration Web Server",
    description="Serveur web intégré pour Track-C avec API et interfaces utilisateur",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Montage des fichiers statiques
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialisation des moteurs
spv_engine = SPVSimulationEngine()
mapaq_engine = MAPAQPredictionEngine()

# Initialisation des interfaces
spv_interface = SPVInterface()
mapaq_interface = MAPAQInterface()
dashboard = Dashboard()


# ===========================================
# ROUTES API
# ===========================================

@app.get("/api/health")
async def health_check():
    """Vérification de l'état du serveur"""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "services": {
            "spv_engine": "operational",
            "mapaq_engine": "operational",
            "web_interfaces": "operational"
        }
    }


@app.post("/api/simulate", response_model=WebSimulationResult)
async def simulate_spv(request: WebSimulationRequest):
    """Endpoint de simulation SPV"""
    try:
        # Convertir la requête web vers le format moteur
        engine_request = {
            "duration": request.duration,
            "budget": request.budget,
            "risk_level": request.risk_level.value,
            "team_size": request.team_size,
            "location": request.location
        }
        
        # Exécuter la simulation
        result = spv_engine.simulate(engine_request)
        
        # Convertir le résultat vers le format web
        web_result = WebSimulationResult(
            simulation_id=result.get("simulation_id", f"sim_{hash(str(engine_request))}"),
            total_cost=result.get("total_cost", 0),
            confidence_score=result.get("confidence_score", 0.8),
            estimated_duration=result.get("estimated_duration", request.duration),
            cost_breakdown=result.get("cost_breakdown", {}),
            risk_assessment=result.get("risk_assessment", {"overall_risk": request.risk_level.value}),
            recommendations=result.get("recommendations", [])
        )
        
        return web_result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur simulation: {str(e)}")


@app.post("/api/predict", response_model=WebPredictionResult)
async def predict_mapaq(request: WebPredictionRequest):
    """Endpoint de prédiction MAPAQ"""
    try:
        # Convertir la requête web vers le format moteur
        engine_request = {
            "historical_incidents": request.historical_incidents,
            "team_experience": request.team_experience,
            "project_complexity": request.project_complexity,
            "budget": request.budget,
            "project_type": request.project_type,
            "geographical_region": request.geographical_region,
            "regulatory_constraints": request.regulatory_constraints
        }
        
        # Exécuter la prédiction
        result = mapaq_engine.predict(engine_request)
        
        # Convertir le résultat vers le format web
        web_result = WebPredictionResult(
            prediction_id=result.get("prediction_id", f"pred_{hash(str(engine_request))}"),
            risk_score=result.get("risk_score", 0.5),
            risk_level=result.get("risk_level", "medium"),
            confidence_interval=result.get("confidence_interval", {"confidence": 0.8, "margin": 0.1}),
            risk_factors=result.get("risk_factors", {}),
            recommendations=result.get("recommendations", [])
        )
        
        return web_result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur prédiction: {str(e)}")


# ===========================================
# ROUTES INTERFACES WEB
# ===========================================

@app.get("/", response_class=HTMLResponse)
async def root():
    """Page d'accueil - redirection vers le tableau de bord"""
    return dashboard.generate_html_page()


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard_page():
    """Page du tableau de bord"""
    return dashboard.generate_html_page()


@app.get("/simulate", response_class=HTMLResponse)
async def simulate_page():
    """Page de simulation SPV"""
    return spv_interface.generate_html_page()


@app.get("/predict", response_class=HTMLResponse)
async def predict_page():
    """Page de prédiction MAPAQ"""
    return mapaq_interface.generate_html_page()


# ===========================================
# ROUTES UTILITAIRES
# ===========================================

@app.get("/api/dashboard/stats")
async def dashboard_stats():
    """Statistiques pour le tableau de bord"""
    return {
        "simulations_count": 24,
        "predictions_count": 18,
        "avg_cost": 67200,
        "avg_risk": "medium",
        "recent_activity": [
            {
                "id": "sim_001",
                "type": "SPV",
                "date": "2024-01-15 14:30",
                "budget": "€45,000",
                "result": "Coût: €52,340",
                "status": "Terminé"
            },
            {
                "id": "pred_001",
                "type": "MAPAQ",
                "date": "2024-01-15 11:20",
                "budget": "€120,000",
                "result": "Risque: Medium (68%)",
                "status": "Terminé"
            }
        ]
    }


@app.get("/api/chart-data/{chart_type}")
async def chart_data(chart_type: str):
    """Données pour les graphiques"""
    if chart_type == "cost-trend":
        return {
            "labels": ["Août", "Sept", "Oct", "Nov", "Déc", "Jan"],
            "datasets": [{
                "label": "Coût Moyen",
                "data": [45000, 52000, 48000, 61000, 58000, 67200],
                "borderColor": "#2563eb",
                "backgroundColor": "rgba(37, 99, 235, 0.1)"
            }]
        }
    elif chart_type == "risk-distribution":
        return {
            "labels": ["Faible", "Moyen", "Élevé"],
            "datasets": [{
                "data": [25, 45, 30],
                "backgroundColor": ["#10b981", "#f59e0b", "#ef4444"]
            }]
        }
    else:
        raise HTTPException(status_code=404, detail="Type de graphique non trouvé")


# ===========================================
# GESTION DES ERREURS
# ===========================================

@app.exception_handler(404)
async def not_found_handler(request: Request, exc: HTTPException):
    """Gestionnaire d'erreur 404"""
    return HTMLResponse(
        content=f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>404 - Page non trouvée</title>
            <link rel="stylesheet" href="/static/styles/main.css">
        </head>
        <body>
            <div class="tc-container tc-text-center" style="margin-top: 100px;">
                <h1>404 - Page non trouvée</h1>
                <p>La page que vous cherchez n'existe pas.</p>
                <a href="/" class="tc-btn tc-btn-primary">Retour à l'accueil</a>
            </div>
        </body>
        </html>
        """,
        status_code=404
    )


@app.exception_handler(500)
async def server_error_handler(request: Request, exc: Exception):
    """Gestionnaire d'erreur 500"""
    return HTMLResponse(
        content=f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>500 - Erreur serveur</title>
            <link rel="stylesheet" href="/static/styles/main.css">
        </head>
        <body>
            <div class="tc-container tc-text-center" style="margin-top: 100px;">
                <h1>500 - Erreur serveur</h1>
                <p>Une erreur interne s'est produite.</p>
                <a href="/" class="tc-btn tc-btn-primary">Retour à l'accueil</a>
            </div>
        </body>
        </html>
        """,
        status_code=500
    )


# ===========================================
# FONCTION DE DÉMARRAGE
# ===========================================

def start_server(host: str = "127.0.0.1", port: int = 8000, reload: bool = True):
    """Démarre le serveur web"""
    print(f"🚀 Démarrage du serveur Track-C sur http://{host}:{port}")
    print(f"📊 Tableau de bord: http://{host}:{port}/dashboard")
    print(f"🧮 Simulation SPV: http://{host}:{port}/simulate")
    print(f"🎯 Prédiction MAPAQ: http://{host}:{port}/predict")
    print(f"📚 Documentation API: http://{host}:{port}/api/docs")
    
    uvicorn.run(
        "api.web_server:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )


if __name__ == "__main__":
    start_server()
