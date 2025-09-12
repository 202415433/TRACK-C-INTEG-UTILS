# ===========================================
# File: shared/styles/css_generator.py
# Purpose: Générateur CSS pour composants Track-C
# ===========================================

from typing import Dict, List, Any
from .theme import Theme, default_theme


class CSSGenerator:
    """Générateur CSS pour les composants Track-C"""
    
    def __init__(self, theme: Theme = None):
        self.theme = theme or default_theme
        
    def generate_component_css(self) -> str:
        """Génère le CSS complet pour tous les composants"""
        css_parts = [
            self.theme.generate_css_root(),
            self._generate_base_styles(),
            self._generate_component_styles(),
            self._generate_utility_classes()
        ]
        
        return "\n\n".join(css_parts)
    
    def _generate_base_styles(self) -> str:
        """Styles de base"""
        return """
/* Styles de base Track-C */
* {
  box-sizing: border-box;
}

.tc-component {
  font-family: var(--tc-font-family-sans);
  font-size: var(--tc-font-size-base);
  line-height: var(--tc-line-height-normal);
  color: var(--tc-color-text-primary);
}

.tc-hidden { display: none !important; }
.tc-disabled { opacity: 0.6; pointer-events: none; }
"""
    
    def _generate_component_styles(self) -> str:
        """Styles des composants"""
        return """
/* Boutons */
.tc-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--tc-spacing-2);
  padding: var(--tc-spacing-3) var(--tc-spacing-4);
  border: 1px solid transparent;
  border-radius: var(--tc-radius-md);
  font-weight: var(--tc-font-weight-medium);
  text-decoration: none;
  cursor: pointer;
  transition: var(--tc-transition-colors);
}

.tc-btn-primary {
  background-color: var(--tc-color-primary);
  color: var(--tc-color-white);
  border-color: var(--tc-color-primary);
}

.tc-btn-primary:hover {
  background-color: var(--tc-color-primary-dark);
  border-color: var(--tc-color-primary-dark);
}

/* Formulaires */
.tc-input, .tc-textarea {
  width: 100%;
  padding: var(--tc-spacing-3);
  border: 1px solid var(--tc-color-border);
  border-radius: var(--tc-radius-md);
  font-size: var(--tc-font-size-base);
  transition: var(--tc-transition-colors);
}

.tc-input:focus, .tc-textarea:focus {
  outline: none;
  border-color: var(--tc-color-primary);
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
}

/* Cartes */
.tc-card {
  background-color: var(--tc-color-card);
  border: 1px solid var(--tc-color-border);
  border-radius: var(--tc-radius-lg);
  overflow: hidden;
}

.tc-card-elevation-1 { box-shadow: var(--tc-shadow-sm); }
.tc-card-elevation-2 { box-shadow: var(--tc-shadow-base); }
.tc-card-elevation-3 { box-shadow: var(--tc-shadow-md); }
.tc-card-elevation-4 { box-shadow: var(--tc-shadow-lg); }

/* Alertes */
.tc-alert {
  display: flex;
  align-items: flex-start;
  gap: var(--tc-spacing-3);
  padding: var(--tc-spacing-4);
  border-radius: var(--tc-radius-md);
  border: 1px solid;
}

.tc-alert-info {
  background-color: rgba(6, 182, 212, 0.1);
  border-color: var(--tc-color-info);
  color: var(--tc-color-info-dark);
}

.tc-alert-success {
  background-color: rgba(16, 185, 129, 0.1);
  border-color: var(--tc-color-success);
  color: var(--tc-color-success-dark);
}
"""
    
    def _generate_utility_classes(self) -> str:
        """Classes utilitaires"""
        return """
/* Utilitaires d'espacement */
.tc-p-0 { padding: var(--tc-spacing-0); }
.tc-p-1 { padding: var(--tc-spacing-1); }
.tc-p-2 { padding: var(--tc-spacing-2); }
.tc-p-3 { padding: var(--tc-spacing-3); }
.tc-p-4 { padding: var(--tc-spacing-4); }

.tc-m-0 { margin: var(--tc-spacing-0); }
.tc-m-1 { margin: var(--tc-spacing-1); }
.tc-m-2 { margin: var(--tc-spacing-2); }
.tc-m-3 { margin: var(--tc-spacing-3); }
.tc-m-4 { margin: var(--tc-spacing-4); }

/* Utilitaires de texte */
.tc-text-center { text-align: center; }
.tc-text-left { text-align: left; }
.tc-text-right { text-align: right; }

.tc-font-bold { font-weight: var(--tc-font-weight-bold); }
.tc-font-medium { font-weight: var(--tc-font-weight-medium); }
.tc-font-normal { font-weight: var(--tc-font-weight-normal); }

/* Utilitaires de couleur */
.tc-text-primary { color: var(--tc-color-text-primary); }
.tc-text-secondary { color: var(--tc-color-text-secondary); }
.tc-text-muted { color: var(--tc-color-text-muted); }
"""


class ComponentStyler:
    """Styleur pour composants individuels"""
    
    def __init__(self, theme: Theme = None):
        self.theme = theme or default_theme
    
    def style_button(self, variant: str = "primary") -> Dict[str, str]:
        """Styles pour boutons"""
        base_styles = {
            'display': 'inline-flex',
            'align-items': 'center',
            'padding': '0.75rem 1rem',
            'border-radius': '0.375rem',
            'font-weight': '500',
            'cursor': 'pointer',
            'transition': 'all 150ms ease'
        }
        
        variant_styles = {
            'primary': {
                'background-color': self.theme.get_color('primary'),
                'color': self.theme.get_color('white'),
                'border': f"1px solid {self.theme.get_color('primary')}"
            },
            'secondary': {
                'background-color': self.theme.get_color('secondary'),
                'color': self.theme.get_color('white'),
                'border': f"1px solid {self.theme.get_color('secondary')}"
            }
        }
        
        base_styles.update(variant_styles.get(variant, variant_styles['primary']))
        return base_styles
