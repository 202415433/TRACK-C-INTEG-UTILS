# ===========================================
# File: shared/styles/__init__.py
# Purpose: Système de styles Track-C
# ===========================================

"""
Système de styles complet pour Track-C Integration

Modules disponibles:
- theme: Gestionnaire de thème global avec couleurs et variables CSS
- css_generator: Générateur de CSS pour les composants
- utilities: Classes utilitaires CSS
- animations: Animations et transitions
"""

from .theme import Theme, ColorScheme, default_theme, dark_theme
from .css_generator import CSSGenerator, ComponentStyler
from .utilities import UtilityClasses
from .animations import AnimationLibrary

__all__ = [
    # Thème
    'Theme',
    'ColorScheme', 
    'default_theme',
    'dark_theme',
    
    # Génération CSS
    'CSSGenerator',
    'ComponentStyler',
    
    # Utilitaires
    'UtilityClasses',
    
    # Animations
    'AnimationLibrary'
]

# Version du système de styles
__version__ = "1.0.0"

# Configuration par défaut
DEFAULT_CONFIG = {
    'theme': 'light',
    'prefix': 'tc-',
    'generate_utilities': True,
    'include_animations': True,
    'minify_css': False
}
