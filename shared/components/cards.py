# ===========================================
# File: shared/components/cards.py
# Purpose: Composants cartes pour affichage de contenu
# ===========================================

from typing import Dict, Any, Optional, List
from .base import BaseComponent


class Card(BaseComponent):
    """
    Composant carte de base pour afficher du contenu structuré
    
    Features:
    - En-tête avec titre et actions
    - Corps de contenu flexible
    - Pied de page optionnel
    - Styles d'élévation (shadow)
    - Bordures et coins arrondis
    """
    
    def __init__(self,
                 title: str = "",
                 subtitle: str = "",
                 content: str = "",
                 footer: str = "",
                 elevation: int = 1,
                 padding: str = "normal",
                 header_actions: Optional[List[Dict[str, str]]] = None,
                 **kwargs):
        """
        Initialise la carte
        
        Args:
            title: Titre de la carte
            subtitle: Sous-titre
            content: Contenu principal (HTML)
            footer: Contenu du pied de page
            elevation: Niveau d'élévation (0-4)
            padding: Espacement interne (tight, normal, loose)
            header_actions: Actions dans l'en-tête
        """
        super().__init__(**kwargs)
        
        self.title = title
        self.subtitle = subtitle
        self.content = content
        self.footer = footer
        self.elevation = max(0, min(4, elevation))
        self.padding = padding
        self.header_actions = header_actions or []
        
        # Ajouter les classes CSS
        self.add_css_class(f'tc-card-elevation-{self.elevation}')
        self.add_css_class(f'tc-card-padding-{self.padding}')
    
    def set_title(self, title: str, subtitle: str = "") -> 'Card':
        """Définit le titre et sous-titre"""
        self.title = title
        self.subtitle = subtitle
        return self
    
    def set_content(self, content: str) -> 'Card':
        """Définit le contenu principal"""
        self.content = content
        return self
    
    def set_footer(self, footer: str) -> 'Card':
        """Définit le pied de page"""
        self.footer = footer
        return self
    
    def add_header_action(self, text: str, onclick: str, icon: str = None) -> 'Card':
        """Ajoute une action dans l'en-tête"""
        self.header_actions.append({
            'text': text,
            'onclick': onclick,
            'icon': icon
        })
        return self
    
    def render(self) -> str:
        """Rend la carte en HTML"""
        # En-tête
        header_html = ""
        if self.title or self.header_actions:
            title_section = ""
            if self.title:
                subtitle_html = f'<p class="tc-card-subtitle">{self.subtitle}</p>' if self.subtitle else ''
                title_section = f'''
                    <div class="tc-card-title-section">
                        <h3 class="tc-card-title">{self.title}</h3>
                        {subtitle_html}
                    </div>
                '''
            
            actions_html = ""
            if self.header_actions:
                action_buttons = ""
                for action in self.header_actions:
                    icon_html = f'<i class="tc-icon tc-icon-{action["icon"]}"></i>' if action.get('icon') else ''
                    action_buttons += f'''
                        <button class="tc-card-action" onclick="{action['onclick']}">
                            {icon_html}
                            <span>{action['text']}</span>
                        </button>
                    '''
                actions_html = f'<div class="tc-card-actions">{action_buttons}</div>'
            
            header_html = f'''
                <div class="tc-card-header">
                    {title_section}
                    {actions_html}
                </div>
            '''
        
        # Corps
        body_html = ""
        if self.content:
            body_html = f'<div class="tc-card-body">{self.content}</div>'
        
        # Pied de page
        footer_html = ""
        if self.footer:
            footer_html = f'<div class="tc-card-footer">{self.footer}</div>'
        
        return f'''
            <div class="{self.get_css_classes()}" 
                 id="{self.id}" 
                 style="{self.get_inline_styles()}">
                {header_html}
                {body_html}
                {footer_html}
            </div>
        '''


class InfoCard(Card):
    """
    Carte d'information avec icône et style spécialisé
    """
    
    def __init__(self,
                 icon: str = "info",
                 info_type: str = "info",
                 **kwargs):
        """
        Initialise la carte d'information
        
        Args:
            icon: Icône à afficher
            info_type: Type d'info (info, success, warning, error)
        """
        super().__init__(**kwargs)
        
        self.icon = icon
        self.info_type = info_type
        
        self.add_css_class(f'tc-info-card-{info_type}')
    
    def render(self) -> str:
        """Rend la carte d'information"""
        # Icône principale
        icon_html = f'<div class="tc-info-icon"><i class="tc-icon tc-icon-{self.icon}"></i></div>'
        
        # Contenu avec icône
        content_with_icon = f'''
            <div class="tc-info-content">
                {icon_html}
                <div class="tc-info-text">
                    {self.content}
                </div>
            </div>
        '''
        
        # Utiliser le rendu de base avec le contenu modifié
        original_content = self.content
        self.content = content_with_icon
        result = super().render()
        self.content = original_content
        
        return result


class StatCard(Card):
    """
    Carte de statistique avec valeur numérique mise en évidence
    """
    
    def __init__(self,
                 stat_value: str = "0",
                 stat_label: str = "",
                 stat_change: Optional[str] = None,
                 stat_trend: str = "neutral",
                 icon: Optional[str] = None,
                 **kwargs):
        """
        Initialise la carte de statistique
        
        Args:
            stat_value: Valeur principale (nombre, pourcentage, etc.)
            stat_label: Label de la statistique
            stat_change: Changement par rapport à la période précédente
            stat_trend: Tendance (up, down, neutral)
            icon: Icône optionnelle
        """
        super().__init__(**kwargs)
        
        self.stat_value = stat_value
        self.stat_label = stat_label
        self.stat_change = stat_change
        self.stat_trend = stat_trend
        self.icon = icon
        
        self.add_css_class(f'tc-stat-card-{stat_trend}')
    
    def set_stat(self, value: str, label: str = None, change: str = None, trend: str = None) -> 'StatCard':
        """Met à jour la statistique"""
        self.stat_value = value
        if label is not None:
            self.stat_label = label
        if change is not None:
            self.stat_change = change
        if trend is not None:
            # Supprimer l'ancienne classe de tendance
            self.remove_css_class(f'tc-stat-card-{self.stat_trend}')
            self.stat_trend = trend
            self.add_css_class(f'tc-stat-card-{trend}')
        return self
    
    def render(self) -> str:
        """Rend la carte de statistique"""
        # Icône optionnelle
        icon_html = ""
        if self.icon:
            icon_html = f'<div class="tc-stat-icon"><i class="tc-icon tc-icon-{self.icon}"></i></div>'
        
        # Indicateur de changement
        change_html = ""
        if self.stat_change:
            trend_icon = {
                'up': 'arrow-up',
                'down': 'arrow-down',
                'neutral': 'minus'
            }.get(self.stat_trend, 'minus')
            
            change_html = f'''
                <div class="tc-stat-change tc-stat-change-{self.stat_trend}">
                    <i class="tc-icon tc-icon-{trend_icon}"></i>
                    <span>{self.stat_change}</span>
                </div>
            '''
        
        # Contenu de la statistique
        stat_content = f'''
            <div class="tc-stat-content">
                {icon_html}
                <div class="tc-stat-main">
                    <div class="tc-stat-value">{self.stat_value}</div>
                    <div class="tc-stat-label">{self.stat_label}</div>
                    {change_html}
                </div>
            </div>
        '''
        
        # Utiliser le rendu de base
        original_content = self.content
        self.content = stat_content
        result = super().render()
        self.content = original_content
        
        return result


class CardGrid(BaseComponent):
    """
    Grille de cartes avec disposition responsive
    """
    
    def __init__(self,
                 cards: Optional[List[Card]] = None,
                 columns: int = 3,
                 gap: str = "normal",
                 **kwargs):
        """
        Initialise la grille de cartes
        
        Args:
            cards: Liste des cartes
            columns: Nombre de colonnes (1-6)
            gap: Espacement entre cartes (tight, normal, loose)
        """
        super().__init__(**kwargs)
        
        self.cards = cards or []
        self.columns = max(1, min(6, columns))
        self.gap = gap
        
        self.add_css_class(f'tc-card-grid-{self.columns}col')
        self.add_css_class(f'tc-card-grid-gap-{self.gap}')
    
    def add_card(self, card: Card) -> 'CardGrid':
        """Ajoute une carte à la grille"""
        self.cards.append(card)
        return self
    
    def remove_card(self, card_id: str) -> 'CardGrid':
        """Supprime une carte par son ID"""
        self.cards = [card for card in self.cards if card.id != card_id]
        return self
    
    def set_columns(self, columns: int) -> 'CardGrid':
        """Change le nombre de colonnes"""
        self.remove_css_class(f'tc-card-grid-{self.columns}col')
        self.columns = max(1, min(6, columns))
        self.add_css_class(f'tc-card-grid-{self.columns}col')
        return self
    
    def render(self) -> str:
        """Rend la grille de cartes"""
        cards_html = ""
        for card in self.cards:
            cards_html += f'<div class="tc-card-grid-item">{card.render()}</div>'
        
        return f'''
            <div class="{self.get_css_classes()}" 
                 id="{self.id}" 
                 style="{self.get_inline_styles()}">
                {cards_html}
            </div>
        '''
