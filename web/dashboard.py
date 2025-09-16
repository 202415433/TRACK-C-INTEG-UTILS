# ===========================================
# File: web/dashboard.py
# Purpose: Tableau de bord principal Track-C
# ===========================================

import sys
sys.path.append('.')

from typing import Dict, Any, Optional, List
from shared.components import *
from shared.styles import default_theme
import json
from datetime import datetime, timedelta


class Dashboard:
    """
    Tableau de bord principal Track-C Integration
    
    Features:
    - Vue d'ensemble des simulations et prédictions
    - Statistiques globales
    - Historique des analyses
    - Comparaisons et tendances
    """
    
    def __init__(self, theme=None):
        self.theme = theme or default_theme
        self.recent_simulations = []
        self.recent_predictions = []
        
    def create_overview_cards(self) -> Grid:
        """Crée les cartes de vue d'ensemble"""
        
        overview_grid = Grid(
            columns=4,
            gap="normal",
            component_id="dashboard-overview"
        )
        
        # Total simulations
        simulations_card = StatCard(
            title="Simulations SPV",
            stat_value="24",
            stat_label="Ce mois",
            stat_change="+12%",
            stat_trend="up",
            icon="calculator",
            component_id="dash-simulations"
        )
        
        # Total prédictions
        predictions_card = StatCard(
            title="Prédictions MAPAQ",
            stat_value="18",
            stat_label="Ce mois",
            stat_change="+8%",
            stat_trend="up",
            icon="chart-line",
            component_id="dash-predictions"
        )
        
        # Coût moyen
        avg_cost_card = StatCard(
            title="Coût Moyen",
            stat_value="€67.2K",
            stat_label="Simulations SPV",
            stat_change="-3%",
            stat_trend="down",
            icon="euro-sign",
            component_id="dash-avg-cost"
        )
        
        # Risque moyen
        avg_risk_card = StatCard(
            title="Risque Moyen",
            stat_value="Medium",
            stat_label="Prédictions MAPAQ",
            stat_change="Stable",
            stat_trend="neutral",
            icon="shield-alt",
            component_id="dash-avg-risk"
        )
        
        overview_grid.add_item(simulations_card.render(), col_span=1)
        overview_grid.add_item(predictions_card.render(), col_span=1)
        overview_grid.add_item(avg_cost_card.render(), col_span=1)
        overview_grid.add_item(avg_risk_card.render(), col_span=1)
        
        return overview_grid
    
    def create_recent_activity_table(self) -> DataTable:
        """Crée le tableau d'activité récente"""
        
        # Données d'exemple pour les statistiques (contexte Montréal, Canada)
        stats_data = [
            {
                "title": "Simulations SPV",
                "value": "24",
                "subtitle": "Ce mois",
                "trend": "+12%",
                "trend_positive": True,
                "icon": "calculator"
            },
            {
                "title": "Prédictions MAPAQ",
                "value": "18",
                "subtitle": "Ce mois", 
                "trend": "+8%",
                "trend_positive": True,
                "icon": "target"
            },
            {
                "title": "Coût Moyen",
                "value": "52,3K$ CAD",
                "subtitle": "Simulations SPV",
                "trend": "-3%",
                "trend_positive": False,
                "icon": "dollar-sign"
            },
            {
                "title": "Risque Moyen",
                "value": "Moyen",
                "subtitle": "Prédictions MAPAQ",
                "trend": "Stable",
                "trend_positive": True,
                "icon": "shield"
            }
        ]
        
        # Données d'exemple
        recent_data = [
            {
                'id': 'sim_001',
                'type': 'SPV',
                'date': '2024-01-15 14:30',
                'budget': '55 000$ CAD',
                'result': 'Coût: 64 420$ CAD',
                'status': 'Terminé'
            },
            {
                'id': 'pred_002',
                'type': 'MAPAQ',
                'date': '2024-01-15 11:20',
                'budget': '37 000$ CAD',
                'result': 'Risque: Moyen (68%)',
                'status': 'Terminé'
            },
            {
                'id': 'sim_003',
                'type': 'SPV',
                'date': '2024-01-14 16:45',
                'budget': '74 000$ CAD',
                'result': 'Coût: 88 485$ CAD',
                'status': 'Terminé'
            },
            {
                'id': 'pred_004',
                'type': 'MAPAQ',
                'date': '2024-01-14 09:15',
                'budget': '31 000$ CAD',
                'result': 'Risque: Élevé (82%)',
                'status': 'Terminé'
            },
            {
                'id': 'sim_005',
                'type': 'SPV',
                'date': '2024-01-13 13:10',
                'budget': '43 000$ CAD',
                'result': 'Coût: 50 825$ CAD',
                'status': 'En cours'
            }
        ]
        
        columns = [
            {'key': 'id', 'label': 'ID', 'sortable': True},
            {'key': 'type', 'label': 'Type', 'sortable': True},
            {'key': 'date', 'label': 'Date', 'sortable': True},
            {'key': 'budget', 'label': 'Budget', 'sortable': True},
            {'key': 'result', 'label': 'Résultat', 'sortable': False},
            {'key': 'status', 'label': 'Statut', 'sortable': True}
        ]
        
        table = DataTable(
            data=recent_data,
            columns=columns,
            title="Activité Récente",
            searchable=True,
            paginated=True,
            page_size=10,
            selectable=True,
            component_id="dashboard-recent-table"
        )
        
        # Actions du tableau (commentées temporairement)
        # table.add_action("Voir Détails", "viewDetails", "eye")
        # table.add_action("Dupliquer", "duplicate", "copy")
        # table.add_action("Exporter", "export", "download")
        
        return table
    
    def create_charts_section(self) -> Container:
        """Crée la section des graphiques"""
        
        charts_container = Container(
            max_width="100%",
            component_id="dashboard-charts"
        )
        
        # Grille pour les graphiques
        charts_grid = Grid(
            columns=2,
            gap="large",
            component_id="charts-grid"
        )
        
        # Graphique évolution des coûts
        cost_chart_card = Card(
            title="Évolution des Coûts SPV",
            subtitle="Tendance sur les 6 derniers mois",
            component_id="cost-chart-card"
        )
        
        cost_chart_content = """
        <div class="tc-chart-container">
            <canvas id="costTrendChart" width="400" height="200"></canvas>
            <div class="tc-chart-legend">
                <div class="tc-legend-item">
                    <span class="tc-legend-color" style="background: #2563eb;"></span>
                    <span>Coût Moyen</span>
                </div>
                <div class="tc-legend-item">
                    <span class="tc-legend-color" style="background: #10b981;"></span>
                    <span>Budget Moyen</span>
                </div>
            </div>
        </div>
        """
        cost_chart_card.set_content(cost_chart_content)
        
        # Graphique distribution des risques
        risk_chart_card = Card(
            title="Distribution des Risques MAPAQ",
            subtitle="Répartition par niveau de risque",
            component_id="risk-chart-card"
        )
        
        risk_chart_content = """
        <div class="tc-chart-container">
            <canvas id="riskDistributionChart" width="400" height="200"></canvas>
            <div class="tc-chart-stats">
                <div class="tc-stat-item tc-stat-low">
                    <span class="tc-stat-label">Faible</span>
                    <span class="tc-stat-value">25%</span>
                </div>
                <div class="tc-stat-item tc-stat-medium">
                    <span class="tc-stat-label">Moyen</span>
                    <span class="tc-stat-value">45%</span>
                </div>
                <div class="tc-stat-item tc-stat-high">
                    <span class="tc-stat-label">Élevé</span>
                    <span class="tc-stat-value">30%</span>
                </div>
            </div>
        </div>
        """
        risk_chart_card.set_content(risk_chart_content)
        
        charts_grid.add_item(cost_chart_card.render(), col_span=1)
        charts_grid.add_item(risk_chart_card.render(), col_span=1)
        
        return charts_container, charts_grid
    
    def create_quick_actions(self) -> ButtonGroup:
        """Crée les actions rapides du tableau de bord"""
        
        actions_group = ButtonGroup(
            orientation="horizontal",
            spacing="normal",
            component_id="dashboard-actions"
        )
        
        # Nouvelle simulation
        new_sim_btn = Button(
            text="Nouvelle Simulation SPV",
            variant="primary",
            icon="calculator",
            onclick="window.location.href='/simulate'",
            component_id="dash-new-sim"
        )
        
        # Nouvelle prédiction
        new_pred_btn = Button(
            text="Nouvelle Prédiction MAPAQ",
            variant="primary",
            icon="chart-line",
            onclick="window.location.href='/predict'",
            component_id="dash-new-pred"
        )
        
        # Export global
        export_btn = Button(
            text="Exporter Données",
            variant="secondary",
            icon="download",
            onclick="exportDashboardData()",
            component_id="dash-export"
        )
        
        # Paramètres
        settings_btn = Button(
            text="Paramètres",
            variant="ghost",
            icon="cog",
            onclick="openDashboardSettings()",
            component_id="dash-settings"
        )
        
        actions_group.add_button(new_sim_btn)
        actions_group.add_button(new_pred_btn)
        actions_group.add_button(export_btn)
        actions_group.add_button(settings_btn)
        
        return actions_group
    
    def create_alerts_section(self) -> Container:
        """Crée la section des alertes et notifications"""
        
        alerts_container = Container(
            max_width="100%",
            component_id="dashboard-alerts"
        )
        
        # Alerte système
        system_alert = Alert(
            message="Système opérationnel - Tous les services fonctionnent normalement",
            alert_type="success",
            dismissible=True,
            icon="check-circle",
            component_id="system-status-alert"
        )
        
        # Alerte maintenance
        maintenance_alert = Alert(
            message="Maintenance programmée le 20/01/2024 de 02h00 à 04h00 UTC",
            alert_type="info",
            dismissible=True,
            icon="info-circle",
            component_id="maintenance-alert"
        )
        
        # Alerte performance
        performance_alert = Alert(
            message="Pic d'utilisation détecté - Temps de réponse légèrement augmenté",
            alert_type="warning",
            dismissible=True,
            icon="exclamation-triangle",
            component_id="performance-alert"
        )
        
        return alerts_container, [system_alert, maintenance_alert, performance_alert]
    
    def generate_html_page(self) -> str:
        """Génère la page HTML complète du tableau de bord"""
        
        overview_grid = self.create_overview_cards()
        recent_table = self.create_recent_activity_table()
        charts_container, charts_grid = self.create_charts_section()
        quick_actions = self.create_quick_actions()
        alerts_container, alerts = self.create_alerts_section()
        
        html_content = f"""
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Tableau de Bord - Track-C Integration</title>
    <link rel="stylesheet" href="/static/styles/main.css">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body>
    <!-- En-tête -->
    <header class="tc-header tc-header-sticky">
        <div class="tc-header-container">
            <div class="tc-header-brand">
                <h1 class="tc-header-title">Track-C Integration</h1>
                <span class="tc-header-subtitle">Tableau de Bord</span>
            </div>
            <nav class="tc-header-nav">
                <a href="/simulate" class="tc-nav-link">Simulation SPV</a>
                <a href="/predict" class="tc-nav-link">Prédiction MAPAQ</a>
                <a href="/dashboard" class="tc-nav-link tc-nav-active">Tableau de Bord</a>
            </nav>
            <div class="tc-header-actions">
                <button class="tc-btn tc-btn-ghost tc-btn-sm" onclick="toggleTheme()">
                    <i class="fas fa-moon"></i>
                </button>
                <button class="tc-btn tc-btn-ghost tc-btn-sm" onclick="refreshDashboard()">
                    <i class="fas fa-sync-alt"></i>
                </button>
            </div>
        </div>
    </header>

    <!-- Contenu principal -->
    <main class="tc-main">
        <div class="tc-container">
            
            <!-- Section alertes -->
            <section class="tc-section tc-section-spacing-small">
                <div class="tc-alerts-container">
                    {alerts[0].render()}
                    {alerts[1].render()}
                    {alerts[2].render()}
                </div>
            </section>
            
            <!-- Section vue d'ensemble -->
            <section class="tc-section tc-section-spacing-normal">
                <div class="tc-section-header">
                    <h2 class="tc-section-title">Vue d'Ensemble</h2>
                    <p class="tc-section-subtitle">Statistiques globales et tendances</p>
                </div>
                
                <div class="tc-overview-stats">
                    {overview_grid.render()}
                </div>
            </section>
            
            <!-- Section actions rapides -->
            <section class="tc-section tc-section-spacing-small">
                <div class="tc-quick-actions">
                    {quick_actions.render()}
                </div>
            </section>
            
            <!-- Section graphiques -->
            <section class="tc-section tc-section-spacing-normal">
                <div class="tc-section-header">
                    <h2 class="tc-section-title">Analyses et Tendances</h2>
                    <p class="tc-section-subtitle">Évolution des métriques clés</p>
                </div>
                
                <div class="tc-charts-section">
                    {charts_grid.render()}
                </div>
            </section>
            
            <!-- Section activité récente -->
            <section class="tc-section tc-section-spacing-normal">
                <div class="tc-section-header">
                    <h2 class="tc-section-title">Activité Récente</h2>
                    <p class="tc-section-subtitle">Dernières simulations et prédictions</p>
                </div>
                
                <div class="tc-recent-activity">
                    {recent_table.render()}
                </div>
            </section>

        </div>
    </main>

    <!-- Scripts JavaScript -->
    <script src="/static/js/dashboard.js"></script>
    <script>
        // Configuration globale
        window.TrackC = {{
            apiBaseUrl: '/api',
            currentTheme: 'light',
            refreshInterval: 30000 // 30 secondes
        }};
        
        // Initialisation du tableau de bord
        document.addEventListener('DOMContentLoaded', function() {{
            initializeDashboard();
            initializeCharts();
            startAutoRefresh();
        }});
        
        // Données pour les graphiques
        window.chartData = {{
            costTrend: {{
                labels: ['Août', 'Sept', 'Oct', 'Nov', 'Déc', 'Jan'],
                datasets: [{{
                    label: 'Coût Moyen',
                    data: [45000, 52000, 48000, 61000, 58000, 67200],
                    borderColor: '#2563eb',
                    backgroundColor: 'rgba(37, 99, 235, 0.1)',
                    tension: 0.4
                }}, {{
                    label: 'Budget Moyen',
                    data: [50000, 55000, 52000, 65000, 62000, 70000],
                    borderColor: '#10b981',
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    tension: 0.4
                }}]
            }},
            riskDistribution: {{
                labels: ['Faible', 'Moyen', 'Élevé'],
                datasets: [{{
                    data: [25, 45, 30],
                    backgroundColor: ['#10b981', '#f59e0b', '#ef4444'],
                    borderWidth: 0
                }}]
            }}
        }};
    </script>
</body>
</html>
        """
        
        return html_content
