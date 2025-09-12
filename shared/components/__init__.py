# ===========================================
# File: shared/components/__init__.py
# Purpose: Composants UI partagés Track-C
# ===========================================

"""
Bibliothèque de composants UI partagés pour Track-C Integration

Composants disponibles:
- BaseComponent: Classe de base pour tous les composants
- Dropdown: Menus déroulants configurables
- FormField: Champs de formulaire avec validation
- Button: Boutons avec styles cohérents
- Card: Cartes de contenu
- Table: Tableaux de données
- Modal: Fenêtres modales
- Alert: Messages d'alerte
"""

from .base import BaseComponent
from .dropdown import Dropdown, MultiSelectDropdown
from .forms import FormField, FormGroup, ValidationForm
from .buttons import Button, ButtonGroup
from .cards import Card, InfoCard, StatCard
from .tables import Table, DataTable
from .modals import Modal, ConfirmModal
from .alerts import Alert, Toast
from .layout import Container, Grid, Flex

__all__ = [
    # Base
    'BaseComponent',
    
    # Form Components
    'Dropdown',
    'MultiSelectDropdown', 
    'FormField',
    'FormGroup',
    'ValidationForm',
    
    # Interactive Components
    'Button',
    'ButtonGroup',
    'Modal',
    'ConfirmModal',
    
    # Display Components
    'Card',
    'InfoCard', 
    'StatCard',
    'Table',
    'DataTable',
    'Alert',
    'Toast',
    
    # Layout Components
    'Container',
    'Grid',
    'Flex'
]

# Version des composants
__version__ = "1.0.0"

# Configuration par défaut
DEFAULT_THEME = {
    'primary': '#2563eb',
    'secondary': '#64748b', 
    'success': '#10b981',
    'warning': '#f59e0b',
    'error': '#ef4444',
    'background': '#ffffff',
    'surface': '#f8fafc',
    'text': '#1e293b'
}
