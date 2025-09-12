# ===========================================
# File: shared/styles/utilities.py
# Purpose: Classes utilitaires CSS
# ===========================================

from typing import Dict, List


class UtilityClasses:
    """Générateur de classes utilitaires CSS"""
    
    @staticmethod
    def generate_spacing_utilities() -> str:
        """Génère les utilitaires d'espacement"""
        spacing_values = {
            '0': '0',
            '1': '0.25rem',
            '2': '0.5rem', 
            '3': '0.75rem',
            '4': '1rem',
            '5': '1.25rem',
            '6': '1.5rem',
            '8': '2rem'
        }
        
        css = ""
        
        # Padding
        for name, value in spacing_values.items():
            css += f".tc-p-{name} {{ padding: {value}; }}\n"
            css += f".tc-px-{name} {{ padding-left: {value}; padding-right: {value}; }}\n"
            css += f".tc-py-{name} {{ padding-top: {value}; padding-bottom: {value}; }}\n"
            css += f".tc-pt-{name} {{ padding-top: {value}; }}\n"
            css += f".tc-pr-{name} {{ padding-right: {value}; }}\n"
            css += f".tc-pb-{name} {{ padding-bottom: {value}; }}\n"
            css += f".tc-pl-{name} {{ padding-left: {value}; }}\n"
        
        # Margin
        for name, value in spacing_values.items():
            css += f".tc-m-{name} {{ margin: {value}; }}\n"
            css += f".tc-mx-{name} {{ margin-left: {value}; margin-right: {value}; }}\n"
            css += f".tc-my-{name} {{ margin-top: {value}; margin-bottom: {value}; }}\n"
            css += f".tc-mt-{name} {{ margin-top: {value}; }}\n"
            css += f".tc-mr-{name} {{ margin-right: {value}; }}\n"
            css += f".tc-mb-{name} {{ margin-bottom: {value}; }}\n"
            css += f".tc-ml-{name} {{ margin-left: {value}; }}\n"
        
        return css
    
    @staticmethod
    def generate_text_utilities() -> str:
        """Génère les utilitaires de texte"""
        return """
/* Alignement du texte */
.tc-text-left { text-align: left; }
.tc-text-center { text-align: center; }
.tc-text-right { text-align: right; }
.tc-text-justify { text-align: justify; }

/* Tailles de police */
.tc-text-xs { font-size: var(--tc-font-size-xs); }
.tc-text-sm { font-size: var(--tc-font-size-sm); }
.tc-text-base { font-size: var(--tc-font-size-base); }
.tc-text-lg { font-size: var(--tc-font-size-lg); }
.tc-text-xl { font-size: var(--tc-font-size-xl); }
.tc-text-2xl { font-size: var(--tc-font-size-2xl); }

/* Poids de police */
.tc-font-light { font-weight: var(--tc-font-weight-light); }
.tc-font-normal { font-weight: var(--tc-font-weight-normal); }
.tc-font-medium { font-weight: var(--tc-font-weight-medium); }
.tc-font-semibold { font-weight: var(--tc-font-weight-semibold); }
.tc-font-bold { font-weight: var(--tc-font-weight-bold); }

/* Couleurs de texte */
.tc-text-primary { color: var(--tc-color-text-primary); }
.tc-text-secondary { color: var(--tc-color-text-secondary); }
.tc-text-muted { color: var(--tc-color-text-muted); }
.tc-text-white { color: var(--tc-color-white); }
.tc-text-success { color: var(--tc-color-success); }
.tc-text-warning { color: var(--tc-color-warning); }
.tc-text-error { color: var(--tc-color-error); }
"""
    
    @staticmethod
    def generate_layout_utilities() -> str:
        """Génère les utilitaires de mise en page"""
        return """
/* Display */
.tc-block { display: block; }
.tc-inline { display: inline; }
.tc-inline-block { display: inline-block; }
.tc-flex { display: flex; }
.tc-inline-flex { display: inline-flex; }
.tc-grid { display: grid; }
.tc-hidden { display: none; }

/* Flexbox */
.tc-flex-row { flex-direction: row; }
.tc-flex-col { flex-direction: column; }
.tc-flex-wrap { flex-wrap: wrap; }
.tc-flex-nowrap { flex-wrap: nowrap; }

.tc-justify-start { justify-content: flex-start; }
.tc-justify-center { justify-content: center; }
.tc-justify-end { justify-content: flex-end; }
.tc-justify-between { justify-content: space-between; }
.tc-justify-around { justify-content: space-around; }

.tc-items-start { align-items: flex-start; }
.tc-items-center { align-items: center; }
.tc-items-end { align-items: flex-end; }
.tc-items-stretch { align-items: stretch; }

/* Largeurs */
.tc-w-full { width: 100%; }
.tc-w-auto { width: auto; }
.tc-w-1/2 { width: 50%; }
.tc-w-1/3 { width: 33.333333%; }
.tc-w-2/3 { width: 66.666667%; }
.tc-w-1/4 { width: 25%; }
.tc-w-3/4 { width: 75%; }

/* Hauteurs */
.tc-h-full { height: 100%; }
.tc-h-auto { height: auto; }
.tc-h-screen { height: 100vh; }
"""
