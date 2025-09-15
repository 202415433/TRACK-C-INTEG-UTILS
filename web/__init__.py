# ===========================================
# File: web/__init__.py
# Purpose: Interface web Track-C
# ===========================================

"""
Interface web interactive pour Track-C Integration

Modules disponibles:
- spv_interface: Interface de simulation SPV
- mapaq_interface: Interface de prédiction MAPAQ
- dashboard: Tableau de bord principal
- components: Composants web spécialisés
"""

from .spv_interface import SPVInterface
from .mapaq_interface import MAPAQInterface
from .dashboard import Dashboard
from .components import WebComponentRenderer

__all__ = [
    'SPVInterface',
    'MAPAQInterface', 
    'Dashboard',
    'WebComponentRenderer'
]

# Version de l'interface web
__version__ = "1.0.0"
