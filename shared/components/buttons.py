# ===========================================
# File: shared/components/buttons.py
# Purpose: Composants boutons avec styles cohérents
# ===========================================

from typing import Dict, Any, Optional, List, Callable
from .base import BaseComponent


class Button(BaseComponent):
    """
    Composant bouton moderne avec variantes de style
    
    Variantes:
    - primary: Bouton principal (bleu)
    - secondary: Bouton secondaire (gris)
    - success: Bouton de succès (vert)
    - warning: Bouton d'avertissement (orange)
    - danger: Bouton de danger (rouge)
    - ghost: Bouton transparent
    - link: Style de lien
    """
    
    def __init__(self,
                 text: str = "Button",
                 variant: str = "primary",
                 size: str = "medium",
                 icon: Optional[str] = None,
                 icon_position: str = "left",
                 loading: bool = False,
                 full_width: bool = False,
                 onclick: Optional[str] = None,
                 **kwargs):
        """
        Initialise le bouton
        
        Args:
            text: Texte du bouton
            variant: Variante de style (primary, secondary, success, warning, danger, ghost, link)
            size: Taille (small, medium, large)
            icon: Icône à afficher
            icon_position: Position de l'icône (left, right)
            loading: État de chargement
            full_width: Bouton pleine largeur
            onclick: Fonction JavaScript à exécuter
        """
        super().__init__(**kwargs)
        
        self.text = text
        self.variant = variant
        self.size = size
        self.icon = icon
        self.icon_position = icon_position
        self.loading = loading
        self.full_width = full_width
        self.onclick = onclick
        
        # Ajouter les classes CSS appropriées
        self.add_css_class(f'tc-btn-{variant}')
        self.add_css_class(f'tc-btn-{size}')
        
        if self.full_width:
            self.add_css_class('tc-btn-full')
        if self.loading:
            self.add_css_class('tc-btn-loading')
    
    def set_loading(self, loading: bool) -> 'Button':
        """Active/désactive l'état de chargement"""
        self.loading = loading
        if loading:
            self.add_css_class('tc-btn-loading')
            self.disable()
        else:
            self.remove_css_class('tc-btn-loading')
            self.enable()
        return self
    
    def set_variant(self, variant: str) -> 'Button':
        """Change la variante du bouton"""
        # Supprimer l'ancienne variante
        self.remove_css_class(f'tc-btn-{self.variant}')
        # Ajouter la nouvelle
        self.variant = variant
        self.add_css_class(f'tc-btn-{variant}')
        return self
    
    def render(self) -> str:
        """Rend le bouton en HTML"""
        # Attributs
        disabled_attr = 'disabled' if self.is_disabled or self.loading else ''
        onclick_attr = f'onclick="{self.onclick}"' if self.onclick and not self.is_disabled else ''
        
        # Icône
        icon_html = ""
        if self.icon and not self.loading:
            icon_class = f"tc-icon tc-icon-{self.icon}"
            icon_html = f'<i class="{icon_class}"></i>'
        
        # Indicateur de chargement
        loading_html = ""
        if self.loading:
            loading_html = '<span class="tc-spinner"></span>'
        
        # Contenu du bouton
        content_parts = []
        
        if self.loading:
            content_parts.append(loading_html)
        elif self.icon:
            if self.icon_position == 'left':
                content_parts.extend([icon_html, f'<span>{self.text}</span>'])
            else:
                content_parts.extend([f'<span>{self.text}</span>', icon_html])
        else:
            content_parts.append(f'<span>{self.text}</span>')
        
        content = ''.join(content_parts)
        
        return f'''
            <button class="{self.get_css_classes()}" 
                    id="{self.id}"
                    type="button"
                    {disabled_attr}
                    {onclick_attr}
                    style="{self.get_inline_styles()}">
                {content}
            </button>
        '''


class ButtonGroup(BaseComponent):
    """
    Groupe de boutons avec styles cohérents
    """
    
    def __init__(self,
                 buttons: Optional[List[Button]] = None,
                 orientation: str = "horizontal",
                 spacing: str = "normal",
                 **kwargs):
        """
        Initialise le groupe de boutons
        
        Args:
            buttons: Liste des boutons
            orientation: Orientation (horizontal, vertical)
            spacing: Espacement (tight, normal, loose)
        """
        super().__init__(**kwargs)
        
        self.buttons = buttons or []
        self.orientation = orientation
        self.spacing = spacing
        
        # Ajouter les classes CSS
        self.add_css_class(f'tc-btn-group-{orientation}')
        self.add_css_class(f'tc-btn-group-{spacing}')
    
    def add_button(self, button: Button) -> 'ButtonGroup':
        """Ajoute un bouton au groupe"""
        self.buttons.append(button)
        return self
    
    def remove_button(self, button_id: str) -> 'ButtonGroup':
        """Supprime un bouton par son ID"""
        self.buttons = [btn for btn in self.buttons if btn.id != button_id]
        return self
    
    def get_button(self, button_id: str) -> Optional[Button]:
        """Récupère un bouton par son ID"""
        for button in self.buttons:
            if button.id == button_id:
                return button
        return None
    
    def disable_all(self) -> 'ButtonGroup':
        """Désactive tous les boutons"""
        for button in self.buttons:
            button.disable()
        return self
    
    def enable_all(self) -> 'ButtonGroup':
        """Active tous les boutons"""
        for button in self.buttons:
            button.enable()
        return self
    
    def render(self) -> str:
        """Rend le groupe de boutons"""
        buttons_html = ""
        for button in self.buttons:
            buttons_html += button.render()
        
        return f'''
            <div class="{self.get_css_classes()}" 
                 id="{self.id}" 
                 style="{self.get_inline_styles()}">
                {buttons_html}
            </div>
        '''


class IconButton(Button):
    """
    Bouton avec icône uniquement (sans texte)
    """
    
    def __init__(self,
                 icon: str,
                 tooltip: str = "",
                 **kwargs):
        """
        Initialise le bouton icône
        
        Args:
            icon: Nom de l'icône
            tooltip: Texte d'info-bulle
        """
        super().__init__(text="", icon=icon, **kwargs)
        self.tooltip = tooltip
        self.add_css_class('tc-btn-icon-only')
    
    def render(self) -> str:
        """Rend le bouton icône"""
        # Attributs
        disabled_attr = 'disabled' if self.is_disabled or self.loading else ''
        onclick_attr = f'onclick="{self.onclick}"' if self.onclick and not self.is_disabled else ''
        tooltip_attr = f'title="{self.tooltip}"' if self.tooltip else ''
        
        # Contenu
        if self.loading:
            content = '<span class="tc-spinner"></span>'
        else:
            content = f'<i class="tc-icon tc-icon-{self.icon}"></i>'
        
        return f'''
            <button class="{self.get_css_classes()}" 
                    id="{self.id}"
                    type="button"
                    {disabled_attr}
                    {onclick_attr}
                    {tooltip_attr}
                    style="{self.get_inline_styles()}">
                {content}
            </button>
        '''


class ToggleButton(Button):
    """
    Bouton à bascule (on/off)
    """
    
    def __init__(self,
                 active: bool = False,
                 active_text: str = "ON",
                 inactive_text: str = "OFF",
                 **kwargs):
        """
        Initialise le bouton à bascule
        
        Args:
            active: État actif par défaut
            active_text: Texte quand actif
            inactive_text: Texte quand inactif
        """
        super().__init__(**kwargs)
        
        self.active = active
        self.active_text = active_text
        self.inactive_text = inactive_text
        
        self.add_css_class('tc-btn-toggle')
        if self.active:
            self.add_css_class('tc-btn-toggle-active')
    
    def toggle(self) -> 'ToggleButton':
        """Bascule l'état du bouton"""
        self.active = not self.active
        
        if self.active:
            self.add_css_class('tc-btn-toggle-active')
        else:
            self.remove_css_class('tc-btn-toggle-active')
        
        self.trigger('toggle', self.active)
        return self
    
    def set_active(self, active: bool) -> 'ToggleButton':
        """Définit l'état actif"""
        if self.active != active:
            self.toggle()
        return self
    
    def render(self) -> str:
        """Rend le bouton à bascule"""
        current_text = self.active_text if self.active else self.inactive_text
        
        # Attributs
        disabled_attr = 'disabled' if self.is_disabled else ''
        onclick_func = f"toggleButton('{self.id}')"
        onclick_attr = f'onclick="{onclick_func}"' if not self.is_disabled else ''
        
        # Icône d'état
        state_icon = "check" if self.active else "times"
        icon_html = f'<i class="tc-icon tc-icon-{state_icon}"></i>'
        
        return f'''
            <button class="{self.get_css_classes()}" 
                    id="{self.id}"
                    type="button"
                    {disabled_attr}
                    {onclick_attr}
                    style="{self.get_inline_styles()}">
                {icon_html}
                <span>{current_text}</span>
            </button>
        '''


class SplitButton(BaseComponent):
    """
    Bouton divisé avec action principale et menu déroulant
    """
    
    def __init__(self,
                 main_text: str = "Action",
                 main_onclick: Optional[str] = None,
                 dropdown_items: Optional[List[Dict[str, str]]] = None,
                 variant: str = "primary",
                 **kwargs):
        """
        Initialise le bouton divisé
        
        Args:
            main_text: Texte de l'action principale
            main_onclick: Fonction de l'action principale
            dropdown_items: Items du menu déroulant
            variant: Variante de style
        """
        super().__init__(**kwargs)
        
        self.main_text = main_text
        self.main_onclick = main_onclick
        self.dropdown_items = dropdown_items or []
        self.variant = variant
        
        self.add_css_class(f'tc-split-btn-{variant}')
    
    def add_dropdown_item(self, text: str, onclick: str, icon: str = None) -> 'SplitButton':
        """Ajoute un item au menu déroulant"""
        self.dropdown_items.append({
            'text': text,
            'onclick': onclick,
            'icon': icon
        })
        return self
    
    def render(self) -> str:
        """Rend le bouton divisé"""
        # Bouton principal
        main_disabled = 'disabled' if self.is_disabled else ''
        main_onclick = f'onclick="{self.main_onclick}"' if self.main_onclick and not self.is_disabled else ''
        
        # Menu déroulant
        dropdown_html = ""
        for item in self.dropdown_items:
            icon_html = f'<i class="tc-icon tc-icon-{item["icon"]}"></i>' if item.get('icon') else ''
            dropdown_html += f'''
                <li class="tc-dropdown-item" onclick="{item['onclick']}">
                    {icon_html}
                    <span>{item['text']}</span>
                </li>
            '''
        
        return f'''
            <div class="{self.get_css_classes()}" 
                 id="{self.id}" 
                 style="{self.get_inline_styles()}">
                
                <button class="tc-split-btn-main" 
                        {main_disabled}
                        {main_onclick}>
                    {self.main_text}
                </button>
                
                <button class="tc-split-btn-dropdown" 
                        {main_disabled}
                        onclick="toggleSplitDropdown('{self.id}')">
                    <i class="tc-icon tc-icon-chevron-down"></i>
                </button>
                
                <ul class="tc-split-dropdown" id="{self.id}-dropdown">
                    {dropdown_html}
                </ul>
            </div>
        '''
