# ===========================================
# File: shared/components/layout.py
# Purpose: Composants de mise en page et structure
# ===========================================

from typing import Dict, Any, Optional, List
from .base import BaseComponent


class Container(BaseComponent):
    """
    Conteneur principal avec largeur maximale et centrage
    """
    
    def __init__(self,
                 max_width: str = "1200px",
                 padding: str = "normal",
                 centered: bool = True,
                 **kwargs):
        """
        Initialise le conteneur
        
        Args:
            max_width: Largeur maximale (px, %, rem, etc.)
            padding: Espacement interne (tight, normal, loose)
            centered: Centre le contenu horizontalement
        """
        super().__init__(**kwargs)
        
        self.max_width = max_width
        self.padding = padding
        self.centered = centered
        
        # Ajouter classes CSS
        self.add_css_class(f'tc-container-padding-{padding}')
        if self.centered:
            self.add_css_class('tc-container-centered')
    
    def render(self) -> str:
        """Rend le conteneur"""
        style = self.get_inline_styles()
        if self.max_width:
            style += f'; max-width: {self.max_width}'
        
        return f'''
            <div class="{self.get_css_classes()}" 
                 id="{self.id}" 
                 style="{style}">
                {self.props.get('content', '')}
            </div>
        '''


class Grid(BaseComponent):
    """
    Système de grille CSS Grid responsive
    """
    
    def __init__(self,
                 columns: int = 12,
                 gap: str = "normal",
                 responsive: bool = True,
                 items: Optional[List[Dict[str, Any]]] = None,
                 **kwargs):
        """
        Initialise la grille
        
        Args:
            columns: Nombre de colonnes (1-12)
            gap: Espacement entre éléments (tight, normal, loose)
            responsive: Adaptation responsive automatique
            items: Éléments de la grille avec leurs propriétés
        """
        super().__init__(**kwargs)
        
        self.columns = max(1, min(12, columns))
        self.gap = gap
        self.responsive = responsive
        self.items = items or []
        
        # Ajouter classes CSS
        self.add_css_class(f'tc-grid-{self.columns}col')
        self.add_css_class(f'tc-grid-gap-{gap}')
        if self.responsive:
            self.add_css_class('tc-grid-responsive')
    
    def add_item(self, content: str, col_span: int = 1, row_span: int = 1,
                 col_start: int = None, row_start: int = None) -> 'Grid':
        """Ajoute un élément à la grille"""
        self.items.append({
            'content': content,
            'col_span': col_span,
            'row_span': row_span,
            'col_start': col_start,
            'row_start': row_start
        })
        return self
    
    def render(self) -> str:
        """Rend la grille"""
        items_html = ""
        
        for i, item in enumerate(self.items):
            # Styles de positionnement
            grid_styles = []
            
            if item.get('col_span', 1) > 1:
                grid_styles.append(f"grid-column: span {item['col_span']}")
            if item.get('row_span', 1) > 1:
                grid_styles.append(f"grid-row: span {item['row_span']}")
            if item.get('col_start'):
                grid_styles.append(f"grid-column-start: {item['col_start']}")
            if item.get('row_start'):
                grid_styles.append(f"grid-row-start: {item['row_start']}")
            
            style_attr = f'style="{"; ".join(grid_styles)}"' if grid_styles else ''
            
            items_html += f'''
                <div class="tc-grid-item" {style_attr}>
                    {item['content']}
                </div>
            '''
        
        return f'''
            <div class="{self.get_css_classes()}" 
                 id="{self.id}" 
                 style="{self.get_inline_styles()}">
                {items_html}
            </div>
        '''


class Flex(BaseComponent):
    """
    Conteneur Flexbox avec options de disposition
    """
    
    def __init__(self,
                 direction: str = "row",
                 justify: str = "start",
                 align: str = "stretch",
                 wrap: bool = False,
                 gap: str = "normal",
                 items: Optional[List[Dict[str, Any]]] = None,
                 **kwargs):
        """
        Initialise le conteneur flex
        
        Args:
            direction: Direction (row, column, row-reverse, column-reverse)
            justify: Justification principale (start, center, end, space-between, space-around, space-evenly)
            align: Alignement croisé (start, center, end, stretch, baseline)
            wrap: Permet le retour à la ligne
            gap: Espacement entre éléments
            items: Éléments flex avec leurs propriétés
        """
        super().__init__(**kwargs)
        
        self.direction = direction
        self.justify = justify
        self.align = align
        self.wrap = wrap
        self.gap = gap
        self.items = items or []
        
        # Ajouter classes CSS
        self.add_css_class(f'tc-flex-{direction}')
        self.add_css_class(f'tc-flex-justify-{justify}')
        self.add_css_class(f'tc-flex-align-{align}')
        self.add_css_class(f'tc-flex-gap-{gap}')
        if self.wrap:
            self.add_css_class('tc-flex-wrap')
    
    def add_item(self, content: str, flex_grow: int = 0, flex_shrink: int = 1,
                 flex_basis: str = "auto", align_self: str = None) -> 'Flex':
        """Ajoute un élément flex"""
        self.items.append({
            'content': content,
            'flex_grow': flex_grow,
            'flex_shrink': flex_shrink,
            'flex_basis': flex_basis,
            'align_self': align_self
        })
        return self
    
    def render(self) -> str:
        """Rend le conteneur flex"""
        items_html = ""
        
        for item in self.items:
            # Styles flex
            flex_styles = []
            
            if item.get('flex_grow', 0) > 0:
                flex_styles.append(f"flex-grow: {item['flex_grow']}")
            if item.get('flex_shrink', 1) != 1:
                flex_styles.append(f"flex-shrink: {item['flex_shrink']}")
            if item.get('flex_basis', 'auto') != 'auto':
                flex_styles.append(f"flex-basis: {item['flex_basis']}")
            if item.get('align_self'):
                flex_styles.append(f"align-self: {item['align_self']}")
            
            style_attr = f'style="{"; ".join(flex_styles)}"' if flex_styles else ''
            
            items_html += f'''
                <div class="tc-flex-item" {style_attr}>
                    {item['content']}
                </div>
            '''
        
        return f'''
            <div class="{self.get_css_classes()}" 
                 id="{self.id}" 
                 style="{self.get_inline_styles()}">
                {items_html}
            </div>
        '''


class Section(BaseComponent):
    """
    Section de contenu avec en-tête et espacement
    """
    
    def __init__(self,
                 title: str = "",
                 subtitle: str = "",
                 content: str = "",
                 spacing: str = "normal",
                 background: str = "transparent",
                 **kwargs):
        """
        Initialise la section
        
        Args:
            title: Titre de la section
            subtitle: Sous-titre
            content: Contenu de la section
            spacing: Espacement vertical (tight, normal, loose)
            background: Couleur de fond
        """
        super().__init__(**kwargs)
        
        self.title = title
        self.subtitle = subtitle
        self.content = content
        self.spacing = spacing
        self.background = background
        
        self.add_css_class(f'tc-section-spacing-{spacing}')
    
    def render(self) -> str:
        """Rend la section"""
        # En-tête
        header_html = ""
        if self.title or self.subtitle:
            title_html = f'<h2 class="tc-section-title">{self.title}</h2>' if self.title else ''
            subtitle_html = f'<p class="tc-section-subtitle">{self.subtitle}</p>' if self.subtitle else ''
            header_html = f'''
                <div class="tc-section-header">
                    {title_html}
                    {subtitle_html}
                </div>
            '''
        
        # Contenu
        content_html = ""
        if self.content:
            content_html = f'<div class="tc-section-content">{self.content}</div>'
        
        # Style de fond
        style = self.get_inline_styles()
        if self.background != 'transparent':
            style += f'; background-color: {self.background}'
        
        return f'''
            <section class="{self.get_css_classes()}" 
                     id="{self.id}" 
                     style="{style}">
                {header_html}
                {content_html}
            </section>
        '''


class Sidebar(BaseComponent):
    """
    Barre latérale avec contenu et contrôles
    """
    
    def __init__(self,
                 position: str = "left",
                 width: str = "300px",
                 collapsible: bool = True,
                 collapsed: bool = False,
                 overlay: bool = False,
                 **kwargs):
        """
        Initialise la sidebar
        
        Args:
            position: Position (left, right)
            width: Largeur de la sidebar
            collapsible: Peut être réduite/étendue
            collapsed: État réduit par défaut
            overlay: Mode overlay (par-dessus le contenu)
        """
        super().__init__(**kwargs)
        
        self.position = position
        self.width = width
        self.collapsible = collapsible
        self.collapsed = collapsed
        self.overlay = overlay
        
        # Ajouter classes CSS
        self.add_css_class(f'tc-sidebar-{position}')
        if self.collapsible:
            self.add_css_class('tc-sidebar-collapsible')
        if self.collapsed:
            self.add_css_class('tc-sidebar-collapsed')
        if self.overlay:
            self.add_css_class('tc-sidebar-overlay')
    
    def toggle(self) -> 'Sidebar':
        """Bascule l'état réduit/étendu"""
        if self.collapsible:
            self.collapsed = not self.collapsed
            if self.collapsed:
                self.add_css_class('tc-sidebar-collapsed')
            else:
                self.remove_css_class('tc-sidebar-collapsed')
            self.trigger('toggle', self.collapsed)
        return self
    
    def render(self) -> str:
        """Rend la sidebar"""
        # Bouton de basculement
        toggle_button = ""
        if self.collapsible:
            toggle_icon = "chevron-left" if not self.collapsed else "chevron-right"
            if self.position == "right":
                toggle_icon = "chevron-right" if not self.collapsed else "chevron-left"
            
            toggle_button = f'''
                <button class="tc-sidebar-toggle" 
                        onclick="toggleSidebar('{self.id}')"
                        title="Basculer la sidebar">
                    <i class="tc-icon tc-icon-{toggle_icon}"></i>
                </button>
            '''
        
        # Style de largeur
        style = self.get_inline_styles()
        if not self.collapsed:
            style += f'; width: {self.width}'
        
        return f'''
            <aside class="{self.get_css_classes()}" 
                   id="{self.id}" 
                   style="{style}">
                
                {toggle_button}
                
                <div class="tc-sidebar-content">
                    {self.props.get('content', '')}
                </div>
            </aside>
        '''


class Header(BaseComponent):
    """
    En-tête de page avec navigation
    """
    
    def __init__(self,
                 title: str = "",
                 logo: str = "",
                 navigation: Optional[List[Dict[str, str]]] = None,
                 sticky: bool = True,
                 **kwargs):
        """
        Initialise l'en-tête
        
        Args:
            title: Titre du site/application
            logo: URL ou chemin du logo
            navigation: Éléments de navigation
            sticky: Reste collé en haut lors du scroll
        """
        super().__init__(**kwargs)
        
        self.title = title
        self.logo = logo
        self.navigation = navigation or []
        self.sticky = sticky
        
        if self.sticky:
            self.add_css_class('tc-header-sticky')
    
    def add_nav_item(self, text: str, href: str, active: bool = False) -> 'Header':
        """Ajoute un élément de navigation"""
        self.navigation.append({
            'text': text,
            'href': href,
            'active': active
        })
        return self
    
    def render(self) -> str:
        """Rend l'en-tête"""
        # Logo et titre
        brand_html = ""
        if self.logo or self.title:
            logo_html = f'<img src="{self.logo}" alt="Logo" class="tc-header-logo">' if self.logo else ''
            title_html = f'<span class="tc-header-title">{self.title}</span>' if self.title else ''
            brand_html = f'''
                <div class="tc-header-brand">
                    {logo_html}
                    {title_html}
                </div>
            '''
        
        # Navigation
        nav_html = ""
        if self.navigation:
            nav_items = ""
            for item in self.navigation:
                active_class = "tc-nav-active" if item.get('active') else ""
                nav_items += f'''
                    <li class="tc-nav-item">
                        <a href="{item['href']}" class="tc-nav-link {active_class}">
                            {item['text']}
                        </a>
                    </li>
                '''
            
            nav_html = f'''
                <nav class="tc-header-nav">
                    <ul class="tc-nav-list">
                        {nav_items}
                    </ul>
                </nav>
            '''
        
        return f'''
            <header class="{self.get_css_classes()}" 
                    id="{self.id}" 
                    style="{self.get_inline_styles()}">
                
                <div class="tc-header-container">
                    {brand_html}
                    {nav_html}
                </div>
            </header>
        '''


class Footer(BaseComponent):
    """
    Pied de page avec liens et informations
    """
    
    def __init__(self,
                 copyright: str = "",
                 links: Optional[List[Dict[str, str]]] = None,
                 social_links: Optional[List[Dict[str, str]]] = None,
                 **kwargs):
        """
        Initialise le pied de page
        
        Args:
            copyright: Texte de copyright
            links: Liens du footer
            social_links: Liens sociaux avec icônes
        """
        super().__init__(**kwargs)
        
        self.copyright = copyright
        self.links = links or []
        self.social_links = social_links or []
    
    def render(self) -> str:
        """Rend le pied de page"""
        # Liens principaux
        links_html = ""
        if self.links:
            link_items = ""
            for link in self.links:
                link_items += f'''
                    <li class="tc-footer-link-item">
                        <a href="{link['href']}" class="tc-footer-link">
                            {link['text']}
                        </a>
                    </li>
                '''
            
            links_html = f'''
                <div class="tc-footer-links">
                    <ul class="tc-footer-link-list">
                        {link_items}
                    </ul>
                </div>
            '''
        
        # Liens sociaux
        social_html = ""
        if self.social_links:
            social_items = ""
            for social in self.social_links:
                icon = social.get('icon', 'link')
                social_items += f'''
                    <li class="tc-social-item">
                        <a href="{social['href']}" 
                           class="tc-social-link"
                           title="{social['text']}"
                           target="_blank">
                            <i class="tc-icon tc-icon-{icon}"></i>
                        </a>
                    </li>
                '''
            
            social_html = f'''
                <div class="tc-footer-social">
                    <ul class="tc-social-list">
                        {social_items}
                    </ul>
                </div>
            '''
        
        # Copyright
        copyright_html = ""
        if self.copyright:
            copyright_html = f'<div class="tc-footer-copyright">{self.copyright}</div>'
        
        return f'''
            <footer class="{self.get_css_classes()}" 
                    id="{self.id}" 
                    style="{self.get_inline_styles()}">
                
                <div class="tc-footer-container">
                    {links_html}
                    {social_html}
                    {copyright_html}
                </div>
            </footer>
        '''
