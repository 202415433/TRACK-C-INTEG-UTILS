"""
Tableau de bord analytique avancé pour Track-C Integration
Graphiques avancés, métriques détaillées et analyses comparatives
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import random

from shared.components.base import BaseComponent
from shared.components.layout import Container, Grid, Section
from shared.components.cards import Card, StatCard
from shared.components.buttons import Button
from shared.components.forms import FormField, Dropdown


@dataclass
class MetricData:
    """Structure pour les données de métriques"""
    name: str
    value: float
    previous_value: float
    unit: str
    format_type: str = "number"  # number, currency, percentage
    
    @property
    def change_percent(self) -> float:
        if self.previous_value == 0:
            return 0
        return ((self.value - self.previous_value) / self.previous_value) * 100
    
    @property
    def is_positive_trend(self) -> bool:
        return self.change_percent >= 0


@dataclass
class ChartData:
    """Structure pour les données de graphiques"""
    chart_type: str  # line, bar, pie, doughnut, radar
    title: str
    labels: List[str]
    datasets: List[Dict[str, Any]]
    options: Dict[str, Any]


class AdvancedMetricsEngine:
    """Moteur de calcul des métriques avancées"""
    
    def __init__(self):
        self.base_date = datetime.now()
    
    def generate_time_series_data(self, days: int = 30) -> List[Dict[str, Any]]:
        """Génère des données de série temporelle"""
        data = []
        for i in range(days):
            date = self.base_date - timedelta(days=days-i-1)
            
            # Simulation de données réalistes avec tendances
            base_simulations = 15 + (i * 0.3) + random.uniform(-3, 5)
            base_predictions = 12 + (i * 0.2) + random.uniform(-2, 4)
            base_cost = 45000 + (i * 200) + random.uniform(-5000, 8000)
            
            data.append({
                'date': date.strftime('%Y-%m-%d'),
                'simulations_spv': max(0, int(base_simulations)),
                'predictions_mapaq': max(0, int(base_predictions)),
                'avg_cost_cad': max(20000, base_cost),
                'success_rate': min(100, 85 + random.uniform(-10, 15)),
                'user_satisfaction': min(10, 7.5 + random.uniform(-1, 2.5))
            })
        
        return data
    
    def calculate_kpis(self, data: List[Dict[str, Any]]) -> List[MetricData]:
        """Calcule les KPIs principaux"""
        if not data:
            return []
        
        current = data[-1]
        previous = data[-8] if len(data) >= 8 else data[0]  # Semaine précédente
        
        return [
            MetricData(
                name="Simulations Totales",
                value=sum(d['simulations_spv'] for d in data[-7:]),
                previous_value=sum(d['simulations_spv'] for d in data[-14:-7]) if len(data) >= 14 else 0,
                unit="simulations",
                format_type="number"
            ),
            MetricData(
                name="Prédictions Totales",
                value=sum(d['predictions_mapaq'] for d in data[-7:]),
                previous_value=sum(d['predictions_mapaq'] for d in data[-14:-7]) if len(data) >= 14 else 0,
                unit="prédictions",
                format_type="number"
            ),
            MetricData(
                name="Coût Moyen",
                value=sum(d['avg_cost_cad'] for d in data[-7:]) / 7,
                previous_value=sum(d['avg_cost_cad'] for d in data[-14:-7]) / 7 if len(data) >= 14 else 0,
                unit="$ CAD",
                format_type="currency"
            ),
            MetricData(
                name="Taux de Succès",
                value=sum(d['success_rate'] for d in data[-7:]) / 7,
                previous_value=sum(d['success_rate'] for d in data[-14:-7]) / 7 if len(data) >= 14 else 0,
                unit="%",
                format_type="percentage"
            ),
            MetricData(
                name="Satisfaction Utilisateur",
                value=sum(d['user_satisfaction'] for d in data[-7:]) / 7,
                previous_value=sum(d['user_satisfaction'] for d in data[-14:-7]) / 7 if len(data) >= 14 else 0,
                unit="/10",
                format_type="number"
            )
        ]
    
    def generate_comparative_analysis(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Génère une analyse comparative"""
        if len(data) < 14:
            return {}
        
        current_week = data[-7:]
        previous_week = data[-14:-7]
        
        return {
            'period_comparison': {
                'current_period': 'Semaine Actuelle',
                'previous_period': 'Semaine Précédente',
                'metrics': {
                    'simulations': {
                        'current': sum(d['simulations_spv'] for d in current_week),
                        'previous': sum(d['simulations_spv'] for d in previous_week),
                        'change': 'increase' if sum(d['simulations_spv'] for d in current_week) > sum(d['simulations_spv'] for d in previous_week) else 'decrease'
                    },
                    'predictions': {
                        'current': sum(d['predictions_mapaq'] for d in current_week),
                        'previous': sum(d['predictions_mapaq'] for d in previous_week),
                        'change': 'increase' if sum(d['predictions_mapaq'] for d in current_week) > sum(d['predictions_mapaq'] for d in previous_week) else 'decrease'
                    }
                }
            },
            'trends': {
                'simulations_trend': 'upward' if data[-1]['simulations_spv'] > data[-7]['simulations_spv'] else 'downward',
                'cost_trend': 'upward' if data[-1]['avg_cost_cad'] > data[-7]['avg_cost_cad'] else 'downward',
                'satisfaction_trend': 'upward' if data[-1]['user_satisfaction'] > data[-7]['user_satisfaction'] else 'downward'
            }
        }


class AdvancedChartsGenerator:
    """Générateur de graphiques avancés"""
    
    def __init__(self):
        self.colors = {
            'primary': '#3b82f6',
            'secondary': '#64748b', 
            'success': '#10b981',
            'warning': '#f59e0b',
            'error': '#ef4444',
            'info': '#06b6d4'
        }
    
    def create_performance_trend_chart(self, data: List[Dict[str, Any]]) -> ChartData:
        """Crée un graphique de tendance des performances"""
        labels = [d['date'] for d in data[-14:]]  # 2 dernières semaines
        
        return ChartData(
            chart_type='line',
            title='Tendance des Performances (14 derniers jours)',
            labels=labels,
            datasets=[
                {
                    'label': 'Simulations SPV',
                    'data': [d['simulations_spv'] for d in data[-14:]],
                    'borderColor': self.colors['primary'],
                    'backgroundColor': f"{self.colors['primary']}20",
                    'tension': 0.4,
                    'fill': True
                },
                {
                    'label': 'Prédictions MAPAQ',
                    'data': [d['predictions_mapaq'] for d in data[-14:]],
                    'borderColor': self.colors['success'],
                    'backgroundColor': f"{self.colors['success']}20",
                    'tension': 0.4,
                    'fill': True
                }
            ],
            options={
                'responsive': True,
                'plugins': {
                    'legend': {'position': 'top'},
                    'title': {'display': True, 'text': 'Évolution Quotidienne'}
                },
                'scales': {
                    'y': {'beginAtZero': True, 'title': {'display': True, 'text': 'Nombre d\'opérations'}}
                }
            }
        )
    
    def create_cost_distribution_chart(self, data: List[Dict[str, Any]]) -> ChartData:
        """Crée un graphique de distribution des coûts"""
        # Simulation de distribution des coûts par catégorie
        categories = ['Personnel', 'Équipement', 'Infrastructure', 'Opérations', 'Contingence']
        values = [35, 25, 20, 15, 5]  # Pourcentages
        
        return ChartData(
            chart_type='doughnut',
            title='Distribution des Coûts par Catégorie',
            labels=categories,
            datasets=[{
                'data': values,
                'backgroundColor': [
                    self.colors['primary'],
                    self.colors['success'],
                    self.colors['warning'],
                    self.colors['info'],
                    self.colors['error']
                ],
                'borderWidth': 2,
                'borderColor': '#ffffff'
            }],
            options={
                'responsive': True,
                'plugins': {
                    'legend': {'position': 'right'},
                    'title': {'display': True, 'text': 'Répartition Moyenne des Coûts'}
                }
            }
        )
    
    def create_satisfaction_radar_chart(self, data: List[Dict[str, Any]]) -> ChartData:
        """Crée un graphique radar de satisfaction"""
        metrics = ['Performance', 'Facilité d\'usage', 'Précision', 'Rapidité', 'Support']
        current_scores = [8.5, 9.2, 8.8, 9.0, 8.3]
        target_scores = [9.0, 9.5, 9.2, 9.3, 9.0]
        
        return ChartData(
            chart_type='radar',
            title='Analyse de Satisfaction Utilisateur',
            labels=metrics,
            datasets=[
                {
                    'label': 'Score Actuel',
                    'data': current_scores,
                    'borderColor': self.colors['primary'],
                    'backgroundColor': f"{self.colors['primary']}30",
                    'pointBackgroundColor': self.colors['primary']
                },
                {
                    'label': 'Objectif',
                    'data': target_scores,
                    'borderColor': self.colors['success'],
                    'backgroundColor': f"{self.colors['success']}20",
                    'pointBackgroundColor': self.colors['success']
                }
            ],
            options={
                'responsive': True,
                'plugins': {
                    'legend': {'position': 'top'}
                },
                'scales': {
                    'r': {
                        'min': 0,
                        'max': 10,
                        'ticks': {'stepSize': 2}
                    }
                }
            }
        )
    
    def create_comparative_bar_chart(self, analysis: Dict[str, Any]) -> ChartData:
        """Crée un graphique de barres comparatif"""
        if not analysis or 'period_comparison' not in analysis:
            return ChartData('bar', 'Données insuffisantes', [], [], {})
        
        comparison = analysis['period_comparison']
        metrics = comparison['metrics']
        
        return ChartData(
            chart_type='bar',
            title='Comparaison Hebdomadaire',
            labels=['Simulations SPV', 'Prédictions MAPAQ'],
            datasets=[
                {
                    'label': comparison['previous_period'],
                    'data': [
                        metrics['simulations']['previous'],
                        metrics['predictions']['previous']
                    ],
                    'backgroundColor': self.colors['secondary']
                },
                {
                    'label': comparison['current_period'],
                    'data': [
                        metrics['simulations']['current'],
                        metrics['predictions']['current']
                    ],
                    'backgroundColor': self.colors['primary']
                }
            ],
            options={
                'responsive': True,
                'plugins': {
                    'legend': {'position': 'top'},
                    'title': {'display': True, 'text': 'Performance Comparative'}
                },
                'scales': {
                    'y': {'beginAtZero': True, 'title': {'display': True, 'text': 'Nombre d\'opérations'}}
                }
            }
        )


class AdvancedDashboard(BaseComponent):
    """Tableau de bord analytique avancé"""
    
    def __init__(self):
        super().__init__("advanced-dashboard")
        self.metrics_engine = AdvancedMetricsEngine()
        self.charts_generator = AdvancedChartsGenerator()
        self.time_series_data = self.metrics_engine.generate_time_series_data(30)
        self.kpis = self.metrics_engine.calculate_kpis(self.time_series_data)
        self.comparative_analysis = self.metrics_engine.generate_comparative_analysis(self.time_series_data)
    
    def create_kpi_section(self) -> Container:
        """Crée la section des KPIs avancés"""
        kpi_container = Container(
            max_width="100%",
            component_id="advanced-kpis"
        )
        
        kpi_grid = Grid(
            columns=5,
            gap="normal",
            component_id="kpi-grid"
        )
        
        for kpi in self.kpis:
            # Formatage de la valeur selon le type
            if kpi.format_type == "currency":
                formatted_value = f"{kpi.value:,.0f} {kpi.unit}"
            elif kpi.format_type == "percentage":
                formatted_value = f"{kpi.value:.1f}{kpi.unit}"
            else:
                formatted_value = f"{kpi.value:.1f} {kpi.unit}"
            
            # Calcul du changement
            change_text = f"{kpi.change_percent:+.1f}%"
            trend = "up" if kpi.is_positive_trend else "down"
            
            kpi_card = StatCard(
                title=kpi.name,
                stat_value=formatted_value,
                stat_label="7 derniers jours",
                stat_change=change_text,
                stat_trend=trend,
                icon="trending-up" if kpi.is_positive_trend else "trending-down",
                component_id=f"kpi-{kpi.name.lower().replace(' ', '-')}"
            )
            
            kpi_grid.add_item(kpi_card.render())
        
        kpi_container.add_item(kpi_grid.render())
        return kpi_container
    
    def create_advanced_charts_section(self) -> Container:
        """Crée la section des graphiques avancés"""
        charts_container = Container(
            max_width="100%",
            component_id="advanced-charts"
        )
        
        # Grille pour les graphiques
        charts_grid = Grid(
            columns=2,
            gap="large",
            component_id="charts-grid"
        )
        
        # Graphique de tendance des performances
        performance_chart = self.charts_generator.create_performance_trend_chart(self.time_series_data)
        performance_card = Card(
            title=performance_chart.title,
            subtitle="Évolution quotidienne des opérations",
            component_id="performance-chart-card"
        )
        
        chart_html = f"""
        <div class="tc-chart-container">
            <canvas id="performance-trend-chart" width="400" height="200"></canvas>
        </div>
        <script>
            document.addEventListener('DOMContentLoaded', function() {{
                const ctx = document.getElementById('performance-trend-chart').getContext('2d');
                new Chart(ctx, {json.dumps({
                    'type': performance_chart.chart_type,
                    'data': {
                        'labels': performance_chart.labels,
                        'datasets': performance_chart.datasets
                    },
                    'options': performance_chart.options
                })});
            }});
        </script>
        """
        
        performance_card.set_content(chart_html)
        charts_grid.add_item(performance_card.render())
        
        # Graphique de distribution des coûts
        cost_chart = self.charts_generator.create_cost_distribution_chart(self.time_series_data)
        cost_card = Card(
            title=cost_chart.title,
            subtitle="Analyse des catégories de coûts",
            component_id="cost-distribution-card"
        )
        
        cost_chart_html = f"""
        <div class="tc-chart-container">
            <canvas id="cost-distribution-chart" width="400" height="200"></canvas>
        </div>
        <script>
            document.addEventListener('DOMContentLoaded', function() {{
                const ctx = document.getElementById('cost-distribution-chart').getContext('2d');
                new Chart(ctx, {json.dumps({
                    'type': cost_chart.chart_type,
                    'data': {
                        'labels': cost_chart.labels,
                        'datasets': cost_chart.datasets
                    },
                    'options': cost_chart.options
                })});
            }});
        </script>
        """
        
        cost_card.set_content(cost_chart_html)
        charts_grid.add_item(cost_card.render())
        
        # Graphique radar de satisfaction
        satisfaction_chart = self.charts_generator.create_satisfaction_radar_chart(self.time_series_data)
        satisfaction_card = Card(
            title=satisfaction_chart.title,
            subtitle="Métriques de qualité utilisateur",
            component_id="satisfaction-radar-card"
        )
        
        radar_chart_html = f"""
        <div class="tc-chart-container">
            <canvas id="satisfaction-radar-chart" width="400" height="200"></canvas>
        </div>
        <script>
            document.addEventListener('DOMContentLoaded', function() {{
                const ctx = document.getElementById('satisfaction-radar-chart').getContext('2d');
                new Chart(ctx, {json.dumps({
                    'type': satisfaction_chart.chart_type,
                    'data': {
                        'labels': satisfaction_chart.labels,
                        'datasets': satisfaction_chart.datasets
                    },
                    'options': satisfaction_chart.options
                })});
            }});
        </script>
        """
        
        satisfaction_card.set_content(radar_chart_html)
        charts_grid.add_item(satisfaction_card.render())
        
        # Graphique comparatif
        comparative_chart = self.charts_generator.create_comparative_bar_chart(self.comparative_analysis)
        comparative_card = Card(
            title=comparative_chart.title,
            subtitle="Analyse des tendances hebdomadaires",
            component_id="comparative-chart-card"
        )
        
        comparative_html = f"""
        <div class="tc-chart-container">
            <canvas id="comparative-bar-chart" width="400" height="200"></canvas>
        </div>
        <script>
            document.addEventListener('DOMContentLoaded', function() {{
                const ctx = document.getElementById('comparative-bar-chart').getContext('2d');
                new Chart(ctx, {json.dumps({
                    'type': comparative_chart.chart_type,
                    'data': {
                        'labels': comparative_chart.labels,
                        'datasets': comparative_chart.datasets
                    },
                    'options': comparative_chart.options
                })});
            }});
        </script>
        """
        
        comparative_card.set_content(comparative_html)
        charts_grid.add_item(comparative_card.render())
        
        charts_container.add_item(charts_grid.render())
        return charts_container
    
    def create_insights_section(self) -> Container:
        """Crée la section d'insights et recommandations"""
        insights_container = Container(
            max_width="100%",
            component_id="insights-section"
        )
        
        insights_card = Card(
            title="Insights et Recommandations",
            subtitle="Analyse automatique des tendances",
            component_id="insights-card"
        )
        
        # Génération d'insights basés sur les données
        insights = []
        
        if self.comparative_analysis and 'trends' in self.comparative_analysis:
            trends = self.comparative_analysis['trends']
            
            if trends.get('simulations_trend') == 'upward':
                insights.append("📈 <strong>Tendance positive</strong>: Les simulations SPV sont en hausse cette semaine.")
            
            if trends.get('satisfaction_trend') == 'upward':
                insights.append("😊 <strong>Satisfaction croissante</strong>: Les utilisateurs sont de plus en plus satisfaits.")
            
            if trends.get('cost_trend') == 'upward':
                insights.append("💰 <strong>Attention aux coûts</strong>: Les coûts moyens augmentent, optimisation recommandée.")
        
        # Recommandations basées sur les KPIs
        for kpi in self.kpis:
            if kpi.name == "Taux de Succès" and kpi.value < 90:
                insights.append(f"⚠️ <strong>Amélioration nécessaire</strong>: Le taux de succès ({kpi.value:.1f}%) peut être optimisé.")
            
            if kpi.name == "Satisfaction Utilisateur" and kpi.value > 8.5:
                insights.append(f"🌟 <strong>Excellence</strong>: Satisfaction utilisateur élevée ({kpi.value:.1f}/10).")
        
        insights_html = "<div class='tc-insights-list'>"
        for insight in insights[:5]:  # Limiter à 5 insights
            insights_html += f"<div class='tc-insight-item'>{insight}</div>"
        insights_html += "</div>"
        
        insights_card.set_content(insights_html)
        insights_container.add_item(insights_card.render())
        
        return insights_container
    
    def generate_html_page(self) -> str:
        """Génère la page HTML complète du tableau de bord avancé"""
        
        # Section titre
        title_section = Section(
            title="Tableau de Bord Analytique Avancé",
            subtitle="Métriques détaillées et analyses comparatives",
            component_id="advanced-dashboard-title"
        )
        
        # Sections principales
        kpi_section = self.create_kpi_section()
        charts_section = self.create_advanced_charts_section()
        insights_section = self.create_insights_section()
        
        # Boutons d'action
        actions_container = Container(
            max_width="100%",
            component_id="dashboard-actions"
        )
        
        export_button = Button(
            text="Exporter Rapport PDF",
            button_type="primary",
            icon="download",
            component_id="export-pdf-btn",
            onclick="exportDashboardPDF()"
        )
        
        refresh_button = Button(
            text="Actualiser Données",
            button_type="secondary", 
            icon="refresh-cw",
            component_id="refresh-data-btn",
            onclick="refreshDashboardData()"
        )
        
        actions_html = f"""
        <div class="tc-dashboard-actions">
            {export_button.render()}
            {refresh_button.render()}
        </div>
        """
        
        actions_container.add_item(actions_html)
        
        # JavaScript pour les interactions
        dashboard_js = """
        <script>
        function exportDashboardPDF() {
            // Simulation d'export PDF
            alert('Export PDF en cours de développement...');
        }
        
        function refreshDashboardData() {
            // Actualisation des données
            location.reload();
        }
        
        // Auto-refresh toutes les 5 minutes
        setInterval(function() {
            console.log('Auto-refresh des métriques...');
            // Ici on pourrait faire un appel AJAX pour actualiser les données
        }, 300000);
        </script>
        """
        
        # CSS spécialisé pour le dashboard avancé
        dashboard_css = """
        <style>
        .tc-chart-container {
            position: relative;
            height: 300px;
            margin: 1rem 0;
        }
        
        .tc-insights-list {
            display: flex;
            flex-direction: column;
            gap: 1rem;
        }
        
        .tc-insight-item {
            padding: 1rem;
            background: #f8fafc;
            border-left: 4px solid #3b82f6;
            border-radius: 0.5rem;
        }
        
        .tc-dashboard-actions {
            display: flex;
            gap: 1rem;
            justify-content: center;
            margin: 2rem 0;
        }
        
        @media (max-width: 768px) {
            .tc-chart-container {
                height: 250px;
            }
        }
        </style>
        """
        
        return f"""
        <!DOCTYPE html>
        <html lang="fr">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Dashboard Avancé - Track-C Integration</title>
            <link rel="stylesheet" href="/static/styles/main.css">
            <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
            {dashboard_css}
        </head>
        <body class="tc-body">
            <div class="tc-container">
                {title_section.render()}
                {kpi_section.render()}
                {charts_section.render()}
                {insights_section.render()}
                {actions_container.render()}
            </div>
            {dashboard_js}
        </body>
        </html>
        """
