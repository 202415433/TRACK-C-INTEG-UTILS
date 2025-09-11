"""
Test simple de l'endpoint /predict
"""
import sys
sys.path.append('.')

from fastapi.testclient import TestClient
from api.server import app

def test_predict_endpoint():
    print("🧪 TEST ENDPOINT /predict")
    print("=" * 40)
    
    try:
        client = TestClient(app)
        
        # Test basique de l'endpoint /predict
        payload = {
            "restaurant_data": {
                "name": "Restaurant Test API",
                "location": "Montreal, QC",
                "restaurant_type": "restaurant",
                "years_in_operation": 4,
                "employee_count": 12,
                "inspection_history": [
                    {
                        "date": "2023-08-15T10:00:00",
                        "score": 78,
                        "violations": ["Température réfrigérateur"],
                        "inspector_notes": "Amélioration nécessaire"
                    }
                ]
            },
            "prediction_horizon": 6
        }
        
        response = client.post("/predict", json=payload)
        print(f"✅ Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Prediction ID: {data['prediction_id']}")
            print(f"✅ Restaurant: {data['restaurant_name']}")
            print(f"✅ Probabilité: {data['risk_prediction']['risk_probability']:.3f}")
            print(f"✅ Catégorie: {data['risk_prediction']['risk_category']}")
            print(f"✅ Recommandations: {len(data['recommendations'])}")
            
            print("\n🎯 Facteurs de risque:")
            for factor, value in data["risk_prediction"]["factors"].items():
                print(f"  - {factor}: {value:.3f}")
            
            print("\n💡 Recommandations:")
            for i, rec in enumerate(data["recommendations"][:3], 1):
                print(f"  {i}. {rec}")
            
            print("\n✅ ENDPOINT /predict FONCTIONNEL!")
        else:
            print(f"❌ Erreur: {response.text}")
            
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_predict_endpoint()
