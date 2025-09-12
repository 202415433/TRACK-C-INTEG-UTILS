# ===========================================
# File: shared/styles/theme.py
# Purpose: Système de thème global Track-C
# ===========================================

from typing import Dict, Any, Optional
from enum import Enum


class ColorScheme(Enum):
    """Schémas de couleurs disponibles"""
    LIGHT = "light"
    DARK = "dark"
    AUTO = "auto"


class Theme:
    """
    Gestionnaire de thème global pour Track-C
    
    Fournit:
    - Palette de couleurs cohérente
    - Variables CSS personnalisables
    - Support thème sombre/clair
    - Utilitaires de style
    """
    
    # Palette de couleurs principale
    COLORS = {
        # Couleurs primaires
        "primary": "#2563eb",
        "primary-light": "#3b82f6", 
        "primary-dark": "#1d4ed8",
        
        # Couleurs secondaires
        "secondary": "#64748b",
        "secondary-light": "#94a3b8",
        "secondary-dark": "#475569",
        
        # Couleurs d'état
        "success": "#10b981",
        "success-light": "#34d399",
        "success-dark": "#059669",
        
        "warning": "#f59e0b",
        "warning-light": "#fbbf24",
        "warning-dark": "#d97706",
        
        "error": "#ef4444",
        "error-light": "#f87171",
        "error-dark": "#dc2626",
        
        "info": "#06b6d4",
        "info-light": "#22d3ee",
        "info-dark": "#0891b2",
        
        # Couleurs neutres
        "white": "#ffffff",
        "black": "#000000",
        "gray-50": "#f8fafc",
        "gray-100": "#f1f5f9",
        "gray-200": "#e2e8f0",
        "gray-300": "#cbd5e1",
        "gray-400": "#94a3b8",
        "gray-500": "#64748b",
        "gray-600": "#475569",
        "gray-700": "#334155",
        "gray-800": "#1e293b",
        "gray-900": "#0f172a",
        
        # Couleurs de fond
        "background": "#ffffff",
        "surface": "#f8fafc",
        "card": "#ffffff",
        
        # Couleurs de texte
        "text-primary": "#1e293b",
        "text-secondary": "#64748b",
        "text-muted": "#94a3b8",
        "text-inverse": "#ffffff",
        
        # Couleurs de bordure
        "border": "#e2e8f0",
        "border-light": "#f1f5f9",
        "border-dark": "#cbd5e1"
    }
    
    # Thème sombre
    DARK_COLORS = {
        "background": "#0f172a",
        "surface": "#1e293b",
        "card": "#334155",
        
        "text-primary": "#f8fafc",
        "text-secondary": "#cbd5e1",
        "text-muted": "#94a3b8",
        "text-inverse": "#1e293b",
        
        "border": "#334155",
        "border-light": "#475569",
        "border-dark": "#1e293b"
    }
    
    # Typographie
    TYPOGRAPHY = {
        "font-family-sans": "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
        "font-family-mono": "'JetBrains Mono', 'Fira Code', Consolas, monospace",
        
        "font-size-xs": "0.75rem",    # 12px
        "font-size-sm": "0.875rem",   # 14px
        "font-size-base": "1rem",     # 16px
        "font-size-lg": "1.125rem",   # 18px
        "font-size-xl": "1.25rem",    # 20px
        "font-size-2xl": "1.5rem",    # 24px
        "font-size-3xl": "1.875rem",  # 30px
        "font-size-4xl": "2.25rem",   # 36px
        
        "font-weight-light": "300",
        "font-weight-normal": "400",
        "font-weight-medium": "500",
        "font-weight-semibold": "600",
        "font-weight-bold": "700",
        
        "line-height-tight": "1.25",
        "line-height-normal": "1.5",
        "line-height-relaxed": "1.75"
    }
    
    # Espacements
    SPACING = {
        "0": "0",
        "1": "0.25rem",   # 4px
        "2": "0.5rem",    # 8px
        "3": "0.75rem",   # 12px
        "4": "1rem",      # 16px
        "5": "1.25rem",   # 20px
        "6": "1.5rem",    # 24px
        "8": "2rem",      # 32px
        "10": "2.5rem",   # 40px
        "12": "3rem",     # 48px
        "16": "4rem",     # 64px
        "20": "5rem",     # 80px
        "24": "6rem",     # 96px
        "32": "8rem",     # 128px
    }
    
    # Ombres
    SHADOWS = {
        "none": "none",
        "sm": "0 1px 2px 0 rgba(0, 0, 0, 0.05)",
        "base": "0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06)",
        "md": "0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)",
        "lg": "0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)",
        "xl": "0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04)",
        "2xl": "0 25px 50px -12px rgba(0, 0, 0, 0.25)",
        "inner": "inset 0 2px 4px 0 rgba(0, 0, 0, 0.06)"
    }
    
    # Rayons de bordure
    BORDER_RADIUS = {
        "none": "0",
        "sm": "0.125rem",   # 2px
        "base": "0.25rem",  # 4px
        "md": "0.375rem",   # 6px
        "lg": "0.5rem",     # 8px
        "xl": "0.75rem",    # 12px
        "2xl": "1rem",      # 16px
        "3xl": "1.5rem",    # 24px
        "full": "9999px"
    }
    
    # Transitions
    TRANSITIONS = {
        "none": "none",
        "all": "all 150ms cubic-bezier(0.4, 0, 0.2, 1)",
        "colors": "color 150ms cubic-bezier(0.4, 0, 0.2, 1), background-color 150ms cubic-bezier(0.4, 0, 0.2, 1), border-color 150ms cubic-bezier(0.4, 0, 0.2, 1)",
        "opacity": "opacity 150ms cubic-bezier(0.4, 0, 0.2, 1)",
        "shadow": "box-shadow 150ms cubic-bezier(0.4, 0, 0.2, 1)",
        "transform": "transform 150ms cubic-bezier(0.4, 0, 0.2, 1)"
    }
    
    def __init__(self, color_scheme: ColorScheme = ColorScheme.LIGHT):
        """Initialise le thème avec un schéma de couleurs"""
        self.color_scheme = color_scheme
        self.current_colors = self._get_colors_for_scheme(color_scheme)
    
    def _get_colors_for_scheme(self, scheme: ColorScheme) -> Dict[str, str]:
        """Retourne les couleurs pour un schéma donné"""
        base_colors = self.COLORS.copy()
        
        if scheme == ColorScheme.DARK:
            base_colors.update(self.DARK_COLORS)
        elif scheme == ColorScheme.AUTO:
            # Détection automatique basée sur les préférences système
            # Pour l'instant, utilise le thème clair par défaut
            pass
            
        return base_colors
    
    def set_color_scheme(self, scheme: ColorScheme):
        """Change le schéma de couleurs"""
        self.color_scheme = scheme
        self.current_colors = self._get_colors_for_scheme(scheme)
    
    def get_color(self, color_name: str) -> str:
        """Récupère une couleur par son nom"""
        return self.current_colors.get(color_name, color_name)
    
    def get_css_variables(self) -> str:
        """Génère les variables CSS pour le thème"""
        variables = []
        
        # Couleurs
        for name, value in self.current_colors.items():
            variables.append(f"--tc-color-{name}: {value};")
        
        # Typographie
        for name, value in self.TYPOGRAPHY.items():
            variables.append(f"--tc-{name}: {value};")
        
        # Espacements
        for name, value in self.SPACING.items():
            variables.append(f"--tc-spacing-{name}: {value};")
        
        # Ombres
        for name, value in self.SHADOWS.items():
            variables.append(f"--tc-shadow-{name}: {value};")
        
        # Rayons de bordure
        for name, value in self.BORDER_RADIUS.items():
            variables.append(f"--tc-radius-{name}: {value};")
        
        # Transitions
        for name, value in self.TRANSITIONS.items():
            variables.append(f"--tc-transition-{name}: {value};")
        
        return "\n  ".join(variables)
    
    def generate_css_root(self) -> str:
        """Génère le CSS :root avec toutes les variables"""
        return f"""
:root {{
  {self.get_css_variables()}
}}
"""
    
    def apply_to_component(self, component, styles: Dict[str, str]) -> Dict[str, str]:
        """Applique le thème à un composant avec des styles personnalisés"""
        themed_styles = {}
        
        for property_name, value in styles.items():
            # Remplacer les références aux couleurs du thème
            if value.startswith("$"):
                color_name = value[1:]  # Supprimer le $
                themed_styles[property_name] = self.get_color(color_name)
            else:
                themed_styles[property_name] = value
        
        return themed_styles
    
    @classmethod
    def create_custom_theme(cls, custom_colors: Dict[str, str] = None,
                          custom_typography: Dict[str, str] = None) -> 'Theme':
        """Crée un thème personnalisé"""
        theme = cls()
        
        if custom_colors:
            theme.current_colors.update(custom_colors)
        
        if custom_typography:
            theme.TYPOGRAPHY.update(custom_typography)
        
        return theme


# Instance de thème global par défaut
default_theme = Theme(ColorScheme.LIGHT)
dark_theme = Theme(ColorScheme.DARK)
