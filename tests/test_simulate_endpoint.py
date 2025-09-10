"""
Tests unitaires pour l'endpoint POST /simulate
Inspiré de l'architecture de tests Track-A-FACE
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
import json

from api.server import app
from api.models import SimulationRequest, RiskLevel
from api.simulation_engine import SPVSimulationEngine


# Configuration du client de test
client = TestClient(app)


class TestSimulateEndpoint:
    """Tests pour l'endpoint POST /simulate"""
    
    def test_simulate_endpoint_success_basic(self):
        """Test basique de simulation réussie"""
        payload = {
            "duration": 12,
            "budget": 50000,
            "risk_level": "medium",
            "parameters": {}
        }
        
        response = client.post("/simulate", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        
        # Vérifications de structure
        assert "simulation_id" in data
        assert "total_cost" in data
        assert "monthly_breakdown" in data
        assert "risk_assessment" in data
        assert "confidence_score" in data
        assert "recommendations" in data
        assert "created_at" in data
        
        # Vérifications de valeurs
        assert data["risk_assessment"] == "medium"
        assert len(data["monthly_breakdown"]) == 12
        assert 0.4 <= data["confidence_score"] <= 0.98
        assert data["total_cost"] > 0
        assert isinstance(data["recommendations"], list)
    
    def test_simulate_endpoint_success_with_parameters(self):
        """Test avec paramètres additionnels"""
        payload = {
            "duration": 6,
            "budget": 25000,
            "risk_level": "low",
            "parameters": {
                "inflation_rate": 0.03,
                "contingency": 0.15
            }
        }
        
        response = client.post("/simulate", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["risk_assessment"] == "low"
        assert len(data["monthly_breakdown"]) == 6
        # Score de confiance plus élevé pour risque faible et courte durée
        assert data["confidence_score"] >= 0.8
    
    def test_simulate_endpoint_high_risk_long_duration(self):
        """Test avec haut risque et longue durée"""
        payload = {
            "duration": 24,
            "budget": 120000,
            "risk_level": "high",
            "parameters": {
                "inflation_rate": 0.04,
                "contingency": 0.20
            }
        }
        
        response = client.post("/simulate", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["risk_assessment"] == "high"
        assert len(data["monthly_breakdown"]) == 24
        # Score de confiance plus faible pour haut risque et longue durée
        assert data["confidence_score"] <= 0.85
        # Doit contenir des recommandations spécifiques au haut risque
        recommendations_text = " ".join(data["recommendations"])
        assert any(keyword in recommendations_text.lower() 
                  for keyword in ["risque", "surveillance", "révision"])
    
    def test_simulate_endpoint_validation_errors(self):
        """Test des erreurs de validation"""
        # Durée invalide (trop courte)
        payload = {
            "duration": 0,
            "budget": 50000,
            "risk_level": "medium"
        }
        
        response = client.post("/simulate", json=payload)
        assert response.status_code == 422
        
        # Durée invalide (trop longue)
        payload["duration"] = 61
        response = client.post("/simulate", json=payload)
        assert response.status_code == 422
        
        # Budget invalide
        payload = {
            "duration": 12,
            "budget": 500,  # Moins que le minimum de 1000
            "risk_level": "medium"
        }
        
        response = client.post("/simulate", json=payload)
        assert response.status_code == 400
        
        # Niveau de risque invalide
        payload = {
            "duration": 12,
            "budget": 50000,
            "risk_level": "invalid_risk"
        }
        
        response = client.post("/simulate", json=payload)
        assert response.status_code == 422
    
    def test_simulate_endpoint_budget_analysis(self):
        """Test de l'analyse budget vs coût estimé"""
        # Budget insuffisant
        payload = {
            "duration": 12,
            "budget": 30000,  # Budget probablement insuffisant
            "risk_level": "high",
            "parameters": {}
        }
        
        response = client.post("/simulate", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        recommendations_text = " ".join(data["recommendations"])
        
        # Doit contenir une recommandation sur le budget
        assert any(keyword in recommendations_text.lower() 
                  for keyword in ["budget", "insuffisant", "dépassement"])
    
    def test_simulate_endpoint_monthly_breakdown_consistency(self):
        """Test de cohérence de la répartition mensuelle"""
        payload = {
            "duration": 12,
            "budget": 60000,
            "risk_level": "medium",
            "parameters": {
                "inflation_rate": 0.02,
                "contingency": 0.10
            }
        }
        
        response = client.post("/simulate", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        monthly_breakdown = data["monthly_breakdown"]
        
        # Vérifications de cohérence
        assert len(monthly_breakdown) == 12
        assert all(cost > 0 for cost in monthly_breakdown)
        
        # Le coût doit généralement augmenter avec l'inflation
        # (avec une tolérance pour les variations saisonnières)
        first_quarter_avg = sum(monthly_breakdown[:3]) / 3
        last_quarter_avg = sum(monthly_breakdown[-3:]) / 3
        assert last_quarter_avg >= first_quarter_avg * 0.95  # Tolérance 5%
        
        # Somme des coûts mensuels + contingence = coût total
        base_cost = sum(monthly_breakdown)
        expected_total = base_cost * 1.10  # 10% contingence
        assert abs(data["total_cost"] - expected_total) < base_cost * 0.01  # Tolérance 1%


class TestSimulationEngine:
    """Tests unitaires pour le moteur de simulation SPV"""
    
    def setup_method(self):
        """Configuration avant chaque test"""
        self.engine = SPVSimulationEngine()
    
    def test_simulation_engine_initialization(self):
        """Test d'initialisation du moteur"""
        assert self.engine is not None
        assert hasattr(self.engine, 'constants')
        assert hasattr(self.engine, 'cost_categories')
        
        # Vérification des catégories de coût
        categories = self.engine.cost_categories
        assert len(categories) == 4
        assert sum(categories.values()) == 1.0  # Total = 100%
    
    def test_seasonal_factors_calculation(self):
        """Test du calcul des facteurs saisonniers"""
        duration = 12
        factors = self.engine._calculate_seasonal_factors(duration)
        
        assert len(factors) == duration
        assert all(0.8 <= factor <= 1.2 for factor in factors)
        
        # Les facteurs doivent varier (pas tous identiques)
        assert len(set(factors)) > 1
    
    def test_market_conditions_simulation(self):
        """Test de simulation des conditions de marché"""
        request = SimulationRequest(
            duration=12,
            budget=50000,
            risk_level=RiskLevel.MEDIUM
        )
        
        conditions = self.engine._simulate_market_conditions(request)
        
        required_keys = ["market_volatility", "economic_stability", 
                        "sector_growth", "competition_factor"]
        assert all(key in conditions for key in required_keys)
        
        # Vérification des plages de valeurs
        assert 0.02 <= conditions["market_volatility"] <= 0.12
        assert 0.9 <= conditions["economic_stability"] <= 1.1
        assert 0.98 <= conditions["sector_growth"] <= 1.05
        assert 0.95 <= conditions["competition_factor"] <= 1.08
    
    def test_confidence_score_calculation(self):
        """Test du calcul du score de confiance"""
        # Test avec différents niveaux de risque
        test_cases = [
            (RiskLevel.LOW, 6, 0.85),      # Risque faible, courte durée
            (RiskLevel.MEDIUM, 12, 0.80),  # Risque moyen, durée standard
            (RiskLevel.HIGH, 24, 0.70)     # Risque élevé, longue durée
        ]
        
        for risk_level, duration, expected_min_confidence in test_cases:
            request = SimulationRequest(
                duration=duration,
                budget=50000,
                risk_level=risk_level
            )
            
            context = self.engine._initialize_context(request)
            components = self.engine._calculate_cost_components(context)
            confidence = self.engine._calculate_confidence_score(context, components)
            
            assert 0.4 <= confidence <= 0.98
            # Le score doit être dans la plage attendue selon le risque
            if risk_level == RiskLevel.LOW:
                assert confidence >= 0.8
            elif risk_level == RiskLevel.HIGH:
                assert confidence <= 0.85
    
    def test_cost_components_calculation(self):
        """Test du calcul des composants de coût"""
        request = SimulationRequest(
            duration=12,
            budget=50000,
            risk_level=RiskLevel.MEDIUM
        )
        
        context = self.engine._initialize_context(request)
        components = self.engine._calculate_cost_components(context)
        
        # Doit avoir 4 catégories de coût
        assert len(components) == 4
        
        # Chaque composant doit avoir les bonnes propriétés
        for component in components:
            assert hasattr(component, 'category')
            assert hasattr(component, 'monthly_amounts')
            assert len(component.monthly_amounts) == 12
            assert all(amount > 0 for amount in component.monthly_amounts)
    
    def test_recommendations_generation(self):
        """Test de génération des recommandations"""
        # Test avec budget insuffisant
        request = SimulationRequest(
            duration=12,
            budget=20000,  # Budget probablement insuffisant
            risk_level=RiskLevel.HIGH
        )
        
        context = self.engine._initialize_context(request)
        components = self.engine._calculate_cost_components(context)
        total_cost = 60000  # Coût simulé élevé
        
        recommendations = self.engine._generate_recommendations(
            context, components, total_cost
        )
        
        assert isinstance(recommendations, list)
        assert len(recommendations) <= 8  # Maximum 8 recommandations
        
        # Doit contenir des recommandations pertinentes
        recommendations_text = " ".join(recommendations).lower()
        assert any(keyword in recommendations_text 
                  for keyword in ["budget", "risque", "surveillance"])


class TestSimulationIntegration:
    """Tests d'intégration pour la simulation complète"""
    
    def test_end_to_end_simulation_flow(self):
        """Test du flux complet de simulation"""
        payload = {
            "duration": 18,
            "budget": 75000,
            "risk_level": "medium",
            "parameters": {
                "inflation_rate": 0.025,
                "contingency": 0.12
            }
        }
        
        # Appel API
        response = client.post("/simulate", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        
        # Vérifications complètes
        assert data["simulation_id"].startswith("sim_")
        assert len(data["simulation_id"]) == 14  # "sim_" + 10 caractères hex
        
        # Cohérence des données
        monthly_sum = sum(data["monthly_breakdown"])
        expected_total = monthly_sum * 1.12  # 12% contingence
        assert abs(data["total_cost"] - expected_total) < monthly_sum * 0.02
        
        # Qualité des recommandations
        assert len(data["recommendations"]) >= 1
        assert all(len(rec) > 10 for rec in data["recommendations"])  # Recommandations substantielles
    
    def test_simulation_reproducibility(self):
        """Test de reproductibilité avec seed fixe"""
        payload = {
            "duration": 12,
            "budget": 50000,
            "risk_level": "medium",
            "parameters": {}
        }
        
        # Deux appels identiques
        response1 = client.post("/simulate", json=payload)
        response2 = client.post("/simulate", json=payload)
        
        assert response1.status_code == 200
        assert response2.status_code == 200
        
        data1 = response1.json()
        data2 = response2.json()
        
        # Les IDs doivent être différents
        assert data1["simulation_id"] != data2["simulation_id"]
        
        # Mais les coûts doivent être dans la même plage (variation aléatoire limitée)
        cost_diff_ratio = abs(data1["total_cost"] - data2["total_cost"]) / data1["total_cost"]
        assert cost_diff_ratio < 0.1  # Variation max 10%


# Fixtures pour les tests
@pytest.fixture
def sample_simulation_request():
    """Requête de simulation standard pour les tests"""
    return {
        "duration": 12,
        "budget": 50000,
        "risk_level": "medium",
        "parameters": {
            "inflation_rate": 0.02,
            "contingency": 0.10
        }
    }


@pytest.fixture
def mock_simulation_engine():
    """Mock du moteur de simulation pour tests isolés"""
    with patch('api.services.SPVSimulationEngine') as mock:
        mock_instance = Mock()
        mock.return_value = mock_instance
        yield mock_instance


# Tests de performance
class TestSimulationPerformance:
    """Tests de performance pour la simulation"""
    
    def test_simulation_response_time(self):
        """Test du temps de réponse de la simulation"""
        import time
        
        payload = {
            "duration": 24,
            "budget": 100000,
            "risk_level": "high",
            "parameters": {}
        }
        
        start_time = time.time()
        response = client.post("/simulate", json=payload)
        end_time = time.time()
        
        assert response.status_code == 200
        response_time = end_time - start_time
        
        # La simulation doit être rapide (moins de 2 secondes)
        assert response_time < 2.0
    
    def test_simulation_memory_usage(self):
        """Test basique d'utilisation mémoire"""
        payload = {
            "duration": 60,  # Durée maximale
            "budget": 200000,
            "risk_level": "medium",
            "parameters": {}
        }
        
        response = client.post("/simulate", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["monthly_breakdown"]) == 60
        # Vérification que toutes les données sont présentes
        assert all(key in data for key in ["simulation_id", "total_cost", 
                                          "monthly_breakdown", "recommendations"])
