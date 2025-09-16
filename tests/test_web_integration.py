# ===========================================
# File: tests/test_web_integration.py
# Purpose: Tests d'intégration end-to-end des interfaces web
# ===========================================

import sys
sys.path.append('.')

import pytest
import asyncio
import json
from unittest.mock import Mock, patch, AsyncMock
from fastapi.testclient import TestClient
from web.spv_interface import SPVInterface
from web.mapaq_interface import MAPAQInterface
from web.dashboard import Dashboard
from web.components import WebComponentRenderer
from api.server import app
from api.models import SimulationRequest, PredictionRequest, RiskLevel


class TestSPVIntegration:
    """Tests d'intégration pour l'interface SPV"""
    
    def setup_method(self):
        """Configuration pour chaque test"""
        self.spv_interface = SPVInterface()
        self.client = TestClient(app)
    
    def test_spv_form_creation(self):
        """Test création du formulaire SPV"""
        form, risk_dropdown = self.spv_interface.create_simulation_form()
        
        assert form is not None
        assert form.component_id == "spv-simulation-form"
        assert form.title == "Simulation de Coûts SPV"
        assert form.method == "POST"
        assert form.action == "/api/simulate"
        
        # Vérifier les groupes de champs
        assert len(form.groups) == 2  # Main group + Advanced group
        
        # Vérifier le dropdown de risque
        assert risk_dropdown is not None
        assert risk_dropdown.component_id == "spv-risk-level"
        assert len(risk_dropdown.options) == 3  # low, medium, high
    
    def test_spv_form_validation(self):
        """Test validation des données du formulaire SPV"""
        # Données valides
        valid_data = {
            'spv-duration': '12',
            'spv-budget': '50000',
            'spv-risk-level': 'medium'
        }
        
        request = self.spv_interface.get_form_data_as_simulation_request(valid_data)
        assert request.duration == 12
        assert request.budget == 50000.0
        assert request.risk_level == RiskLevel.MEDIUM
        
        # Données invalides
        invalid_data = {
            'spv-duration': '0',  # Trop petit
            'spv-budget': '500',  # Trop petit
            'spv-risk-level': 'invalid'
        }
        
        with pytest.raises((ValueError, KeyError)):
            self.spv_interface.get_form_data_as_simulation_request(invalid_data)
    
    def test_spv_results_display(self):
        """Test affichage des résultats SPV"""
        mock_results = {
            'simulation_id': 'test_sim_001',
            'total_cost': 54401,
            'confidence_score': 0.77,
            'estimated_duration': 12,
            'cost_breakdown': {
                'personnel': 32640,
                'equipment': 10880,
                'materials': 7650,
                'overhead': 3231
            },
            'risk_assessment': {
                'overall_risk': 'medium'
            },
            'recommendations': [
                "Prévoir une marge de 10% pour les imprévus",
                "Optimiser les coûts de personnel"
            ]
        }
        
        container, stats_grid, breakdown_card, recommendations_card = self.spv_interface.create_results_display(mock_results)
        
        assert container is not None
        assert stats_grid is not None
        assert breakdown_card is not None
        assert recommendations_card is not None
        
        # Vérifier le contenu des cartes
        assert breakdown_card.title == "Répartition des Coûts"
        assert recommendations_card.title == "Recommandations"
    
    def test_spv_html_generation(self):
        """Test génération HTML complète"""
        html = self.spv_interface.generate_html_page()
        
        assert html is not None
        assert len(html) > 1000  # HTML substantiel
        assert "Simulation SPV - Track-C Integration" in html
        assert "spv-simulation-form" in html
        assert "spv-interface.js" in html
        assert "Chart.js" not in html  # SPV n'utilise pas Chart.js
    
    def test_spv_api_integration(self):
        """Test intégration avec l'API SPV"""
        # Test endpoint simulate
        simulation_data = {
            "duration": 12,
            "budget": 50000,
            "risk_level": "medium"
        }
        
        response = self.client.post("/api/simulate", json=simulation_data)
        assert response.status_code == 200
        
        result = response.json()
        assert "simulation_id" in result
        assert "total_cost" in result
        assert "confidence_score" in result
        assert "cost_breakdown" in result


class TestMAPAQIntegration:
    """Tests d'intégration pour l'interface MAPAQ"""
    
    def setup_method(self):
        """Configuration pour chaque test"""
        self.mapaq_interface = MAPAQInterface()
        self.client = TestClient(app)
    
    def test_mapaq_form_creation(self):
        """Test création du formulaire MAPAQ"""
        form, project_dropdown, region_dropdown = self.mapaq_interface.create_prediction_form()
        
        assert form is not None
        assert form.component_id == "mapaq-prediction-form"
        assert form.title == "Prédiction de Risques MAPAQ"
        assert form.method == "POST"
        assert form.action == "/api/predict"
        
        # Vérifier les groupes de champs
        assert len(form.groups) == 3  # Historical, Context, Environmental
        
        # Vérifier les dropdowns
        assert project_dropdown is not None
        assert len(project_dropdown.options) == 5  # Types de projets
        assert region_dropdown is not None
        assert len(region_dropdown.options) == 6  # Régions
    
    def test_mapaq_form_validation(self):
        """Test validation des données du formulaire MAPAQ"""
        # Données valides
        valid_data = {
            'mapaq-incidents': '3',
            'mapaq-experience': '5.5',
            'mapaq-complexity': '7',
            'mapaq-budget': '100000',
            'mapaq-project-type': 'software',
            'mapaq-region': 'europe'
        }
        
        request = self.mapaq_interface.get_form_data_as_prediction_request(valid_data)
        assert request.historical_incidents == 3
        assert request.team_experience == 5.5
        assert request.project_complexity == 7
        assert request.budget == 100000.0
        assert request.project_type == 'software'
        assert request.geographical_region == 'europe'
    
    def test_mapaq_prediction_display(self):
        """Test affichage des prédictions MAPAQ"""
        mock_results = {
            'prediction_id': 'test_pred_001',
            'risk_score': 0.68,
            'risk_level': 'medium',
            'confidence_interval': {
                'confidence': 0.82,
                'margin': 0.12,
                'lower_bound': 0.56,
                'upper_bound': 0.80
            },
            'risk_factors': {
                'historical': 0.45,
                'project_type': 0.72,
                'geographical': 0.35,
                'operational': 0.68,
                'temporal': 0.58
            },
            'recommendations': [
                "Renforcer l'équipe avec des experts senior",
                "Mettre en place un suivi hebdomadaire"
            ]
        }
        
        container, prediction_grid, factors_card, recommendations_card = self.mapaq_interface.create_prediction_display(mock_results)
        
        assert container is not None
        assert prediction_grid is not None
        assert factors_card is not None
        assert recommendations_card is not None
        
        # Vérifier le contenu
        assert factors_card.title == "Analyse des Facteurs de Risque"
        assert recommendations_card.title == "Recommandations Personnalisées"
    
    def test_mapaq_html_generation(self):
        """Test génération HTML complète"""
        html = self.mapaq_interface.generate_html_page()
        
        assert html is not None
        assert len(html) > 1000
        assert "Prédiction MAPAQ - Track-C Integration" in html
        assert "mapaq-prediction-form" in html
        assert "mapaq-interface.js" in html
    
    def test_mapaq_api_integration(self):
        """Test intégration avec l'API MAPAQ"""
        # Test endpoint predict
        prediction_data = {
            "historical_incidents": 3,
            "team_experience": 5.5,
            "project_complexity": 7,
            "budget": 100000,
            "project_type": "software",
            "geographical_region": "europe"
        }
        
        response = self.client.post("/api/predict", json=prediction_data)
        assert response.status_code == 200
        
        result = response.json()
        assert "prediction_id" in result
        assert "risk_score" in result
        assert "risk_level" in result
        assert "risk_factors" in result


class TestDashboardIntegration:
    """Tests d'intégration pour le tableau de bord"""
    
    def setup_method(self):
        """Configuration pour chaque test"""
        self.dashboard = Dashboard()
    
    def test_dashboard_overview_cards(self):
        """Test création des cartes de vue d'ensemble"""
        overview_grid = self.dashboard.create_overview_cards()
        
        assert overview_grid is not None
        assert overview_grid.component_id == "dashboard-overview"
        assert overview_grid.columns == 4
        assert len(overview_grid.items) == 4  # 4 cartes statistiques
    
    def test_dashboard_activity_table(self):
        """Test création du tableau d'activité"""
        table = self.dashboard.create_recent_activity_table()
        
        assert table is not None
        assert table.component_id == "dashboard-recent-table"
        assert table.title == "Activité Récente"
        assert table.searchable == True
        assert table.paginated == True
        assert len(table.actions) == 3  # Voir, Dupliquer, Exporter
    
    def test_dashboard_charts_section(self):
        """Test création de la section graphiques"""
        charts_container, charts_grid = self.dashboard.create_charts_section()
        
        assert charts_container is not None
        assert charts_grid is not None
        assert charts_grid.columns == 2
        assert len(charts_grid.items) == 2  # 2 graphiques
    
    def test_dashboard_html_generation(self):
        """Test génération HTML complète du tableau de bord"""
        html = self.dashboard.generate_html_page()
        
        assert html is not None
        assert len(html) > 2000  # HTML très substantiel
        assert "Tableau de Bord - Track-C Integration" in html
        assert "dashboard.js" in html
        assert "Chart.js" in html  # Dashboard utilise Chart.js
        assert "costTrendChart" in html
        assert "riskDistributionChart" in html
    
    def test_dashboard_alerts_section(self):
        """Test création de la section alertes"""
        alerts_container, alerts = self.dashboard.create_alerts_section()
        
        assert alerts_container is not None
        assert len(alerts) == 3  # 3 alertes par défaut
        
        # Vérifier les types d'alertes
        alert_types = [alert.alert_type for alert in alerts]
        assert "success" in alert_types
        assert "info" in alert_types
        assert "warning" in alert_types


class TestWebComponentsIntegration:
    """Tests d'intégration pour les composants web"""
    
    def setup_method(self):
        """Configuration pour chaque test"""
        self.renderer = WebComponentRenderer()
    
    def test_web_component_renderer(self):
        """Test du renderer de composants web"""
        from shared.components.buttons import Button
        
        button = Button("Test Button", variant="primary")
        
        # Test rendu simple
        html = self.renderer.render_with_js(button)
        assert html is not None
        assert "Test Button" in html
        
        # Test rendu avec config JS
        js_config = {"onClick": "handleClick", "disabled": False}
        html_with_js = self.renderer.render_with_js(button, js_config)
        assert html_with_js is not None
        assert "handleClick" in html_with_js
        assert "<script>" in html_with_js
    
    def test_interactive_form_creation(self):
        """Test création de formulaire interactif"""
        from shared.components.forms import ValidationForm
        
        form = ValidationForm(title="Test Form")
        validation_rules = {
            "email": {"required": True, "type": "email"},
            "password": {"required": True, "minLength": 8}
        }
        
        html = self.renderer.create_interactive_form(form, validation_rules)
        assert html is not None
        assert "Test Form" in html
        assert "validation" in html
        assert "handleFormSubmit" in html
    
    def test_data_table_creation(self):
        """Test création de tableau de données"""
        from shared.components.tables import DataTable
        
        data = [{"id": 1, "name": "Test"}]
        columns = [{"key": "id", "label": "ID"}, {"key": "name", "label": "Name"}]
        table = DataTable(data=data, columns=columns)
        
        ajax_config = {"url": "/api/data", "method": "GET"}
        html = self.renderer.create_data_table(table, ajax_config)
        assert html is not None
        assert "ajax" in html
        assert "/api/data" in html
    
    def test_chart_container_creation(self):
        """Test création de conteneur de graphique"""
        html = self.renderer.create_chart_container("test-chart", "line", "/api/chart-data")
        
        assert html is not None
        assert "test-chart" in html
        assert "canvas" in html
        assert "Chart.js" not in html  # Pas de script Chart.js inclus directement
        assert "initializeChart" in html


class TestEndToEndIntegration:
    """Tests d'intégration end-to-end complets"""
    
    def setup_method(self):
        """Configuration pour les tests E2E"""
        self.client = TestClient(app)
        self.spv_interface = SPVInterface()
        self.mapaq_interface = MAPAQInterface()
        self.dashboard = Dashboard()
    
    def test_complete_spv_workflow(self):
        """Test workflow complet SPV: Form -> API -> Results"""
        # 1. Créer le formulaire
        form, risk_dropdown = self.spv_interface.create_simulation_form()
        assert form is not None
        
        # 2. Simuler soumission de données
        form_data = {
            'spv-duration': '12',
            'spv-budget': '50000',
            'spv-risk-level': 'medium'
        }
        
        # 3. Convertir en requête API
        api_request = self.spv_interface.get_form_data_as_simulation_request(form_data)
        
        # 4. Appeler l'API
        response = self.client.post("/api/simulate", json={
            "duration": api_request.duration,
            "budget": api_request.budget,
            "risk_level": api_request.risk_level.value
        })
        
        assert response.status_code == 200
        results = response.json()
        
        # 5. Afficher les résultats
        container, stats_grid, breakdown_card, recommendations_card = self.spv_interface.create_results_display(results)
        assert container is not None
        assert "total_cost" in str(breakdown_card.render())
    
    def test_complete_mapaq_workflow(self):
        """Test workflow complet MAPAQ: Form -> API -> Results"""
        # 1. Créer le formulaire
        form, project_dropdown, region_dropdown = self.mapaq_interface.create_prediction_form()
        assert form is not None
        
        # 2. Simuler soumission de données
        form_data = {
            'mapaq-incidents': '3',
            'mapaq-experience': '5.5',
            'mapaq-complexity': '7',
            'mapaq-budget': '100000',
            'mapaq-project-type': 'software',
            'mapaq-region': 'europe'
        }
        
        # 3. Convertir en requête API
        api_request = self.mapaq_interface.get_form_data_as_prediction_request(form_data)
        
        # 4. Appeler l'API
        response = self.client.post("/api/predict", json={
            "historical_incidents": api_request.historical_incidents,
            "team_experience": api_request.team_experience,
            "project_complexity": api_request.project_complexity,
            "budget": api_request.budget,
            "project_type": api_request.project_type,
            "geographical_region": api_request.geographical_region
        })
        
        assert response.status_code == 200
        results = response.json()
        
        # 5. Afficher les résultats
        container, prediction_grid, factors_card, recommendations_card = self.mapaq_interface.create_prediction_display(results)
        assert container is not None
        assert "risk_score" in str(factors_card.render())
    
    def test_cross_interface_integration(self):
        """Test intégration croisée entre interfaces"""
        # Test que les interfaces peuvent coexister
        spv_html = self.spv_interface.generate_html_page()
        mapaq_html = self.mapaq_interface.generate_html_page()
        dashboard_html = self.dashboard.generate_html_page()
        
        # Vérifier que chaque interface a son propre namespace
        assert "spv-interface.js" in spv_html
        assert "mapaq-interface.js" in mapaq_html
        assert "dashboard.js" in dashboard_html
        
        # Vérifier les liens de navigation
        assert "/simulate" in dashboard_html
        assert "/predict" in dashboard_html
        assert "/dashboard" in spv_html
        assert "/dashboard" in mapaq_html


if __name__ == "__main__":
    # Exécution des tests
    pytest.main([__file__, "-v", "--tb=short"])
