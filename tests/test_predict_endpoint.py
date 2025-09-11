"""
Tests unitaires pour l'endpoint POST /predict
Inspiré de l'architecture de tests du Jour 3
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
import json
from datetime import datetime, timedelta

from api.server import app
from api.models import PredictionRequest, RestaurantData, RestaurantType, InspectionHistory
from api.prediction_engine import MAPAQPredictionEngine


# Configuration du client de test
client = TestClient(app)


class TestPredictEndpoint:
    """Tests pour l'endpoint POST /predict"""
    
    def test_predict_endpoint_success_basic(self):
        """Test basique de prédiction réussie"""
        payload = {
            "restaurant_data": {
                "name": "Restaurant Test",
                "location": "Montreal, QC",
                "restaurant_type": "restaurant",
                "years_in_operation": 5,
                "employee_count": 10,
                "inspection_history": []
            },
            "prediction_horizon": 6
        }
        
        response = client.post("/predict", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        
        # Vérifications de structure
        assert "prediction_id" in data
        assert "restaurant_name" in data
        assert "risk_prediction" in data
        assert "recommendations" in data
        assert "next_inspection_suggested" in data
        assert "created_at" in data
        
        # Vérifications des données de prédiction
        risk_pred = data["risk_prediction"]
        assert "risk_probability" in risk_pred
        assert "risk_category" in risk_pred
        assert "confidence_interval" in risk_pred
        assert "factors" in risk_pred
        
        # Vérifications de valeurs
        assert data["restaurant_name"] == "Restaurant Test"
        assert 0.0 <= risk_pred["risk_probability"] <= 1.0
        assert risk_pred["risk_category"] in ["low", "medium", "high"]
        assert len(risk_pred["confidence_interval"]) == 2
        assert isinstance(data["recommendations"], list)
        assert len(data["recommendations"]) >= 1
    
    def test_predict_endpoint_with_inspection_history(self):
        """Test avec historique d'inspections"""
        payload = {
            "restaurant_data": {
                "name": "Restaurant Historique",
                "location": "Quebec, QC",
                "restaurant_type": "fast_food",
                "years_in_operation": 2,
                "employee_count": 15,
                "inspection_history": [
                    {
                        "date": "2023-06-15T14:30:00",
                        "score": 65,
                        "violations": ["Température réfrigérateur", "Nettoyage surfaces"],
                        "inspector_notes": "Amélioration requise"
                    },
                    {
                        "date": "2023-12-10T10:00:00",
                        "score": 80,
                        "violations": ["Documentation incomplète"],
                        "inspector_notes": "Progrès notable"
                    }
                ]
            },
            "prediction_horizon": 12
        }
        
        response = client.post("/predict", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        
        # Vérifications spécifiques à l'historique
        risk_pred = data["risk_prediction"]
        factors = risk_pred["factors"]
        
        assert "inspection_history" in factors
        assert factors["inspection_history"] > 0  # Doit avoir un impact
        
        # Fast food avec historique moyen devrait avoir risque modéré à élevé
        assert risk_pred["risk_probability"] >= 0.3
        
        # Recommandations spécifiques attendues
        recommendations_text = " ".join(data["recommendations"]).lower()
        assert any(keyword in recommendations_text 
                  for keyword in ["inspection", "température", "amélioration"])
    
    def test_predict_endpoint_high_risk_scenario(self):
        """Test scénario haut risque"""
        payload = {
            "restaurant_data": {
                "name": "Restaurant Haut Risque",
                "location": "Montreal, QC",  # Zone à risque
                "restaurant_type": "catering",  # Type à haut risque
                "years_in_operation": 1,  # Nouveau
                "employee_count": 25,  # Grande équipe
                "inspection_history": [
                    {
                        "date": "2023-11-01T09:00:00",
                        "score": 45,  # Score très faible
                        "violations": [
                            "Température dangereuse",
                            "Contamination croisée",
                            "Personnel non formé",
                            "Équipement défaillant"
                        ],
                        "inspector_notes": "Violations graves détectées"
                    }
                ]
            },
            "prediction_horizon": 3
        }
        
        response = client.post("/predict", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        
        risk_pred = data["risk_prediction"]
        
        # Devrait être classé comme haut risque
        assert risk_pred["risk_category"] == "high"
        assert risk_pred["risk_probability"] >= 0.7
        
        # Recommandations urgentes attendues
        recommendations_text = " ".join(data["recommendations"]).lower()
        assert any(keyword in recommendations_text 
                  for keyword in ["prioritaire", "urgente", "formation", "surveillance"])
        
        # Prochaine inspection devrait être rapide
        next_inspection = datetime.fromisoformat(data["next_inspection_suggested"].replace('Z', '+00:00'))
        days_until = (next_inspection - datetime.now()).days
        assert days_until <= 60  # Moins de 2 mois
    
    def test_predict_endpoint_low_risk_scenario(self):
        """Test scénario faible risque"""
        payload = {
            "restaurant_data": {
                "name": "Restaurant Excellent",
                "location": "Sherbrooke, QC",  # Zone moins risquée
                "restaurant_type": "cafe",  # Type faible risque
                "years_in_operation": 10,  # Expérience
                "employee_count": 5,  # Petite équipe
                "inspection_history": [
                    {
                        "date": "2023-08-15T11:00:00",
                        "score": 95,
                        "violations": [],
                        "inspector_notes": "Excellent établissement"
                    },
                    {
                        "date": "2023-02-20T14:00:00",
                        "score": 92,
                        "violations": ["Documentation mineure"],
                        "inspector_notes": "Très bonnes pratiques"
                    }
                ]
            },
            "prediction_horizon": 12
        }
        
        response = client.post("/predict", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        
        risk_pred = data["risk_prediction"]
        
        # Devrait être classé comme faible risque
        assert risk_pred["risk_category"] == "low"
        assert risk_pred["risk_probability"] <= 0.3
        
        # Recommandations positives
        recommendations_text = " ".join(data["recommendations"]).lower()
        assert any(keyword in recommendations_text 
                  for keyword in ["maintenir", "bonnes pratiques", "standard"])
    
    def test_predict_endpoint_validation_errors(self):
        """Test des erreurs de validation"""
        # Horizon de prédiction invalide (trop long)
        payload = {
            "restaurant_data": {
                "name": "Restaurant Test",
                "location": "Montreal, QC",
                "restaurant_type": "restaurant",
                "years_in_operation": 5
            },
            "prediction_horizon": 30  # > 24 mois
        }
        
        response = client.post("/predict", json=payload)
        assert response.status_code == 400
        
        # Horizon de prédiction invalide (trop court)
        payload["prediction_horizon"] = 0
        response = client.post("/predict", json=payload)
        assert response.status_code == 422
        
        # Type de restaurant invalide
        payload = {
            "restaurant_data": {
                "name": "Restaurant Test",
                "location": "Montreal, QC",
                "restaurant_type": "invalid_type",
                "years_in_operation": 5
            },
            "prediction_horizon": 6
        }
        
        response = client.post("/predict", json=payload)
        assert response.status_code == 422
        
        # Années d'opération négatives
        payload = {
            "restaurant_data": {
                "name": "Restaurant Test",
                "location": "Montreal, QC",
                "restaurant_type": "restaurant",
                "years_in_operation": -1
            },
            "prediction_horizon": 6
        }
        
        response = client.post("/predict", json=payload)
        assert response.status_code == 422
    
    def test_predict_endpoint_factors_consistency(self):
        """Test de cohérence des facteurs de risque"""
        payload = {
            "restaurant_data": {
                "name": "Restaurant Facteurs",
                "location": "Laval, QC",
                "restaurant_type": "restaurant",
                "years_in_operation": 3,
                "employee_count": 12,
                "inspection_history": [
                    {
                        "date": "2023-09-01T10:00:00",
                        "score": 75,
                        "violations": ["Température"],
                        "inspector_notes": "Correct"
                    }
                ]
            },
            "prediction_horizon": 6
        }
        
        response = client.post("/predict", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        factors = data["risk_prediction"]["factors"]
        
        # Vérification que tous les facteurs attendus sont présents
        expected_factors = [
            "inspection_history", "restaurant_type", "location_risk",
            "operational_factors", "temporal_factors"
        ]
        
        for factor in expected_factors:
            assert factor in factors
            assert 0.0 <= factors[factor] <= 1.0
        
        # Vérification cohérence intervalle de confiance
        confidence_interval = data["risk_prediction"]["confidence_interval"]
        assert confidence_interval[0] <= confidence_interval[1]
        assert confidence_interval[0] >= 0.0
        assert confidence_interval[1] <= 1.0


class TestPredictionEngine:
    """Tests unitaires pour le moteur de prédiction MAPAQ"""
    
    def setup_method(self):
        """Configuration avant chaque test"""
        self.engine = MAPAQPredictionEngine()
    
    def test_prediction_engine_initialization(self):
        """Test d'initialisation du moteur"""
        assert self.engine is not None
        assert hasattr(self.engine, 'risk_weights')
        assert hasattr(self.engine, 'restaurant_risk_factors')
        assert hasattr(self.engine, 'risk_thresholds')
        
        # Vérification des poids (doivent sommer à 1.0)
        total_weight = sum(self.engine.risk_weights.values())
        assert abs(total_weight - 1.0) < 0.01
    
    def test_restaurant_type_factors(self):
        """Test des facteurs par type de restaurant"""
        # Catering devrait avoir le risque le plus élevé
        catering_factor = self.engine.restaurant_risk_factors[RestaurantType.CATERING]
        cafe_factor = self.engine.restaurant_risk_factors[RestaurantType.CAFE]
        
        assert catering_factor > cafe_factor
        
        # Tous les facteurs doivent être positifs
        for factor in self.engine.restaurant_risk_factors.values():
            assert factor > 0
    
    def test_risk_classification(self):
        """Test de classification des risques"""
        # Test des seuils
        assert self.engine._classify_risk(0.1) == "low"
        assert self.engine._classify_risk(0.5) == "medium"  
        assert self.engine._classify_risk(0.8) == "high"
        
        # Test des limites
        assert self.engine._classify_risk(0.0) == "low"
        assert self.engine._classify_risk(1.0) == "high"
    
    def test_inspection_history_factor_calculation(self):
        """Test du calcul du facteur historique"""
        # Création d'un contexte de test
        from api.prediction_engine import PredictionContext
        
        # Contexte avec bon historique
        good_inspection = InspectionHistory(
            date=datetime.now() - timedelta(days=30),
            score=90,
            violations=[],
            inspector_notes="Excellent"
        )
        
        context_good = PredictionContext(
            restaurant_name="Test",
            restaurant_type=RestaurantType.RESTAURANT,
            years_in_operation=5,
            employee_count=10,
            location="montreal",
            inspection_history=[good_inspection],
            prediction_horizon=6,
            additional_info={}
        )
        
        good_factor = self.engine._calculate_inspection_history_factor(context_good)
        
        # Contexte avec mauvais historique
        bad_inspection = InspectionHistory(
            date=datetime.now() - timedelta(days=30),
            score=40,
            violations=["Grave", "Très grave", "Critique"],
            inspector_notes="Problèmes majeurs"
        )
        
        context_bad = PredictionContext(
            restaurant_name="Test",
            restaurant_type=RestaurantType.RESTAURANT,
            years_in_operation=5,
            employee_count=10,
            location="montreal",
            inspection_history=[bad_inspection],
            prediction_horizon=6,
            additional_info={}
        )
        
        bad_factor = self.engine._calculate_inspection_history_factor(context_bad)
        
        # Le mauvais historique doit donner un facteur de risque plus élevé
        assert bad_factor > good_factor
        assert 0.0 <= good_factor <= 1.0
        assert 0.0 <= bad_factor <= 1.0
    
    def test_confidence_interval_calculation(self):
        """Test du calcul de l'intervalle de confiance"""
        from api.prediction_engine import RiskFactor
        
        # Facteurs de test
        factors = [
            RiskFactor("test1", 0.2, 0.5, "Test 1"),
            RiskFactor("test2", 0.3, 0.6, "Test 2"),
            RiskFactor("test3", 0.5, 0.4, "Test 3")
        ]
        
        probability = 0.5
        interval = self.engine._calculate_confidence_interval(probability, factors)
        
        # Vérifications
        assert len(interval) == 2
        assert interval[0] <= interval[1]
        assert 0.0 <= interval[0] <= 1.0
        assert 0.0 <= interval[1] <= 1.0
        assert interval[0] <= probability <= interval[1]
    
    def test_recommendations_generation(self):
        """Test de génération des recommandations"""
        from api.prediction_engine import PredictionContext, RiskFactor
        
        context = PredictionContext(
            restaurant_name="Test Restaurant",
            restaurant_type=RestaurantType.FAST_FOOD,
            years_in_operation=1,
            employee_count=20,
            location="montreal",
            inspection_history=[],
            prediction_horizon=6,
            additional_info={}
        )
        
        # Facteurs de haut risque
        high_risk_factors = [
            RiskFactor("inspection_history", 0.35, 0.8, "Historique"),
            RiskFactor("restaurant_type", 0.20, 0.7, "Type"),
            RiskFactor("location_risk", 0.15, 0.6, "Location"),
            RiskFactor("operational_factors", 0.15, 0.9, "Opérationnel"),
            RiskFactor("temporal_factors", 0.15, 0.5, "Temporel")
        ]
        
        recommendations = self.engine._generate_recommendations(
            context, high_risk_factors, 0.8
        )
        
        # Vérifications
        assert isinstance(recommendations, list)
        assert len(recommendations) >= 1
        assert len(recommendations) <= 6  # Limite fixée
        
        # Doit contenir des recommandations urgentes pour haut risque
        recommendations_text = " ".join(recommendations).lower()
        assert any(keyword in recommendations_text 
                  for keyword in ["prioritaire", "urgente", "surveillance", "formation"])
    
    def test_next_inspection_suggestion(self):
        """Test de suggestion de prochaine inspection"""
        from api.prediction_engine import PredictionContext
        from api.models import RiskLevel
        
        context = PredictionContext(
            restaurant_name="Test",
            restaurant_type=RestaurantType.RESTAURANT,
            years_in_operation=5,
            employee_count=10,
            location="montreal",
            inspection_history=[],
            prediction_horizon=6,
            additional_info={}
        )
        
        # Test pour différents niveaux de risque
        high_risk_date = self.engine._suggest_next_inspection(context, RiskLevel.HIGH)
        medium_risk_date = self.engine._suggest_next_inspection(context, RiskLevel.MEDIUM)
        low_risk_date = self.engine._suggest_next_inspection(context, RiskLevel.LOW)
        
        # Vérifications temporelles
        now = datetime.now()
        
        # Haut risque = inspection plus rapide
        high_days = (high_risk_date - now).days
        medium_days = (medium_risk_date - now).days
        low_days = (low_risk_date - now).days
        
        assert high_days <= medium_days <= low_days
        assert high_days >= 0  # Pas dans le passé
        assert low_days <= 365  # Pas plus d'un an


class TestPredictionIntegration:
    """Tests d'intégration pour la prédiction complète"""
    
    def test_end_to_end_prediction_flow(self):
        """Test du flux complet de prédiction"""
        payload = {
            "restaurant_data": {
                "name": "Restaurant Intégration",
                "location": "Gatineau, QC",
                "restaurant_type": "bar",
                "years_in_operation": 7,
                "employee_count": 15,
                "inspection_history": [
                    {
                        "date": "2023-05-10T13:00:00",
                        "score": 82,
                        "violations": ["Nettoyage mineur"],
                        "inspector_notes": "Globalement satisfaisant"
                    }
                ],
                "additional_info": {
                    "has_terrace": True,
                    "serves_food": True
                }
            },
            "prediction_horizon": 9
        }
        
        # Appel API
        response = client.post("/predict", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        
        # Vérifications complètes
        assert data["prediction_id"].startswith("pred_")
        assert len(data["prediction_id"]) == 15  # "pred_" + 10 caractères hex
        
        # Cohérence des données
        risk_pred = data["risk_prediction"]
        assert risk_pred["confidence_interval"][0] <= risk_pred["risk_probability"] <= risk_pred["confidence_interval"][1]
        
        # Qualité des recommandations
        assert len(data["recommendations"]) >= 1
        assert all(len(rec) > 10 for rec in data["recommendations"])  # Recommandations substantielles
        
        # Date d'inspection future
        next_inspection = datetime.fromisoformat(data["next_inspection_suggested"].replace('Z', '+00:00'))
        assert next_inspection > datetime.now()
    
    def test_prediction_consistency_different_requests(self):
        """Test de cohérence entre différentes requêtes"""
        base_payload = {
            "restaurant_data": {
                "name": "Restaurant Cohérence",
                "location": "Montreal, QC",
                "restaurant_type": "restaurant",
                "years_in_operation": 4,
                "employee_count": 8
            },
            "prediction_horizon": 6
        }
        
        # Requête sans historique
        payload1 = base_payload.copy()
        payload1["restaurant_data"]["inspection_history"] = []
        
        # Requête avec bon historique
        payload2 = base_payload.copy()
        payload2["restaurant_data"]["inspection_history"] = [
            {
                "date": "2023-08-01T10:00:00",
                "score": 88,
                "violations": [],
                "inspector_notes": "Très bien"
            }
        ]
        
        response1 = client.post("/predict", json=payload1)
        response2 = client.post("/predict", json=payload2)
        
        assert response1.status_code == 200
        assert response2.status_code == 200
        
        data1 = response1.json()
        data2 = response2.json()
        
        # Le restaurant avec bon historique devrait avoir moins de risque
        risk1 = data1["risk_prediction"]["risk_probability"]
        risk2 = data2["risk_prediction"]["risk_probability"]
        
        # Tolérance pour la variabilité aléatoire
        assert risk2 <= risk1 + 0.1


# Fixtures pour les tests
@pytest.fixture
def sample_restaurant_data():
    """Données de restaurant standard pour les tests"""
    return {
        "name": "Restaurant Fixture",
        "location": "Montreal, QC",
        "restaurant_type": "restaurant",
        "years_in_operation": 5,
        "employee_count": 10,
        "inspection_history": [
            {
                "date": "2023-06-01T12:00:00",
                "score": 78,
                "violations": ["Température"],
                "inspector_notes": "Satisfaisant"
            }
        ]
    }


@pytest.fixture
def sample_prediction_request():
    """Requête de prédiction standard pour les tests"""
    return {
        "restaurant_data": {
            "name": "Restaurant Test",
            "location": "Quebec, QC",
            "restaurant_type": "cafe",
            "years_in_operation": 3,
            "employee_count": 6
        },
        "prediction_horizon": 12
    }


# Tests de performance
class TestPredictionPerformance:
    """Tests de performance pour la prédiction"""
    
    def test_prediction_response_time(self):
        """Test du temps de réponse de la prédiction"""
        import time
        
        payload = {
            "restaurant_data": {
                "name": "Restaurant Performance",
                "location": "Montreal, QC",
                "restaurant_type": "catering",
                "years_in_operation": 2,
                "employee_count": 30,
                "inspection_history": [
                    {
                        "date": "2023-01-15T09:00:00",
                        "score": 60,
                        "violations": ["Multiple violations"],
                        "inspector_notes": "Amélioration requise"
                    }
                ] * 5  # Historique plus long
            },
            "prediction_horizon": 18
        }
        
        start_time = time.time()
        response = client.post("/predict", json=payload)
        end_time = time.time()
        
        assert response.status_code == 200
        response_time = end_time - start_time
        
        # La prédiction doit être rapide (moins de 3 secondes)
        assert response_time < 3.0
    
    def test_prediction_with_large_history(self):
        """Test avec un historique d'inspections important"""
        # Création d'un historique de 20 inspections
        inspection_history = []
        for i in range(20):
            inspection_history.append({
                "date": f"2023-{(i % 12) + 1:02d}-01T10:00:00",
                "score": 70 + (i % 30),  # Scores variables
                "violations": [f"Violation {i}"] if i % 3 == 0 else [],
                "inspector_notes": f"Inspection {i}"
            })
        
        payload = {
            "restaurant_data": {
                "name": "Restaurant Historique Complet",
                "location": "Montreal, QC",
                "restaurant_type": "restaurant",
                "years_in_operation": 10,
                "employee_count": 25,
                "inspection_history": inspection_history
            },
            "prediction_horizon": 12
        }
        
        response = client.post("/predict", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        
        # Vérification que toutes les données sont traitées
        assert "inspection_history" in data["risk_prediction"]["factors"]
        assert len(data["recommendations"]) >= 1
