# ===========================================
# File: web/spv_interface.py
# Purpose: Interface web pour simulation SPV
# ===========================================

import sys
sys.path.append('.')

from typing import Dict, Any, Optional
from shared.components import *
from shared.styles import default_theme
from api.models import SimulationRequest, RiskLevel
import json


class SPVInterface:
    """
    Interface web interactive pour la simulation SPV
    
    Features:
    - Formulaire de saisie avec validation
    - Affichage des résultats en temps réel
    - Graphiques et visualisations
    - Export des résultats
    """
    
    def __init__(self, theme=None):
        self.theme = theme or default_theme
        self.current_simulation = None
        self.form_data = {}
        
    def create_simulation_form(self) -> ValidationForm:
        """Crée le formulaire de simulation SPV"""
        
        # Groupe paramètres principaux
        main_group = FormGroup(
            title="Paramètres de Simulation SPV",
            description="Configurez votre simulation de coûts SPV",
            component_id="spv-main-group"
        )
        
        # Champ durée
        duration_field = FormField(
            field_type="number",
            label="Durée du projet (mois)",
            placeholder="12",
            value=12,
            required=True,
            help_text="Durée prévue du projet en mois (1-60)",
            component_id="spv-duration"
        )
        duration_field.config.update({'min': 1, 'max': 60, 'step': 1})
        
        # Champ budget
        budget_field = FormField(
            field_type="number",
            label="Budget disponible (€)",
            placeholder="50000",
            value=50000,
            required=True,
            help_text="Budget total disponible pour le projet",
            component_id="spv-budget"
        )
        budget_field.config.update({'min': 1000, 'max': 10000000, 'step': 1000})
        
        # Dropdown niveau de risque
        risk_dropdown = Dropdown(
            options=[
                {"value": "low", "label": "Faible - Projet standard"},
                {"value": "medium", "label": "Moyen - Complexité modérée"},
                {"value": "high", "label": "Élevé - Projet complexe"}
            ],
            placeholder="Sélectionner le niveau de risque",
            required=True,
            component_id="spv-risk-level"
        )
        
        # Ajouter les champs au groupe
        main_group.add_field(duration_field)
        main_group.add_field(budget_field)
        
        # Groupe options avancées
        advanced_group = FormGroup(
            title="Options Avancées",
            description="Paramètres optionnels pour affiner la simulation",
            component_id="spv-advanced-group"
        )
        
        # Champ équipe
        team_size_field = FormField(
            field_type="number",
            label="Taille de l'équipe",
            placeholder="5",
            value=5,
            required=False,
            help_text="Nombre de personnes dans l'équipe (1-50)",
            component_id="spv-team-size"
        )
        team_size_field.config.update({'min': 1, 'max': 50, 'step': 1})
        
        # Champ localisation
        location_field = FormField(
            field_type="text",
            label="Localisation du projet",
            placeholder="Paris, France",
            value="",
            required=False,
            help_text="Ville et pays du projet",
            component_id="spv-location"
        )
        
        advanced_group.add_field(team_size_field)
        advanced_group.add_field(location_field)
        
        # Formulaire principal
        form = ValidationForm(
            title="Simulation de Coûts SPV",
            method="POST",
            action="/api/simulate",
            submit_text="Lancer la Simulation",
            reset_text="Réinitialiser",
            component_id="spv-simulation-form"
        )
        
        form.add_group(main_group)
        form.add_group(advanced_group)
        
        return form, risk_dropdown
    
    def create_results_display(self, simulation_result: Dict[str, Any]) -> Container:
        """Crée l'affichage des résultats de simulation"""
        
        container = Container(
            max_width="1200px",
            component_id="spv-results-container"
        )
        
        # Cartes de statistiques principales
        stats_grid = Grid(
            columns=4,
            gap="normal",
            component_id="spv-stats-grid"
        )
        
        # Coût total
        total_cost_card = StatCard(
            title="Coût Total",
            stat_value=f"{simulation_result.get('total_cost', 0):,.0f}€",
            stat_label="Estimation finale",
            stat_change="+2.5%",
            stat_trend="up",
            icon="euro-sign",
            component_id="spv-total-cost"
        )
        
        # Score de confiance
        confidence_card = StatCard(
            title="Confiance",
            stat_value=f"{simulation_result.get('confidence_score', 0):.1%}",
            stat_label="Fiabilité de l'estimation",
            stat_change="+5%",
            stat_trend="up",
            icon="chart-line",
            component_id="spv-confidence"
        )
        
        # Durée estimée
        duration_card = StatCard(
            title="Durée",
            stat_value=f"{simulation_result.get('estimated_duration', 0)} mois",
            stat_label="Temps estimé",
            stat_change="",
            stat_trend="neutral",
            icon="calendar",
            component_id="spv-duration-result"
        )
        
        # Risque global
        risk_level = simulation_result.get('risk_assessment', {}).get('overall_risk', 'medium')
        risk_card = StatCard(
            title="Risque Global",
            stat_value=risk_level.title(),
            stat_label="Évaluation des risques",
            stat_change="",
            stat_trend="neutral" if risk_level == "medium" else ("down" if risk_level == "low" else "up"),
            icon="exclamation-triangle",
            component_id="spv-risk-result"
        )
        
        stats_grid.add_item(total_cost_card.render(), col_span=1)
        stats_grid.add_item(confidence_card.render(), col_span=1)
        stats_grid.add_item(duration_card.render(), col_span=1)
        stats_grid.add_item(risk_card.render(), col_span=1)
        
        # Détail des coûts
        cost_breakdown = simulation_result.get('cost_breakdown', {})
        
        breakdown_card = Card(
            title="Répartition des Coûts",
            subtitle="Détail par catégorie",
            component_id="spv-breakdown-card"
        )
        
        breakdown_content = "<div class='tc-cost-breakdown'>"
        for category, amount in cost_breakdown.items():
            percentage = (amount / simulation_result.get('total_cost', 1)) * 100
            breakdown_content += f"""
                <div class='tc-cost-item'>
                    <div class='tc-cost-label'>{category.replace('_', ' ').title()}</div>
                    <div class='tc-cost-amount'>{amount:,.0f}€</div>
                    <div class='tc-cost-percentage'>({percentage:.1f}%)</div>
                </div>
            """
        breakdown_content += "</div>"
        
        breakdown_card.set_content(breakdown_content)
        
        # Recommandations
        recommendations = simulation_result.get('recommendations', [])
        
        recommendations_card = InfoCard(
            title="Recommandations",
            content="",
            info_type="info",
            icon="lightbulb",
            component_id="spv-recommendations"
        )
        
        if recommendations:
            rec_content = "<ul class='tc-recommendations-list'>"
            for rec in recommendations:
                rec_content += f"<li>{rec}</li>"
            rec_content += "</ul>"
            recommendations_card.set_content(rec_content)
        else:
            recommendations_card.set_content("Aucune recommandation spécifique pour cette simulation.")
        
        return container, stats_grid, breakdown_card, recommendations_card
    
    def create_action_buttons(self) -> ButtonGroup:
        """Crée les boutons d'action pour les résultats"""
        
        button_group = ButtonGroup(
            orientation="horizontal",
            spacing="normal",
            component_id="spv-actions"
        )
        
        # Bouton export PDF
        export_pdf_btn = Button(
            text="Exporter PDF",
            variant="primary",
            icon="file-pdf",
            onclick="exportSPVResults('pdf')",
            component_id="spv-export-pdf"
        )
        
        # Bouton export Excel
        export_excel_btn = Button(
            text="Exporter Excel",
            variant="secondary",
            icon="file-excel",
            onclick="exportSPVResults('excel')",
            component_id="spv-export-excel"
        )
        
        # Bouton nouvelle simulation
        new_simulation_btn = Button(
            text="Nouvelle Simulation",
            variant="ghost",
            icon="plus",
            onclick="resetSPVForm()",
            component_id="spv-new-simulation"
        )
        
        # Bouton partager
        share_btn = Button(
            text="Partager",
            variant="ghost",
            icon="share",
            onclick="shareSPVResults()",
            component_id="spv-share"
        )
        
        button_group.add_button(export_pdf_btn)
        button_group.add_button(export_excel_btn)
        button_group.add_button(new_simulation_btn)
        button_group.add_button(share_btn)
        
        return button_group
    
    def generate_html_page(self) -> str:
        """Génère la page HTML complète pour l'interface SPV"""
        
        form, risk_dropdown = self.create_simulation_form()
        
        # Exemple de résultats pour la démo
        demo_results = {
            'simulation_id': 'sim_demo_spv',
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
                "Optimiser les coûts de personnel en phase 2",
                "Considérer l'externalisation de certaines tâches"
            ]
        }
        
        container, stats_grid, breakdown_card, recommendations_card = self.create_results_display(demo_results)
        action_buttons = self.create_action_buttons()
        
        html_content = f"""
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Simulation SPV - Track-C Integration</title>
    <link rel="stylesheet" href="/static/styles/main.css">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
</head>
<body>
    <!-- En-tête -->
    <header class="tc-header tc-header-sticky">
        <div class="tc-header-container">
            <div class="tc-header-brand">
                <h1 class="tc-header-title">Track-C Integration</h1>
                <span class="tc-header-subtitle">Simulation SPV</span>
            </div>
            <nav class="tc-header-nav">
                <a href="/simulate" class="tc-nav-link tc-nav-active">Simulation SPV</a>
                <a href="/predict" class="tc-nav-link">Prédiction MAPAQ</a>
                <a href="/dashboard" class="tc-nav-link">Tableau de Bord</a>
            </nav>
        </div>
    </header>

    <!-- Contenu principal -->
    <main class="tc-main">
        <div class="tc-container">
            
            <!-- Section formulaire -->
            <section class="tc-section tc-section-spacing-normal">
                <div class="tc-section-header">
                    <h2 class="tc-section-title">Configuration de la Simulation</h2>
                    <p class="tc-section-subtitle">Saisissez les paramètres de votre projet SPV</p>
                </div>
                
                <div class="tc-form-container">
                    {form.render()}
                    
                    <!-- Dropdown niveau de risque (intégré séparément) -->
                    <div class="tc-field-container">
                        <label class="tc-field-label">Niveau de Risque <span class="tc-required">*</span></label>
                        {risk_dropdown.render()}
                    </div>
                </div>
            </section>

            <!-- Section résultats -->
            <section class="tc-section tc-section-spacing-normal" id="spv-results-section" style="display: none;">
                <div class="tc-section-header">
                    <h2 class="tc-section-title">Résultats de la Simulation</h2>
                    <p class="tc-section-subtitle">Analyse détaillée des coûts et recommandations</p>
                </div>
                
                <!-- Statistiques principales -->
                <div class="tc-results-stats">
                    {stats_grid.render()}
                </div>
                
                <!-- Grille de détails -->
                <div class="tc-results-details tc-grid tc-grid-2col tc-grid-gap-normal">
                    <div class="tc-grid-item">
                        {breakdown_card.render()}
                    </div>
                    <div class="tc-grid-item">
                        {recommendations_card.render()}
                    </div>
                </div>
                
                <!-- Actions -->
                <div class="tc-results-actions">
                    {action_buttons.render()}
                </div>
            </section>

        </div>
    </main>

    <!-- Scripts JavaScript -->
    <script src="/static/js/spv-interface.js"></script>
    <script>
        // Configuration globale
        window.TrackC = {{
            apiBaseUrl: '/api',
            currentTheme: 'light'
        }};
        
        // Initialisation de l'interface SPV
        document.addEventListener('DOMContentLoaded', function() {{
            initializeSPVInterface();
        }});
    </script>
</body>
</html>
        """
        
        return html_content
    
    def get_form_data_as_simulation_request(self, form_data: Dict[str, Any]) -> SimulationRequest:
        """Convertit les données du formulaire en SimulationRequest"""
        
        # Mapping du niveau de risque
        risk_mapping = {
            'low': RiskLevel.LOW,
            'medium': RiskLevel.MEDIUM,
            'high': RiskLevel.HIGH
        }
        
        return SimulationRequest(
            duration=int(form_data.get('spv-duration', 12)),
            budget=float(form_data.get('spv-budget', 50000)),
            risk_level=risk_mapping.get(form_data.get('spv-risk-level', 'medium'), RiskLevel.MEDIUM)
        )
