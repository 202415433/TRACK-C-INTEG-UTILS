# ===========================================
# File: web/mapaq_interface.py
# Purpose: Interface web pour prédiction MAPAQ
# ===========================================

import sys
sys.path.append('.')

from typing import Dict, Any, Optional, List
from shared.components import *
from shared.styles import default_theme
from api.models import PredictionRequest, RiskLevel
import json


class MAPAQInterface:
    """
    Interface web interactive pour la prédiction MAPAQ
    
    Features:
    - Formulaire de saisie avec validation
    - Affichage des prédictions en temps réel
    - Analyse des facteurs de risque
    - Recommandations personnalisées
    """
    
    def __init__(self, theme=None):
        self.theme = theme or default_theme
        self.current_prediction = None
        self.form_data = {}
        
    def create_prediction_form(self) -> ValidationForm:
        """Crée le formulaire de prédiction MAPAQ"""
        
        # Groupe données historiques
        historical_group = FormGroup(
            title="Données Historiques",
            description="Informations sur l'historique du projet/entreprise",
            component_id="mapaq-historical-group"
        )
        
        # Champ historique incidents
        incidents_field = FormField(
            field_type="number",
            label="Nombre d'incidents passés",
            placeholder="3",
            value=0,
            required=True,
            help_text="Nombre d'incidents survenus dans les 12 derniers mois",
            component_id="mapaq-incidents"
        )
        incidents_field.config.update({'min': 0, 'max': 100, 'step': 1})
        
        # Champ expérience équipe
        experience_field = FormField(
            field_type="number",
            label="Expérience moyenne équipe (années)",
            placeholder="5",
            value=5,
            required=True,
            help_text="Expérience moyenne de l'équipe en années",
            component_id="mapaq-experience"
        )
        experience_field.config.update({'min': 0, 'max': 50, 'step': 0.5})
        
        historical_group.add_field(incidents_field)
        historical_group.add_field(experience_field)
        
        # Groupe contexte projet
        context_group = FormGroup(
            title="Contexte du Projet",
            description="Caractéristiques spécifiques du projet",
            component_id="mapaq-context-group"
        )
        
        # Dropdown type de projet
        project_type_dropdown = Dropdown(
            options=[
                {"value": "software", "label": "Développement Logiciel"},
                {"value": "infrastructure", "label": "Infrastructure IT"},
                {"value": "data", "label": "Projet Data/Analytics"},
                {"value": "integration", "label": "Intégration Système"},
                {"value": "migration", "label": "Migration/Modernisation"}
            ],
            placeholder="Sélectionner le type de projet",
            required=True,
            component_id="mapaq-project-type"
        )
        
        # Champ complexité
        complexity_field = FormField(
            field_type="range",
            label="Complexité du projet",
            placeholder="5",
            value=5,
            required=True,
            help_text="Évaluation de la complexité (1=Simple, 10=Très complexe)",
            component_id="mapaq-complexity"
        )
        complexity_field.config.update({'min': 1, 'max': 10, 'step': 1})
        
        # Champ budget
        budget_field = FormField(
            field_type="number",
            label="Budget du projet ($ CAD)",
            placeholder="130000",
            value=130000,
            required=True,
            help_text="Budget total alloué au projet",
            component_id="mapaq-budget"
        )
        budget_field.config.update({'min': 1000, 'max': 50000000, 'step': 1000})
        
        context_group.add_field(complexity_field)
        context_group.add_field(budget_field)
        
        # Groupe facteurs environnementaux
        env_group = FormGroup(
            title="Facteurs Environnementaux",
            description="Contexte externe et contraintes",
            component_id="mapaq-env-group"
        )
        
        # Dropdown région
        region_dropdown = Dropdown(
            options=[
                {"value": "europe", "label": "Europe"},
                {"value": "north_america", "label": "Amérique du Nord"},
                {"value": "asia", "label": "Asie"},
                {"value": "africa", "label": "Afrique"},
                {"value": "oceania", "label": "Océanie"},
                {"value": "south_america", "label": "Amérique du Sud"}
            ],
            placeholder="Sélectionner la région",
            required=True,
            component_id="mapaq-region"
        )
        
        # Champ contraintes réglementaires
        regulatory_field = FormField(
            field_type="textarea",
            label="Contraintes réglementaires",
            placeholder="PIPEDA, Loi 25, SOX, HIPAA...",
            value="",
            required=False,
            help_text="Principales contraintes réglementaires applicables",
            component_id="mapaq-regulatory"
        )
        regulatory_field.config.update({'rows': 3})
        
        env_group.add_field(regulatory_field)
        
        # Formulaire principal
        form = ValidationForm(
            title="Prédiction de Risques MAPAQ",
            method="POST",
            action="/api/predict",
            submit_text="Analyser les Risques",
            reset_text="Réinitialiser",
            component_id="mapaq-prediction-form"
        )
        
        form.add_group(historical_group)
        form.add_group(context_group)
        form.add_group(env_group)
        
        return form, project_type_dropdown, region_dropdown
    
    def create_prediction_display(self, prediction_result: Dict[str, Any]) -> Container:
        """Crée l'affichage des résultats de prédiction"""
        
        container = Container(
            max_width="1200px",
            component_id="mapaq-results-container"
        )
        
        # Cartes de prédiction principales
        prediction_grid = Grid(
            columns=3,
            gap="normal",
            component_id="mapaq-prediction-grid"
        )
        
        # Score de risque global
        risk_score = prediction_result.get('risk_score', 0.5)
        risk_level = prediction_result.get('risk_level', 'medium')
        
        risk_card = StatCard(
            title="Score de Risque",
            stat_value=f"{risk_score:.1%}",
            stat_label="Probabilité d'incident",
            stat_change="",
            stat_trend="up" if risk_score > 0.7 else ("down" if risk_score < 0.3 else "neutral"),
            icon="exclamation-triangle",
            component_id="mapaq-risk-score"
        )
        
        # Niveau de risque
        level_colors = {"low": "success", "medium": "warning", "high": "danger"}
        level_card = InfoCard(
            title="Niveau de Risque",
            content=f"<div class='tc-risk-level tc-risk-{risk_level}'>{risk_level.upper()}</div>",
            info_type=level_colors.get(risk_level, "info"),
            icon="shield-alt",
            component_id="mapaq-risk-level"
        )
        
        # Confiance de la prédiction
        confidence = prediction_result.get('confidence_interval', {})
        confidence_card = StatCard(
            title="Confiance",
            stat_value=f"{confidence.get('confidence', 0.85):.1%}",
            stat_label="Fiabilité de la prédiction",
            stat_change=f"±{confidence.get('margin', 0.1):.1%}",
            stat_trend="neutral",
            icon="chart-line",
            component_id="mapaq-confidence"
        )
        
        prediction_grid.add_item(risk_card.render(), col_span=1)
        prediction_grid.add_item(level_card.render(), col_span=1)
        prediction_grid.add_item(confidence_card.render(), col_span=1)
        
        # Analyse des facteurs de risque
        risk_factors = prediction_result.get('risk_factors', {})
        
        factors_card = Card(
            title="Analyse des Facteurs de Risque",
            subtitle="Contribution de chaque facteur au score global",
            component_id="mapaq-factors-card"
        )
        
        factors_content = "<div class='tc-risk-factors'>"
        factor_labels = {
            'historical': 'Historique',
            'project_type': 'Type de Projet',
            'geographical': 'Géographique',
            'operational': 'Opérationnel',
            'temporal': 'Temporel'
        }
        
        for factor, score in risk_factors.items():
            label = factor_labels.get(factor, factor.title())
            percentage = score * 100
            bar_class = "tc-risk-bar-high" if score > 0.7 else ("tc-risk-bar-medium" if score > 0.4 else "tc-risk-bar-low")
            
            factors_content += f"""
                <div class='tc-risk-factor'>
                    <div class='tc-risk-factor-header'>
                        <span class='tc-risk-factor-label'>{label}</span>
                        <span class='tc-risk-factor-score'>{percentage:.1f}%</span>
                    </div>
                    <div class='tc-risk-factor-bar'>
                        <div class='tc-risk-bar {bar_class}' style='width: {percentage}%'></div>
                    </div>
                </div>
            """
        factors_content += "</div>"
        
        factors_card.set_content(factors_content)
        
        # Recommandations personnalisées
        recommendations = prediction_result.get('recommendations', [])
        
        recommendations_card = Card(
            title="Recommandations Personnalisées",
            subtitle="Actions suggérées pour réduire les risques",
            component_id="mapaq-recommendations-card"
        )
        
        if recommendations:
            rec_content = "<div class='tc-recommendations'>"
            for i, rec in enumerate(recommendations, 1):
                priority_class = "tc-rec-high" if i <= 2 else ("tc-rec-medium" if i <= 4 else "tc-rec-low")
                rec_content += f"""
                    <div class='tc-recommendation {priority_class}'>
                        <div class='tc-rec-priority'>#{i}</div>
                        <div class='tc-rec-content'>{rec}</div>
                    </div>
                """
            rec_content += "</div>"
            recommendations_card.set_content(rec_content)
        else:
            recommendations_card.set_content("Aucune recommandation spécifique générée.")
        
        return container, prediction_grid, factors_card, recommendations_card
    
    def create_action_buttons(self) -> ButtonGroup:
        """Crée les boutons d'action pour les résultats"""
        
        button_group = ButtonGroup(
            orientation="horizontal",
            spacing="normal",
            component_id="mapaq-actions"
        )
        
        # Bouton rapport détaillé
        detailed_report_btn = Button(
            text="Rapport Détaillé",
            variant="primary",
            icon="file-alt",
            onclick="generateMAPAQReport()",
            component_id="mapaq-detailed-report"
        )
        
        # Bouton export JSON
        export_json_btn = Button(
            text="Exporter JSON",
            variant="secondary",
            icon="download",
            onclick="exportMAPAQResults('json')",
            component_id="mapaq-export-json"
        )
        
        # Bouton nouvelle prédiction
        new_prediction_btn = Button(
            text="Nouvelle Prédiction",
            variant="ghost",
            icon="plus",
            onclick="resetMAPAQForm()",
            component_id="mapaq-new-prediction"
        )
        
        # Bouton comparer
        compare_btn = Button(
            text="Comparer",
            variant="ghost",
            icon="balance-scale",
            onclick="compareMAPAQResults()",
            component_id="mapaq-compare"
        )
        
        button_group.add_button(detailed_report_btn)
        button_group.add_button(export_json_btn)
        button_group.add_button(new_prediction_btn)
        button_group.add_button(compare_btn)
        
        return button_group
    
    def generate_html_page(self) -> str:
        """Génère la page HTML complète pour l'interface MAPAQ"""
        
        form, project_type_dropdown, region_dropdown = self.create_prediction_form()
        
        # Exemple de résultats pour la démo
        demo_results = {
            'prediction_id': 'pred_demo_mapaq',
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
                "Mettre en place un suivi hebdomadaire des risques",
                "Prévoir des tests de charge supplémentaires",
                "Documenter les processus critiques",
                "Établir un plan de contingence détaillé",
                "Former l'équipe aux nouvelles technologies"
            ]
        }
        
        container, prediction_grid, factors_card, recommendations_card = self.create_prediction_display(demo_results)
        action_buttons = self.create_action_buttons()
        
        html_content = f"""
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Prédiction MAPAQ - Track-C Integration</title>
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
                <span class="tc-header-subtitle">Prédiction MAPAQ</span>
            </div>
            <nav class="tc-header-nav">
                <a href="/simulate" class="tc-nav-link">Simulation SPV</a>
                <a href="/predict" class="tc-nav-link tc-nav-active">Prédiction MAPAQ</a>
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
                    <h2 class="tc-section-title">Configuration de la Prédiction</h2>
                    <p class="tc-section-subtitle">Analysez les risques de votre projet avec MAPAQ</p>
                </div>
                
                <div class="tc-form-container">
                    {form.render()}
                    
                    <!-- Dropdowns intégrés séparément -->
                    <div class="tc-field-container">
                        <label class="tc-field-label">Type de Projet <span class="tc-required">*</span></label>
                        {project_type_dropdown.render()}
                    </div>
                    
                    <div class="tc-field-container">
                        <label class="tc-field-label">Région <span class="tc-required">*</span></label>
                        {region_dropdown.render()}
                    </div>
                </div>
            </section>

            <!-- Section résultats -->
            <section class="tc-section tc-section-spacing-normal" id="mapaq-results-section" style="display: none;">
                <div class="tc-section-header">
                    <h2 class="tc-section-title">Analyse des Risques</h2>
                    <p class="tc-section-subtitle">Prédiction détaillée et recommandations personnalisées</p>
                </div>
                
                <!-- Prédictions principales -->
                <div class="tc-results-prediction">
                    {prediction_grid.render()}
                </div>
                
                <!-- Grille de détails -->
                <div class="tc-results-details tc-grid tc-grid-2col tc-grid-gap-normal">
                    <div class="tc-grid-item">
                        {factors_card.render()}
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
    <script src="/static/js/mapaq-interface.js"></script>
    <script>
        // Configuration globale
        window.TrackC = {{
            apiBaseUrl: '/api',
            currentTheme: 'light'
        }};
        
        // Initialisation de l'interface MAPAQ
        document.addEventListener('DOMContentLoaded', function() {{
            initializeMAPAQInterface();
        }});
    </script>
</body>
</html>
        """
        
        return html_content
    
    def get_form_data_as_prediction_request(self, form_data: Dict[str, Any]):
        """Convertit les données du formulaire en dictionnaire de requête"""
        
        return {
            'historical_incidents': int(form_data.get('mapaq-incidents', 0)),
            'team_experience': float(form_data.get('mapaq-experience', 5)),
            'project_complexity': int(form_data.get('mapaq-complexity', 5)),
            'budget': float(form_data.get('mapaq-budget', 100000)),
            'project_type': form_data.get('mapaq-project-type', 'software'),
            'geographical_region': form_data.get('mapaq-region', 'europe'),
            'regulatory_constraints': form_data.get('mapaq-regulatory', '')
        }
