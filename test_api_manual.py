"""
Test manuel de l'API Track-C
"""
import sys
sys.path.append('.')

from fastapi.testclient import TestClient
from api.server import app

def test_api():
    print("=== Test de l'API FastAPI ===")
    client = TestClient(app)
    
    # Test de l'endpoint de santé
    health_response = client.get('/health')
    print(f"✓ Health check: {health_response.status_code} - {health_response.json()}")
    
    # Test de l'endpoint simulate
    payload = {
        'duration': 12,
        'budget': 50000,
        'risk_level': 'medium',
        'parameters': {
            'inflation_rate': 0.02,
            'contingency': 0.10
        }
    }
    
    simulate_response = client.post('/simulate', json=payload)
    print(f"✓ Simulate endpoint: {simulate_response.status_code}")
    
    if simulate_response.status_code == 200:
        data = simulate_response.json()
        print(f"  - ID: {data['simulation_id']}")
        print(f"  - Coût total: {data['total_cost']:,.2f} $")
        print(f"  - Score confiance: {data['confidence_score']}")
        print(f"  - Recommandations: {len(data['recommendations'])}")
        print("✓ API complètement fonctionnelle!")
        
        # Afficher quelques recommandations
        print("\nRecommandations:")
        for i, rec in enumerate(data['recommendations'][:3], 1):
            print(f"  {i}. {rec}")
            
    else:
        print(f"✗ Erreur: {simulate_response.text}")

if __name__ == "__main__":
    test_api()
