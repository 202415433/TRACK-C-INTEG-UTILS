# ===========================================
# File: web/components.py
# Purpose: Composants web spécialisés
# ===========================================

import sys
sys.path.append('.')

from typing import Dict, Any, Optional, List
from shared.components.base import BaseComponent
from shared.styles import default_theme


class WebComponentRenderer:
    """
    Renderer spécialisé pour les composants web Track-C
    
    Features:
    - Rendu HTML optimisé pour le web
    - Intégration JavaScript automatique
    - Gestion des événements côté client
    - Support des thèmes dynamiques
    """
    
    def __init__(self, theme=None):
        self.theme = theme or default_theme
        self.js_components = []
        self.css_components = []
        
    def render_with_js(self, component: BaseComponent, js_config: Dict[str, Any] = None) -> str:
        """Rend un composant avec sa configuration JavaScript"""
        
        html = component.render()
        
        if js_config:
            js_id = component.id or f"component_{id(component)}"
            js_script = f"""
            <script>
                document.addEventListener('DOMContentLoaded', function() {{
                    window.TrackC.components['{js_id}'] = {js_config};
                    initializeComponent('{js_id}');
                }});
            </script>
            """
            html += js_script
            
        return html
    
    def create_interactive_form(self, form_component, validation_rules: Dict[str, Any] = None) -> str:
        """Crée un formulaire interactif avec validation côté client"""
        
        js_config = {
            'validation': validation_rules or {},
            'realTimeValidation': True,
            'submitHandler': 'handleFormSubmit',
            'resetHandler': 'handleFormReset'
        }
        
        return self.render_with_js(form_component, js_config)
    
    def create_data_table(self, table_component, ajax_config: Dict[str, Any] = None) -> str:
        """Crée un tableau de données avec fonctionnalités AJAX"""
        
        js_config = {
            'ajax': ajax_config or {},
            'sorting': True,
            'pagination': True,
            'search': True,
            'export': ['csv', 'excel', 'pdf']
        }
        
        return self.render_with_js(table_component, js_config)
    
    def create_chart_container(self, chart_id: str, chart_type: str, data_source: str) -> str:
        """Crée un conteneur pour graphique avec Chart.js"""
        
        html = f"""
        <div class="tc-chart-wrapper" id="{chart_id}-wrapper">
            <canvas id="{chart_id}" class="tc-chart-canvas"></canvas>
            <div class="tc-chart-loading" id="{chart_id}-loading">
                <i class="fas fa-spinner fa-spin"></i>
                <span>Chargement des données...</span>
            </div>
        </div>
        """
        
        js_config = {
            'type': chart_type,
            'dataSource': data_source,
            'responsive': True,
            'maintainAspectRatio': False,
            'plugins': ['legend', 'tooltip']
        }
        
        js_script = f"""
        <script>
            document.addEventListener('DOMContentLoaded', function() {{
                window.TrackC.charts['{chart_id}'] = {js_config};
                initializeChart('{chart_id}');
            }});
        </script>
        """
        
        return html + js_script


class ProgressIndicator(BaseComponent):
    """Indicateur de progression pour les opérations longues"""
    
    def __init__(self, progress: float = 0, label: str = "", show_percentage: bool = True, **kwargs):
        super().__init__(**kwargs)
        self.progress = max(0, min(100, progress))
        self.label = label
        self.show_percentage = show_percentage
        
    def render(self) -> str:
        percentage_text = f"{self.progress:.0f}%" if self.show_percentage else ""
        
        return f"""
        <div class="tc-progress-indicator {self.get_css_classes()}" id="{self.id}">
            {f'<div class="tc-progress-label">{self.label}</div>' if self.label else ''}
            <div class="tc-progress-bar-container">
                <div class="tc-progress-bar" style="width: {self.progress}%"></div>
            </div>
            {f'<div class="tc-progress-percentage">{percentage_text}</div>' if self.show_percentage else ''}
        </div>
        """


class StatusBadge(BaseComponent):
    """Badge de statut coloré"""
    
    def __init__(self, status: str, variant: str = "default", **kwargs):
        super().__init__(**kwargs)
        self.status = status
        self.variant = variant  # success, warning, danger, info, default
        
    def render(self) -> str:
        return f"""
        <span class="tc-status-badge tc-badge-{self.variant} {self.get_css_classes()}" id="{self.id}">
            {self.status}
        </span>
        """


class LoadingSpinner(BaseComponent):
    """Spinner de chargement"""
    
    def __init__(self, size: str = "medium", message: str = "Chargement...", **kwargs):
        super().__init__(**kwargs)
        self.size = size  # small, medium, large
        self.message = message
        
    def render(self) -> str:
        return f"""
        <div class="tc-loading-spinner tc-spinner-{self.size} {self.get_css_classes()}" id="{self.id}">
            <div class="tc-spinner-icon">
                <i class="fas fa-spinner fa-spin"></i>
            </div>
            {f'<div class="tc-spinner-message">{self.message}</div>' if self.message else ''}
        </div>
        """


class Breadcrumb(BaseComponent):
    """Fil d'Ariane de navigation"""
    
    def __init__(self, items: List[Dict[str, str]], **kwargs):
        super().__init__(**kwargs)
        self.items = items  # [{"label": "Home", "url": "/", "active": False}]
        
    def render(self) -> str:
        breadcrumb_items = []
        
        for i, item in enumerate(self.items):
            is_last = i == len(self.items) - 1
            is_active = item.get('active', is_last)
            
            if is_active:
                breadcrumb_items.append(f'<span class="tc-breadcrumb-active">{item["label"]}</span>')
            else:
                url = item.get('url', '#')
                breadcrumb_items.append(f'<a href="{url}" class="tc-breadcrumb-link">{item["label"]}</a>')
                
            if not is_last:
                breadcrumb_items.append('<span class="tc-breadcrumb-separator"><i class="fas fa-chevron-right"></i></span>')
        
        return f"""
        <nav class="tc-breadcrumb {self.get_css_classes()}" id="{self.id}">
            {''.join(breadcrumb_items)}
        </nav>
        """


class Tabs(BaseComponent):
    """Composant d'onglets"""
    
    def __init__(self, tabs: List[Dict[str, Any]], active_tab: int = 0, **kwargs):
        super().__init__(**kwargs)
        self.tabs = tabs  # [{"id": "tab1", "label": "Onglet 1", "content": "Contenu"}]
        self.active_tab = active_tab
        
    def render(self) -> str:
        tab_headers = []
        tab_contents = []
        
        for i, tab in enumerate(self.tabs):
            is_active = i == self.active_tab
            active_class = "tc-tab-active" if is_active else ""
            
            tab_headers.append(f'''
                <button class="tc-tab-header {active_class}" 
                        data-tab="{tab['id']}" 
                        onclick="switchTab('{self.id}', '{tab['id']}')">
                    {tab['label']}
                </button>
            ''')
            
            content_active = "tc-tab-content-active" if is_active else ""
            tab_contents.append(f'''
                <div class="tc-tab-content {content_active}" id="{tab['id']}-content">
                    {tab['content']}
                </div>
            ''')
        
        return f"""
        <div class="tc-tabs {self.get_css_classes()}" id="{self.id}">
            <div class="tc-tab-headers">
                {''.join(tab_headers)}
            </div>
            <div class="tc-tab-contents">
                {''.join(tab_contents)}
            </div>
        </div>
        """


class Accordion(BaseComponent):
    """Composant accordéon"""
    
    def __init__(self, items: List[Dict[str, Any]], allow_multiple: bool = False, **kwargs):
        super().__init__(**kwargs)
        self.items = items  # [{"title": "Titre", "content": "Contenu", "open": False}]
        self.allow_multiple = allow_multiple
        
    def render(self) -> str:
        accordion_items = []
        
        for i, item in enumerate(self.items):
            is_open = item.get('open', False)
            open_class = "tc-accordion-open" if is_open else ""
            
            accordion_items.append(f'''
                <div class="tc-accordion-item {open_class}">
                    <button class="tc-accordion-header" 
                            onclick="toggleAccordion('{self.id}', {i}, {str(self.allow_multiple).lower()})">
                        <span class="tc-accordion-title">{item['title']}</span>
                        <i class="tc-accordion-icon fas fa-chevron-down"></i>
                    </button>
                    <div class="tc-accordion-content">
                        <div class="tc-accordion-body">
                            {item['content']}
                        </div>
                    </div>
                </div>
            ''')
        
        return f"""
        <div class="tc-accordion {self.get_css_classes()}" id="{self.id}">
            {''.join(accordion_items)}
        </div>
        """
