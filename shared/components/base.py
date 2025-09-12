# ===========================================
# File: shared/components/base.py
# Purpose: Classe de base pour tous les composants UI
# ===========================================

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
import uuid
from datetime import datetime


class BaseComponent(ABC):
    """
    Classe de base pour tous les composants UI Track-C
    
    Fournit:
    - Gestion des propriétés communes
    - Système de thèmes cohérent
    - Validation des données
    - Événements et callbacks
    """
    
    def __init__(self, 
                 component_id: Optional[str] = None,
                 css_classes: Optional[List[str]] = None,
                 theme: Optional[Dict[str, str]] = None,
                 **kwargs):
        """
        Initialise le composant de base
        
        Args:
            component_id: ID unique du composant
            css_classes: Classes CSS additionnelles
            theme: Thème personnalisé
            **kwargs: Propriétés additionnelles
        """
        self.id = component_id or f"tc-{uuid.uuid4().hex[:8]}"
        self.css_classes = css_classes or []
        self.theme = theme or self._get_default_theme()
        self.props = kwargs
        self.created_at = datetime.now()
        self.is_visible = True
        self.is_disabled = False
        self.callbacks = {}
        
    def _get_default_theme(self) -> Dict[str, str]:
        """Retourne le thème par défaut Track-C"""
        return {
            'primary': '#2563eb',
            'secondary': '#64748b',
            'success': '#10b981', 
            'warning': '#f59e0b',
            'error': '#ef4444',
            'background': '#ffffff',
            'surface': '#f8fafc',
            'text': '#1e293b',
            'border': '#e2e8f0',
            'shadow': '0 1px 3px 0 rgba(0, 0, 0, 0.1)'
        }
    
    def add_css_class(self, css_class: str) -> 'BaseComponent':
        """Ajoute une classe CSS"""
        if css_class not in self.css_classes:
            self.css_classes.append(css_class)
        return self
    
    def remove_css_class(self, css_class: str) -> 'BaseComponent':
        """Supprime une classe CSS"""
        if css_class in self.css_classes:
            self.css_classes.remove(css_class)
        return self
    
    def set_theme_color(self, color_name: str, color_value: str) -> 'BaseComponent':
        """Définit une couleur du thème"""
        self.theme[color_name] = color_value
        return self
    
    def show(self) -> 'BaseComponent':
        """Affiche le composant"""
        self.is_visible = True
        return self
    
    def hide(self) -> 'BaseComponent':
        """Cache le composant"""
        self.is_visible = False
        return self
    
    def enable(self) -> 'BaseComponent':
        """Active le composant"""
        self.is_disabled = False
        return self
    
    def disable(self) -> 'BaseComponent':
        """Désactive le composant"""
        self.is_disabled = True
        return self
    
    def on(self, event: str, callback) -> 'BaseComponent':
        """Attache un callback à un événement"""
        if event not in self.callbacks:
            self.callbacks[event] = []
        self.callbacks[event].append(callback)
        return self
    
    def trigger(self, event: str, *args, **kwargs):
        """Déclenche un événement"""
        if event in self.callbacks:
            for callback in self.callbacks[event]:
                callback(self, *args, **kwargs)
    
    def get_css_classes(self) -> str:
        """Retourne les classes CSS formatées"""
        base_classes = ['tc-component', f'tc-{self.__class__.__name__.lower()}']
        all_classes = base_classes + self.css_classes
        
        if not self.is_visible:
            all_classes.append('tc-hidden')
        if self.is_disabled:
            all_classes.append('tc-disabled')
            
        return ' '.join(all_classes)
    
    def get_inline_styles(self) -> str:
        """Retourne les styles inline basés sur le thème"""
        styles = []
        
        if not self.is_visible:
            styles.append('display: none')
            
        return '; '.join(styles)
    
    def validate(self) -> Dict[str, Any]:
        """
        Valide le composant
        
        Returns:
            Dict avec 'valid' (bool) et 'errors' (list)
        """
        return {
            'valid': True,
            'errors': []
        }
    
    @abstractmethod
    def render(self) -> str:
        """
        Rend le composant en HTML
        
        Returns:
            HTML string du composant
        """
        pass
    
    def to_dict(self) -> Dict[str, Any]:
        """Sérialise le composant en dictionnaire"""
        return {
            'id': self.id,
            'type': self.__class__.__name__,
            'css_classes': self.css_classes,
            'theme': self.theme,
            'props': self.props,
            'is_visible': self.is_visible,
            'is_disabled': self.is_disabled,
            'created_at': self.created_at.isoformat()
        }
    
    def __str__(self) -> str:
        return f"{self.__class__.__name__}(id='{self.id}')"
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id='{self.id}', visible={self.is_visible})"


class ComponentBuilder:
    """
    Builder pattern pour créer des composants de manière fluide
    """
    
    def __init__(self, component_class):
        self.component_class = component_class
        self.config = {}
    
    def with_id(self, component_id: str):
        self.config['component_id'] = component_id
        return self
    
    def with_classes(self, *css_classes):
        self.config['css_classes'] = list(css_classes)
        return self
    
    def with_theme(self, theme: Dict[str, str]):
        self.config['theme'] = theme
        return self
    
    def with_props(self, **props):
        self.config.update(props)
        return self
    
    def build(self):
        return self.component_class(**self.config)
