"""
Serveur de développement pour l'API Track-C
Alternative à uvicorn pour les tests locaux
"""
import sys
sys.path.append('.')

import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import threading
import time

from api.simulation_engine import SPVSimulationEngine
from api.models import SimulationRequest, RiskLevel


class TrackCAPIHandler(BaseHTTPRequestHandler):
    """Gestionnaire HTTP pour l'API Track-C"""
    
    def __init__(self, *args, **kwargs):
        self.engine = SPVSimulationEngine()
        super().__init__(*args, **kwargs)
    
    def do_GET(self):
        """Gestion des requêtes GET"""
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/health':
            self.send_health_response()
        elif parsed_path.path == '/':
            self.send_welcome_response()
        elif parsed_path.path == '/docs':
            self.send_docs_response()
        else:
            self.send_error(404, "Endpoint not found")
    
    def do_POST(self):
        """Gestion des requêtes POST"""
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/simulate':
            self.handle_simulate()
        else:
            self.send_error(404, "Endpoint not found")
    
    def send_health_response(self):
        """Endpoint de santé"""
        response = {
            "status": "healthy",
            "service": "Track-C Integration API",
            "version": "1.0.0",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        self.send_json_response(response)
    
    def send_welcome_response(self):
        """Page d'accueil"""
        html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Track-C Integration API</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                .header { color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; }
                .endpoint { background: #f8f9fa; padding: 15px; margin: 10px 0; border-radius: 5px; }
                .method { color: white; padding: 4px 8px; border-radius: 3px; font-weight: bold; }
                .get { background: #28a745; }
                .post { background: #007bff; }
                code { background: #e9ecef; padding: 2px 4px; border-radius: 3px; }
            </style>
        </head>
        <body>
            <h1 class="header">🚀 Track-C Integration API</h1>
            <p>API de simulation SPV et prédiction MAPAQ - Jour 3 du développement</p>
            
            <h2>📋 Endpoints disponibles</h2>
            
            <div class="endpoint">
                <span class="method get">GET</span> <code>/health</code>
                <p>Vérification de l'état de santé de l'API</p>
            </div>
            
            <div class="endpoint">
                <span class="method post">POST</span> <code>/simulate</code>
                <p>Simulation des coûts SPV</p>
                <p><strong>Payload exemple:</strong></p>
                <pre>{
  "duration": 12,
  "budget": 50000,
  "risk_level": "medium",
  "parameters": {
    "inflation_rate": 0.02,
    "contingency": 0.10
  }
}</pre>
            </div>
            
            <h2>🧪 Test rapide</h2>
            <p>Utilisez curl ou un client HTTP pour tester:</p>
            <pre>curl -X POST http://localhost:8000/simulate \\
  -H "Content-Type: application/json" \\
  -d '{"duration": 12, "budget": 50000, "risk_level": "medium"}'</pre>
            
            <p><em>Serveur développé dans le cadre du projet Track-C Integration</em></p>
        </body>
        </html>
        """
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(html.encode())
    
    def send_docs_response(self):
        """Documentation API"""
        docs = {
            "title": "Track-C Integration API",
            "version": "1.0.0",
            "description": "API de simulation SPV et prédiction MAPAQ",
            "endpoints": {
                "/health": {
                    "method": "GET",
                    "description": "Vérification santé API",
                    "response": "JSON avec status, service, version, timestamp"
                },
                "/simulate": {
                    "method": "POST",
                    "description": "Simulation coûts SPV",
                    "parameters": {
                        "duration": "Durée en mois (1-60)",
                        "budget": "Budget disponible (min 1000)",
                        "risk_level": "Niveau de risque (low/medium/high)",
                        "parameters": "Paramètres optionnels (inflation_rate, contingency)"
                    },
                    "response": "Résultat de simulation avec coûts, recommandations, etc."
                }
            }
        }
        self.send_json_response(docs)
    
    def handle_simulate(self):
        """Gestion de l'endpoint /simulate"""
        try:
            # Lecture du payload
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            # Validation basique
            required_fields = ['duration', 'budget', 'risk_level']
            for field in required_fields:
                if field not in data:
                    self.send_error(400, f"Missing required field: {field}")
                    return
            
            # Conversion du niveau de risque
            risk_mapping = {
                'low': RiskLevel.LOW,
                'medium': RiskLevel.MEDIUM,
                'high': RiskLevel.HIGH
            }
            
            if data['risk_level'] not in risk_mapping:
                self.send_error(400, "Invalid risk_level. Must be: low, medium, high")
                return
            
            # Validation des valeurs
            if not (1 <= data['duration'] <= 60):
                self.send_error(400, "Duration must be between 1 and 60 months")
                return
            
            if data['budget'] < 1000:
                self.send_error(400, "Budget must be at least 1000")
                return
            
            # Création de la requête
            request = SimulationRequest(
                duration=data['duration'],
                budget=data['budget'],
                risk_level=risk_mapping[data['risk_level']],
                parameters=data.get('parameters', {})
            )
            
            # Exécution de la simulation
            result = self.engine.run_simulation(request)
            
            # Conversion en dictionnaire pour JSON
            response_data = {
                "simulation_id": result.simulation_id,
                "total_cost": result.total_cost,
                "monthly_breakdown": result.monthly_breakdown,
                "risk_assessment": result.risk_assessment.value,
                "confidence_score": result.confidence_score,
                "recommendations": result.recommendations,
                "created_at": result.created_at.isoformat()
            }
            
            self.send_json_response(response_data)
            
        except json.JSONDecodeError:
            self.send_error(400, "Invalid JSON payload")
        except Exception as e:
            self.send_error(500, f"Internal server error: {str(e)}")
    
    def send_json_response(self, data):
        """Envoi d'une réponse JSON"""
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        
        json_data = json.dumps(data, indent=2, ensure_ascii=False)
        self.wfile.write(json_data.encode('utf-8'))
    
    def do_OPTIONS(self):
        """Gestion CORS"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def log_message(self, format, *args):
        """Log des requêtes"""
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {format % args}")


def run_server(port=8000):
    """Lance le serveur de développement"""
    server_address = ('', port)
    httpd = HTTPServer(server_address, TrackCAPIHandler)
    
    print("=" * 60)
    print("🚀 SERVEUR TRACK-C API DÉMARRÉ")
    print("=" * 60)
    print(f"📍 Adresse: http://localhost:{port}")
    print(f"📋 Documentation: http://localhost:{port}/docs")
    print(f"❤️  Santé: http://localhost:{port}/health")
    print(f"🧪 Simulation: POST http://localhost:{port}/simulate")
    print("=" * 60)
    print("Appuyez sur Ctrl+C pour arrêter le serveur")
    print()
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Arrêt du serveur...")
        httpd.shutdown()


if __name__ == "__main__":
    run_server()
