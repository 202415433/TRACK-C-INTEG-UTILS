"""
Test simple de l'API Track-C avec requests
"""
import requests
import json

def test_api():
    base_url = "http://localhost:8000"
    
    print("🧪 TEST SIMPLE API TRACK-C")
    print("=" * 40)
    
    # Test 1: Health check
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        print(f"✅ Health: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Service: {data['service']}")
    except Exception as e:
        print(f"❌ Health: {e}")
    
    # Test 2: Simulation
    try:
        payload = {
            "duration": 12,
            "budget": 50000,
            "risk_level": "medium"
        }
        
        response = requests.post(
            f"{base_url}/simulate", 
            json=payload, 
            timeout=10
        )
        
        print(f"✅ Simulate: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   ID: {data['simulation_id']}")
            print(f"   Coût: {data['total_cost']:,.0f} $")
            print(f"   Confiance: {data['confidence_score']:.2f}")
        else:
            print(f"   Erreur: {response.text}")
            
    except Exception as e:
        print(f"❌ Simulate: {e}")

if __name__ == "__main__":
    test_api()
