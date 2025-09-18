"""
Serveur simplifié pour Track-C Integration
Version minimale sans dépendances problématiques
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from datetime import datetime
from typing import Dict, Any
import json
import random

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

# ===========================================
# ROUTES API
# ===========================================

@app.get("/api/health")
async def health_check():
    """Vérification de l'état du serveur"""
    return {
        "status": "healthy", 
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

@app.get("/api/dashboard/stats")
async def get_dashboard_stats():
    """Récupère les statistiques du tableau de bord"""
    return {
        "total_projects": 156,
        "active_simulations": 23,
        "completed_predictions": 89,
        "success_rate": 94.2,
        "avg_cost": 87500,
        "recent_activity": [
            {"type": "simulation", "project": "E-commerce Platform", "status": "completed", "time": "2h ago"},
            {"type": "prediction", "project": "Restaurant Chain Analysis", "status": "in_progress", "time": "4h ago"},
            {"type": "report", "project": "Monthly Analytics", "status": "generated", "time": "6h ago"}
        ]
    }

@app.post("/api/simulate")
async def simulate_project(request: Dict[str, Any]):
    """Simulation de projet SPV"""
    # Simulation basique
    base_cost = request.get("budget", 50000)
    duration = request.get("duration", 6)
    risk_multiplier = {"low": 1.1, "medium": 1.3, "high": 1.6}.get(request.get("risk_level", "medium"), 1.3)
    
    estimated_cost = base_cost * risk_multiplier
    estimated_duration = duration * random.uniform(1.1, 1.4)
    
    return {
        "project_id": f"SPV-{random.randint(1000, 9999)}",
        "estimated_cost": round(estimated_cost, 2),
        "estimated_duration": round(estimated_duration, 1),
        "risk_assessment": request.get("risk_level", "medium"),
        "success_probability": round(random.uniform(0.75, 0.95), 2),
        "recommendations": [
            "Prévoir une marge de sécurité de 15% sur le budget",
            "Planifier des points de contrôle hebdomadaires",
            "Considérer l'externalisation pour les tâches spécialisées"
        ]
    }

@app.post("/api/predict")
async def predict_incidents(request: Dict[str, Any]):
    """Prédiction d'incidents MAPAQ"""
    incidents = request.get("incidents_count", 0)
    experience = request.get("team_experience", 5)
    complexity = request.get("complexity", 5)
    
    # Calcul de probabilité basique
    risk_score = (incidents * 0.3 + (10 - experience) * 0.2 + complexity * 0.1) / 10
    incident_probability = min(max(risk_score, 0.05), 0.95)
    
    return {
        "prediction_id": f"MAPAQ-{random.randint(1000, 9999)}",
        "incident_probability": round(incident_probability, 2),
        "risk_level": "high" if incident_probability > 0.7 else "medium" if incident_probability > 0.4 else "low",
        "estimated_incidents": round(incidents + incident_probability * 3),
        "compliance_score": round(random.uniform(0.8, 0.98), 2),
        "recommendations": [
            "Renforcer la formation sur les réglementations MAPAQ",
            "Implémenter un système de surveillance continue",
            "Prévoir des audits trimestriels"
        ]
    }

@app.get("/api/performance/report")
async def get_performance_report():
    """Rapport de performance simulé"""
    return {
        "system_performance": {
            "avg_response_time": random.uniform(0.1, 0.5),
            "requests_per_minute": random.randint(50, 200),
            "error_rate": random.uniform(0.01, 0.05),
            "cache_hit_rate": random.uniform(0.7, 0.95),
            "recent_slow_requests": []
        },
        "query_performance": {
            "total_queries": random.randint(1000, 5000),
            "avg_response_time": random.uniform(0.2, 0.8),
            "slowest_queries": []
        },
        "recommendations": [
            "Performances optimales. Continuer le monitoring."
        ]
    }

# ===========================================
# ROUTES WEB
# ===========================================

@app.get("/", response_class=HTMLResponse)
async def root():
    """Page d'accueil"""
    return HTMLResponse(content="""
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Track-C Integration</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; }
        .container { max-width: 1200px; margin: 0 auto; }
        .header { text-align: center; margin-bottom: 40px; }
        .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }
        .card { background: rgba(255,255,255,0.1); padding: 30px; border-radius: 15px; backdrop-filter: blur(10px); }
        .card h3 { margin-top: 0; }
        .btn { display: inline-block; padding: 12px 24px; background: #3498db; color: white; text-decoration: none; border-radius: 8px; margin: 10px 5px; }
        .btn:hover { background: #2980b9; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 Track-C Integration Platform</h1>
            <p>Plateforme d'analyse et de simulation pour projets technologiques</p>
        </div>
        
        <div class="cards">
            <div class="card">
                <h3>📊 Tableaux de Bord</h3>
                <p>Visualisez vos données et métriques en temps réel</p>
                <a href="/dashboard" class="btn">Dashboard Principal</a>
                <a href="/advanced-dashboard" class="btn">Analytics Avancés</a>
                <a href="/performance-dashboard" class="btn">Performance</a>
            </div>
            
            <div class="card">
                <h3>🎯 Simulation SPV</h3>
                <p>Simulez et analysez vos projets de développement</p>
                <a href="/simulate" class="btn">Lancer Simulation</a>
            </div>
            
            <div class="card">
                <h3>🔍 Prédiction MAPAQ</h3>
                <p>Prédisez les risques et incidents potentiels</p>
                <a href="/predict" class="btn">Analyser Risques</a>
            </div>
            
            <div class="card">
                <h3>📋 Documentation API</h3>
                <p>Explorez les endpoints et fonctionnalités</p>
                <a href="/api/docs" class="btn">API Docs</a>
                <a href="/api/health" class="btn">Health Check</a>
            </div>
        </div>
    </div>
</body>
</html>
    """)

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard():
    """Dashboard principal simplifié"""
    return HTMLResponse(content="""
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dashboard - Track-C</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 20px; background: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; }
        .metrics { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-bottom: 30px; }
        .metric { background: white; padding: 20px; border-radius: 10px; text-align: center; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .metric-value { font-size: 2em; font-weight: bold; color: #3498db; }
        .chart-container { background: white; padding: 20px; border-radius: 10px; margin-bottom: 20px; }
        .btn { padding: 10px 20px; background: #3498db; color: white; border: none; border-radius: 5px; cursor: pointer; margin: 5px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 Dashboard Track-C</h1>
        
        <div class="metrics">
            <div class="metric">
                <div class="metric-value" id="totalProjects">156</div>
                <div>Projets Totaux</div>
            </div>
            <div class="metric">
                <div class="metric-value" id="activeSimulations">23</div>
                <div>Simulations Actives</div>
            </div>
            <div class="metric">
                <div class="metric-value" id="successRate">94.2%</div>
                <div>Taux de Succès</div>
            </div>
            <div class="metric">
                <div class="metric-value" id="avgCost">87 500 CAD</div>
                <div>Coût Moyen</div>
            </div>
        </div>
        
        <div class="chart-container">
            <h3>Évolution des Projets</h3>
            <canvas id="projectChart" width="400" height="200"></canvas>
        </div>
        
        <button onclick="refreshData()" class="btn">🔄 Actualiser</button>
        <a href="/" class="btn">🏠 Accueil</a>
    </div>
    
    <script>
        const ctx = document.getElementById('projectChart').getContext('2d');
        new Chart(ctx, {
            type: 'line',
            data: {
                labels: ['Jan', 'Fév', 'Mar', 'Avr', 'Mai', 'Jun'],
                datasets: [{
                    label: 'Projets Complétés',
                    data: [12, 19, 15, 25, 22, 30],
                    borderColor: '#3498db',
                    tension: 0.4
                }]
            },
            options: { responsive: true }
        });
        
        async function refreshData() {
            try {
                const response = await fetch('/api/dashboard/stats');
                const data = await response.json();
                document.getElementById('totalProjects').textContent = data.total_projects;
                document.getElementById('activeSimulations').textContent = data.active_simulations;
                document.getElementById('successRate').textContent = data.success_rate + '%';
                document.getElementById('avgCost').textContent = data.avg_cost.toLocaleString() + ' CAD';
            } catch (error) {
                console.error('Erreur:', error);
            }
        }
    </script>
</body>
</html>
    """)

@app.get("/simulate", response_class=HTMLResponse)
async def simulate_page():
    """Page de simulation SPV"""
    return HTMLResponse(content="""
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Simulation SPV - Track-C</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
        .container { max-width: 800px; margin: 0 auto; background: rgba(255,255,255,0.95); padding: 30px; border-radius: 15px; }
        .form-group { margin-bottom: 20px; }
        label { display: block; margin-bottom: 5px; font-weight: bold; }
        input, select { width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 5px; }
        .btn { padding: 12px 24px; background: #3498db; color: white; border: none; border-radius: 5px; cursor: pointer; margin: 10px 5px; }
        .btn:hover { background: #2980b9; }
        .result { margin-top: 20px; padding: 20px; background: #f8f9fa; border-radius: 5px; display: none; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎯 Simulation de Projet SPV</h1>
        <form id="simulationForm">
            <div class="form-group">
                <label>Type de Projet:</label>
                <select name="project_type" required>
                    <option value="web_development">Développement Web</option>
                    <option value="mobile_app">Application Mobile</option>
                    <option value="desktop_app">Application Desktop</option>
                    <option value="data_analysis">Analyse de Données</option>
                </select>
            </div>
            <div class="form-group">
                <label>Durée (mois):</label>
                <input type="number" name="duration" min="1" max="36" value="6" required>
            </div>
            <div class="form-group">
                <label>Budget (CAD):</label>
                <input type="number" name="budget" min="10000" max="1000000" value="50000" required>
            </div>
            <div class="form-group">
                <label>Niveau de Risque:</label>
                <select name="risk_level" required>
                    <option value="low">Faible</option>
                    <option value="medium">Moyen</option>
                    <option value="high">Élevé</option>
                </select>
            </div>
            <div class="form-group">
                <label>Taille d'Équipe:</label>
                <input type="number" name="team_size" min="1" max="20" value="5" required>
            </div>
            <button type="submit" class="btn">🚀 Lancer Simulation</button>
            <a href="/" class="btn" style="background: #95a5a6; text-decoration: none;">🏠 Accueil</a>
        </form>
        <div id="result" class="result"></div>
    </div>
    
    <script>
        document.getElementById('simulationForm').addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const formData = new FormData(e.target);
            const data = {
                project_type: formData.get('project_type'),
                duration: parseInt(formData.get('duration')),
                budget: parseInt(formData.get('budget')),
                risk_level: formData.get('risk_level'),
                team_size: parseInt(formData.get('team_size'))
            };
            
            try {
                const response = await fetch('/api/simulate', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(data)
                });
                
                const result = await response.json();
                
                document.getElementById('result').innerHTML = `
                    <h3>📊 Résultats de Simulation</h3>
                    <p><strong>ID Projet:</strong> ${result.project_id}</p>
                    <p><strong>Coût Estimé:</strong> ${result.estimated_cost.toLocaleString()} CAD</p>
                    <p><strong>Durée Estimée:</strong> ${result.estimated_duration} mois</p>
                    <p><strong>Probabilité de Succès:</strong> ${(result.success_probability * 100).toFixed(1)}%</p>
                    <p><strong>Évaluation Risque:</strong> ${result.risk_assessment}</p>
                    <h4>📋 Recommandations:</h4>
                    <ul>${result.recommendations.map(r => '<li>' + r + '</li>').join('')}</ul>
                `;
                document.getElementById('result').style.display = 'block';
                
            } catch (error) {
                document.getElementById('result').innerHTML = '<p style="color: red;">Erreur: ' + error.message + '</p>';
                document.getElementById('result').style.display = 'block';
            }
        });
    </script>
</body>
</html>
    """)

@app.get("/predict", response_class=HTMLResponse)
async def predict_page():
    """Page de prédiction MAPAQ"""
    return HTMLResponse(content="""
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Prédiction MAPAQ - Track-C</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
        .container { max-width: 800px; margin: 0 auto; background: rgba(255,255,255,0.95); padding: 30px; border-radius: 15px; }
        .form-group { margin-bottom: 20px; }
        label { display: block; margin-bottom: 5px; font-weight: bold; }
        input, select { width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 5px; }
        .btn { padding: 12px 24px; background: #e74c3c; color: white; border: none; border-radius: 5px; cursor: pointer; margin: 10px 5px; }
        .btn:hover { background: #c0392b; }
        .result { margin-top: 20px; padding: 20px; background: #f8f9fa; border-radius: 5px; display: none; }
        .risk-high { color: #e74c3c; font-weight: bold; }
        .risk-medium { color: #f39c12; font-weight: bold; }
        .risk-low { color: #27ae60; font-weight: bold; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔍 Prédiction de Risques MAPAQ</h1>
        <form id="predictionForm">
            <div class="form-group">
                <label>Nombre d'Incidents Passés:</label>
                <input type="number" name="incidents_count" min="0" max="50" value="2" required>
            </div>
            <div class="form-group">
                <label>Expérience Équipe (années):</label>
                <input type="number" name="team_experience" min="1" max="20" value="5" required>
            </div>
            <div class="form-group">
                <label>Type de Projet:</label>
                <select name="project_type" required>
                    <option value="web_development">Développement Web</option>
                    <option value="mobile_app">Application Mobile</option>
                    <option value="data_analysis">Analyse de Données</option>
                    <option value="restaurant">Restaurant/Alimentation</option>
                </select>
            </div>
            <div class="form-group">
                <label>Complexité (1-10):</label>
                <input type="number" name="complexity" min="1" max="10" value="5" required>
            </div>
            <div class="form-group">
                <label>Budget (CAD):</label>
                <input type="number" name="budget" min="10000" max="1000000" value="75000" required>
            </div>
            <div class="form-group">
                <label>Région:</label>
                <select name="region" required>
                    <option value="north_america">Amérique du Nord</option>
                    <option value="quebec">Québec</option>
                    <option value="ontario">Ontario</option>
                </select>
            </div>
            <button type="submit" class="btn">🔍 Analyser Risques</button>
            <a href="/" class="btn" style="background: #95a5a6; text-decoration: none;">🏠 Accueil</a>
        </form>
        <div id="result" class="result"></div>
    </div>
    
    <script>
        document.getElementById('predictionForm').addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const formData = new FormData(e.target);
            const data = {
                incidents_count: parseInt(formData.get('incidents_count')),
                team_experience: parseInt(formData.get('team_experience')),
                project_type: formData.get('project_type'),
                complexity: parseInt(formData.get('complexity')),
                budget: parseInt(formData.get('budget')),
                region: formData.get('region'),
                regulatory_constraints: "PIPEDA, Loi 25"
            };
            
            try {
                const response = await fetch('/api/predict', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(data)
                });
                
                const result = await response.json();
                
                const riskClass = result.risk_level === 'high' ? 'risk-high' : 
                                result.risk_level === 'medium' ? 'risk-medium' : 'risk-low';
                
                document.getElementById('result').innerHTML = `
                    <h3>📊 Résultats de Prédiction MAPAQ</h3>
                    <p><strong>ID Prédiction:</strong> ${result.prediction_id}</p>
                    <p><strong>Probabilité d'Incident:</strong> ${(result.incident_probability * 100).toFixed(1)}%</p>
                    <p><strong>Niveau de Risque:</strong> <span class="${riskClass}">${result.risk_level.toUpperCase()}</span></p>
                    <p><strong>Incidents Estimés:</strong> ${result.estimated_incidents}</p>
                    <p><strong>Score de Conformité:</strong> ${(result.compliance_score * 100).toFixed(1)}%</p>
                    <h4>📋 Recommandations:</h4>
                    <ul>${result.recommendations.map(r => '<li>' + r + '</li>').join('')}</ul>
                `;
                document.getElementById('result').style.display = 'block';
                
            } catch (error) {
                document.getElementById('result').innerHTML = '<p style="color: red;">Erreur: ' + error.message + '</p>';
                document.getElementById('result').style.display = 'block';
            }
        });
    </script>
</body>
</html>
    """)

@app.get("/advanced-dashboard", response_class=HTMLResponse)
async def advanced_dashboard():
    """Dashboard analytics avancé simplifié"""
    return HTMLResponse(content="""
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Analytics Avancés - Track-C</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
        .container { max-width: 1200px; margin: 0 auto; }
        .header { background: rgba(255,255,255,0.95); padding: 20px; border-radius: 15px; margin-bottom: 20px; text-align: center; }
        .charts { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 20px; }
        .chart-card { background: rgba(255,255,255,0.95); padding: 20px; border-radius: 15px; }
        .kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-bottom: 30px; }
        .kpi { background: rgba(255,255,255,0.95); padding: 20px; border-radius: 10px; text-align: center; }
        .kpi-value { font-size: 2em; font-weight: bold; color: #3498db; }
        .btn { padding: 10px 20px; background: #3498db; color: white; border: none; border-radius: 5px; margin: 5px; text-decoration: none; display: inline-block; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📈 Analytics Avancés Track-C</h1>
            <a href="/" class="btn">🏠 Accueil</a>
            <button onclick="refreshData()" class="btn">🔄 Actualiser</button>
        </div>
        
        <div class="kpis">
            <div class="kpi">
                <div class="kpi-value">156</div>
                <div>Projets Totaux</div>
            </div>
            <div class="kpi">
                <div class="kpi-value">94.2%</div>
                <div>Taux de Succès</div>
            </div>
            <div class="kpi">
                <div class="kpi-value">87.5k CAD</div>
                <div>Coût Moyen</div>
            </div>
            <div class="kpi">
                <div class="kpi-value">23</div>
                <div>Projets Actifs</div>
            </div>
        </div>
        
        <div class="charts">
            <div class="chart-card">
                <h3>Tendance des Projets</h3>
                <canvas id="trendChart"></canvas>
            </div>
            <div class="chart-card">
                <h3>Répartition par Type</h3>
                <canvas id="typeChart"></canvas>
            </div>
        </div>
    </div>
    
    <script>
        // Graphique de tendance
        const trendCtx = document.getElementById('trendChart').getContext('2d');
        new Chart(trendCtx, {
            type: 'line',
            data: {
                labels: ['Jan', 'Fév', 'Mar', 'Avr', 'Mai', 'Jun'],
                datasets: [{
                    label: 'Projets Complétés',
                    data: [12, 19, 15, 25, 22, 30],
                    borderColor: '#3498db',
                    tension: 0.4
                }]
            },
            options: { responsive: true }
        });
        
        // Graphique de répartition
        const typeCtx = document.getElementById('typeChart').getContext('2d');
        new Chart(typeCtx, {
            type: 'doughnut',
            data: {
                labels: ['Web', 'Mobile', 'Desktop', 'Data'],
                datasets: [{
                    data: [45, 25, 20, 10],
                    backgroundColor: ['#3498db', '#e74c3c', '#f39c12', '#2ecc71']
                }]
            },
            options: { responsive: true }
        });
        
        function refreshData() {
            location.reload();
        }
    </script>
</body>
</html>
    """)

@app.get("/performance-dashboard", response_class=HTMLResponse)
async def performance_dashboard():
    """Dashboard de performance simplifié"""
    return HTMLResponse(content="""
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Performance - Track-C</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
        .container { max-width: 1200px; margin: 0 auto; }
        .header { background: rgba(255,255,255,0.95); padding: 20px; border-radius: 15px; margin-bottom: 20px; text-align: center; }
        .metrics { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-bottom: 20px; }
        .metric { background: rgba(255,255,255,0.95); padding: 20px; border-radius: 10px; text-align: center; }
        .metric-value { font-size: 2em; font-weight: bold; color: #27ae60; }
        .chart-card { background: rgba(255,255,255,0.95); padding: 20px; border-radius: 15px; }
        .btn { padding: 10px 20px; background: #3498db; color: white; border: none; border-radius: 5px; margin: 5px; text-decoration: none; display: inline-block; cursor: pointer; }
        .status { color: #27ae60; font-weight: bold; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>⚡ Dashboard Performance</h1>
            <div class="status">🟢 Système Opérationnel</div>
            <a href="/" class="btn">🏠 Accueil</a>
            <button onclick="refreshMetrics()" class="btn">🔄 Actualiser</button>
            <button onclick="simulateLoadTest()" class="btn" style="background: #f39c12;">⚡ Test de Charge</button>
        </div>
        
        <div class="metrics">
            <div class="metric">
                <div class="metric-value" id="responseTime">150ms</div>
                <div>Temps de Réponse</div>
            </div>
            <div class="metric">
                <div class="metric-value" id="throughput">120/min</div>
                <div>Requêtes/min</div>
            </div>
            <div class="metric">
                <div class="metric-value" id="errorRate">0.2%</div>
                <div>Taux d'Erreur</div>
            </div>
            <div class="metric">
                <div class="metric-value" id="cacheHit">85%</div>
                <div>Cache Hit Rate</div>
            </div>
        </div>
        
        <div class="chart-card">
            <h3>Performance en Temps Réel</h3>
            <canvas id="perfChart"></canvas>
        </div>
    </div>
    
    <script>
        // Graphique de performance
        const perfCtx = document.getElementById('perfChart').getContext('2d');
        const perfChart = new Chart(perfCtx, {
            type: 'line',
            data: {
                labels: ['10:00', '10:05', '10:10', '10:15', '10:20', '10:25'],
                datasets: [{
                    label: 'Temps de Réponse (ms)',
                    data: [120, 150, 130, 140, 160, 150],
                    borderColor: '#3498db',
                    tension: 0.4
                }]
            },
            options: { responsive: true }
        });
        
        function refreshMetrics() {
            // Simulation de nouvelles métriques
            document.getElementById('responseTime').textContent = Math.floor(Math.random() * 100 + 100) + 'ms';
            document.getElementById('throughput').textContent = Math.floor(Math.random() * 50 + 100) + '/min';
            document.getElementById('errorRate').textContent = (Math.random() * 2).toFixed(1) + '%';
            document.getElementById('cacheHit').textContent = Math.floor(Math.random() * 20 + 75) + '%';
        }
        
        function simulateLoadTest() {
            alert('🧪 Test de charge simulé démarré!\\n\\nRésultats:\\n- 50 utilisateurs simultanés\\n- Temps moyen: 180ms\\n- Taux de succès: 98.5%\\n- Recommandation: Performance optimale');
        }
        
        // Actualisation automatique toutes les 30s
        setInterval(refreshMetrics, 30000);
    </script>
</body>
</html>
    """)

if __name__ == "__main__":
    print("🚀 Démarrage du serveur Track-C Integration (version simplifiée)...")
    print("🌐 Serveur disponible sur:")
    print("   - Accueil: http://127.0.0.1:8002/")
    print("   - Dashboard: http://127.0.0.1:8002/dashboard") 
    print("   - API Health: http://127.0.0.1:8002/api/health")
    print("   - API Docs: http://127.0.0.1:8002/api/docs")
    
    uvicorn.run(app, host="127.0.0.1", port=8002, log_level="info")
