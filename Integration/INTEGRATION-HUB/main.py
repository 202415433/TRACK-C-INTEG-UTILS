"""
INTEGRATION-HUB - Serveur Central Simplifié
Version de démarrage pour test du dashboard MAPAQ
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from datetime import datetime
from pathlib import Path
import logging

# Configuration de base
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Création de l'application FastAPI
app = FastAPI(
    title="INTEGRATION-HUB",
    description="Serveur Central d'Intégration - Track A (FACE), Track B (MAPAQ), Track C (INTEG-UTILS)",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Middleware CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Montage des fichiers statiques
try:
    app.mount("/static", StaticFiles(directory="static"), name="static")
    logger.info("Fichiers statiques montés depuis: static")
except Exception as e:
    logger.warning(f"Impossible de monter les fichiers statiques: {e}")

# ========== ROUTES DE BASE ==========

@app.get("/")
async def serve_index():
    """Page d'accueil"""
    try:
        if Path("static/index.html").exists():
            return FileResponse("static/index.html")
        else:
            return HTMLResponse("""
                <html>
                    <head><title>INTEGRATION-HUB</title></head>
                    <body style="font-family: Arial, sans-serif; text-align: center; padding: 50px;">
                        <h1>🚀 INTEGRATION-HUB</h1>
                        <p>Serveur Central d'Intégration</p>
                        <div style="margin: 20px;">
                            <a href="/mapaq/simple" style="background: #28a745; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; margin: 10px;">
                                ✅ Dashboard MAPAQ Simple
                            </a>
                            <a href="/mapaq" style="background: #3b82f6; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; margin: 10px;">
                                🗺️ Dashboard MAPAQ Complet
                            </a>
                            <a href="/docs" style="background: #10b981; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; margin: 10px;">
                                📖 Documentation API
                            </a>
                        </div>
                    </body>
                </html>
            """)
    except Exception as e:
        logger.error(f"Erreur serving index: {e}")
        return HTMLResponse(f"<h1>Erreur: {e}</h1>", status_code=500)

@app.get("/mapaq/simple")
async def serve_mapaq_simple():
    """Version simple du dashboard MAPAQ (sans CDN externes)"""
    try:
        simple_path = Path("static/mapaq/simple.html")
        if simple_path.exists():
            return FileResponse("static/mapaq/simple.html")
        else:
            return HTMLResponse("<h1>Version simple non trouvée</h1>", status_code=404)
    except Exception as e:
        logger.error(f"Erreur serving simple MAPAQ: {e}")
        return HTMLResponse(f"<h1>Erreur: {e}</h1>", status_code=500)

@app.get("/mapaq/test")
async def serve_mapaq_test():
    """Page de test MAPAQ"""
    try:
        test_path = Path("static/mapaq/test.html")
        if test_path.exists():
            return FileResponse("static/mapaq/test.html")
        else:
            return HTMLResponse("<h1>Page de test non trouvée</h1>", status_code=404)
    except Exception as e:
        logger.error(f"Erreur serving test MAPAQ: {e}")
        return HTMLResponse(f"<h1>Erreur: {e}</h1>", status_code=500)

@app.get("/dashboard/unified")
async def serve_unified_dashboard():
    """Dashboard unifié - Interface principale"""
    try:
        unified_path = Path("static/dashboard/unified.html")
        if unified_path.exists():
            return FileResponse("static/dashboard/unified.html")
        else:
            return HTMLResponse("""
                <html>
                    <head><title>Dashboard Unifié - En construction</title></head>
                    <body style="font-family: Arial, sans-serif; text-align: center; padding: 50px;">
                        <h1>🚧 Dashboard Unifié en construction</h1>
                        <p>Le dashboard principal sera bientôt disponible.</p>
                        <p><strong>Fichier attendu:</strong> static/dashboard/unified.html</p>
                        <div style="margin: 20px;">
                            <a href="/mapaq" style="background: #10b981; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; margin: 10px;">
                                🗺️ Dashboard MAPAQ
                            </a>
                            <a href="/" style="background: #3b82f6; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; margin: 10px;">
                                🏠 Accueil
                            </a>
                        </div>
                    </body>
                </html>
            """, status_code=200)
    except Exception as e:
        logger.error(f"Erreur serving dashboard unifié: {e}")
        return HTMLResponse(f"<h1>Erreur: {e}</h1>", status_code=500)

@app.get("/mapaq")
async def serve_mapaq_dashboard():
    """Dashboard MAPAQ - Interface web intégrée COMPLÈTE"""
    try:
        dashboard_path = Path("static/mapaq/dashboard_fixed.html")
        if dashboard_path.exists():
            return FileResponse("static/mapaq/dashboard_fixed.html")
        else:
            return HTMLResponse("""
                <html>
                    <head><title>MAPAQ Dashboard - En construction</title></head>
                    <body style="font-family: Arial, sans-serif; text-align: center; padding: 50px;">
                        <h1>🚧 Dashboard MAPAQ en construction</h1>
                        <p>Le dashboard Track B - MAPAQ sera bientôt disponible.</p>
                        <p><strong>Fichier attendu:</strong> static/mapaq/index.html</p>
                        <div style="margin: 20px;">
                            <a href="/mapaq/test" style="background: #10b981; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; margin: 10px;">
                                🧪 Page de Test
                            </a>
                            <a href="/" style="background: #3b82f6; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; margin: 10px;">
                                🏠 Accueil
                            </a>
                        </div>
                    </body>
                </html>
            """, status_code=200)
    except Exception as e:
        logger.error(f"Erreur serving dashboard MAPAQ: {e}")
        return HTMLResponse("""
            <html>
                <head><title>Erreur Dashboard MAPAQ</title></head>
                <body style="font-family: Arial, sans-serif; text-align: center; padding: 50px;">
                    <h1>❌ Erreur Dashboard MAPAQ</h1>
                    <p>Impossible de charger le dashboard.</p>
                    <a href="/" style="color: #3b82f6;">← Retour à l'accueil</a>
                </body>
            </html>
        """, status_code=500)

@app.get("/health")
async def health_check():
    """Health check global du système"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0",
        "message": "INTEGRATION-HUB opérationnel"
    }

# ========== ENDPOINTS API MOCK POUR TESTS ==========

@app.post("/auth/test-tokens")
async def create_test_tokens():
    """Créer des tokens de test pour l'authentification"""
    return {
        "user_token": "test-user-token-123",
        "admin_token": "test-admin-token-456",
        "expires_in": 3600
    }

@app.get("/api/v1/mapaq/health")
async def mapaq_health():
    """Health check MAPAQ"""
    return {
        "status": "healthy",
        "service": "MAPAQ",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/v1/mapaq/stats")
async def mapaq_stats():
    """Statistiques MAPAQ pour dashboard"""
    return {
        "total_restaurants": 1247,
        "high_risk": 89,
        "predictions_made": 3456,
        "model_accuracy": 87.3,
        "last_updated": datetime.now().isoformat()
    }

@app.get("/api/v1/mapaq/data")
async def mapaq_data():
    """Données pour dashboard MAPAQ"""
    return {
        "restaurants": [
            {"nom": "Restaurant A", "risque": "LOW", "score": 0.2},
            {"nom": "Restaurant B", "risque": "MEDIUM", "score": 0.6},
            {"nom": "Restaurant C", "risque": "HIGH", "score": 0.8}
        ],
        "zones": ["Montréal", "Québec", "Laval"],
        "themes": ["RESTAURANT", "FAST_FOOD", "CAFE"]
    }

@app.get("/api/v1/mapaq/dashboard")
async def mapaq_dashboard_data():
    """Données complètes pour dashboard MAPAQ"""
    return {
        "overview": {
            "total_restaurants": 1247,
            "high_risk_count": 89,
            "predictions_today": 156,
            "model_accuracy": 87.3
        },
        "risk_distribution": {
            "LOW": 758,
            "MEDIUM": 400,
            "HIGH": 89
        },
        "recent_predictions": [
            {"id": 1, "restaurant": "Café Central", "risk": "LOW", "score": 0.23, "timestamp": "2025-01-01T10:30:00"},
            {"id": 2, "restaurant": "Bistro Nord", "risk": "HIGH", "score": 0.87, "timestamp": "2025-01-01T11:15:00"}
        ],
        "geographic_stats": {
            "montreal": {"total": 650, "high_risk": 45},
            "quebec": {"total": 397, "high_risk": 28},
            "laval": {"total": 200, "high_risk": 16}
        }
    }

@app.get("/api/v1/mapaq/predictions")
async def mapaq_predictions():
    """Liste des prédictions MAPAQ"""
    return {
        "predictions": [
            {
                "id": 1,
                "restaurant_name": "Restaurant Le Gourmet",
                "address": "123 Rue Saint-Denis, Montréal",
                "risk_category": "MEDIUM",
                "risk_score": 0.65,
                "prediction_date": "2025-01-01T09:30:00",
                "factors": ["taille_moyenne", "theme_restaurant", "zone_urbaine"]
            },
            {
                "id": 2,
                "restaurant_name": "Fast Food Express",
                "address": "456 Boulevard René-Lévesque, Québec",
                "risk_category": "HIGH",
                "risk_score": 0.82,
                "prediction_date": "2025-01-01T10:15:00",
                "factors": ["taille_large", "theme_fast_food", "historique_infractions"]
            }
        ],
        "total": 2,
        "page": 1,
        "per_page": 10
    }

@app.get("/api/v1/mapaq/restaurants/nearby")
async def mapaq_nearby_restaurants():
    """Restaurants à proximité"""
    return {
        "restaurants": [
            {
                "id": 1,
                "name": "Café du Coin",
                "latitude": 45.5017,
                "longitude": -73.5673,
                "risk_score": 0.3,
                "risk_category": "LOW",
                "distance_km": 0.5
            },
            {
                "id": 2,
                "name": "Restaurant Central",
                "latitude": 45.5087,
                "longitude": -73.5540,
                "risk_score": 0.7,
                "risk_category": "HIGH",
                "distance_km": 1.2
            }
        ]
    }

@app.post("/api/v1/mapaq/analyze")
async def mapaq_analyze_batch():
    """Analyse en lot pour MAPAQ"""
    return {
        "analysis_id": f"batch_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "status": "completed",
        "results": {
            "total_analyzed": 5,
            "high_risk": 2,
            "medium_risk": 2,
            "low_risk": 1
        },
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/v1/mapaq/predict")
async def mapaq_predict(request: dict):
    """Endpoint pour prédiction MAPAQ avec vrai modèle"""
    try:
        # Import du vrai modèle MAPAQ
        from mapaq_model import MAPAQPredictor
        
        # Initialisation du modèle
        predictor = MAPAQPredictor()
        
        # Paramètres par défaut si non fournis
        nom = request.get("nom", "Restaurant Test")
        theme = request.get("theme", "RESTAURANT")
        taille = request.get("taille", "MEDIUM")
        
        # Prédiction avec le vrai modèle
        prediction = predictor.predict_risk(
            nom=nom,
            theme=theme,
            taille=taille
        )
        
        return {
            "prediction": prediction,
            "model_version": "real_mapaq_model",
            "timestamp": datetime.now().isoformat(),
            "status": "success"
        }
    except Exception as e:
        logger.error(f"Erreur prédiction MAPAQ: {e}")
        # Fallback vers mock si erreur
        return {
            "prediction": {
                "score_risque": 0.75,
                "categorie_risque": "HIGH",
                "facteurs_risque": {
                    "taille": taille if 'taille' in locals() else "MEDIUM",
                    "theme": theme if 'theme' in locals() else "RESTAURANT",
                    "localisation": "URBAIN"
                },
                "recommandations": [
                    "Inspection prioritaire recommandée",
                    "Vérification des procédures d'hygiène"
                ]
            },
            "model_version": "fallback_mock",
            "timestamp": datetime.now().isoformat(),
            "status": "fallback",
            "error": str(e)
        }

# ========== ENDPOINTS POUR DASHBOARD UNIFIÉ ==========

@app.get("/api/v1/face/health")
async def face_health():
    """Health check FACE"""
    return {
        "status": "healthy",
        "service": "FACE",
        "description": "Financial Analysis Calculation Engine",
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/v1/face/simulate")
async def face_simulate(request: dict):
    """Endpoint pour simulation FACE avec vrai moteur"""
    try:
        # Import du vrai moteur FACE
        from face_engine import FinancialCalculationEngine
        
        # Initialisation du moteur
        engine = FinancialCalculationEngine()
        
        # Paramètres par défaut si non fournis
        session_name = request.get("session_name", "Simulation API")
        restaurant_theme = request.get("restaurant_theme", "casual_dining")
        
        # Simulation avec le vrai moteur
        results = engine.calculate_costs(
            theme=restaurant_theme,
            session_name=session_name
        )
        
        return {
            "simulation_id": f"sim_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "results": results,
            "analysis_type": "real_engine",
            "timestamp": datetime.now().isoformat(),
            "status": "success"
        }
    except Exception as e:
        logger.error(f"Erreur simulation FACE: {e}")
        # Fallback vers mock si erreur
        return {
            "simulation_id": f"sim_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "results": {
                "cout_total": 650000,
                "personnel": 260000,
                "equipement": 195000,
                "immobilier": 130000,
                "operationnel": 65000
            },
            "analysis_type": "fallback_mock",
            "timestamp": datetime.now().isoformat(),
            "status": "fallback",
            "error": str(e)
        }

@app.get("/api/v1/orchestrator/status")
async def orchestrator_status():
    """Statut orchestrateur (mock)"""
    return {
        "status": "running",
        "services": {
            "face": {"status": "online", "last_check": datetime.now().isoformat()},
            "mapaq": {"status": "online", "last_check": datetime.now().isoformat()}
        },
        "metrics": {
            "total_requests": 156,
            "active_sessions": 3,
            "uptime_seconds": 3600
        },
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/v1/system/metrics")
async def system_metrics():
    """Métriques système (mock)"""
    return {
        "system_health": 95.0,
        "services": {
            "total": 2,
            "online": 2,
            "offline": 0
        },
        "orchestrator": {
            "total_requests": 156,
            "active_sessions": 3,
            "uptime_seconds": 3600
        },
        "queue": {
            "queued_jobs": 2,
            "processing_jobs": 1,
            "completed_jobs": 45,
            "failed_jobs": 0
        },
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/v1/workflow/combined-analysis")
async def combined_analysis():
    """Workflow d'analyse combinée (mock)"""
    workflow_id = f"combined_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    return {
        "workflow_id": workflow_id,
        "status": "started",
        "estimated_duration": "3-5 minutes",
        "face_data": {
            "session_name": "Analyse Combinée",
            "base_cost": 650000
        },
        "mapaq_data": {
            "nom": "Restaurant Test",
            "theme": "RESTAURANT"
        },
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
