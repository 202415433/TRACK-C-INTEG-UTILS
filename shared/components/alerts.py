# ===========================================
# File: shared/components/alerts.py
# Purpose: Composants d'alerte et notifications
# ===========================================

from typing import Dict, Any, Optional, List
from .base import BaseComponent


class Alert(BaseComponent):
    """
    Composant d'alerte avec différents types et styles
    
    Types:
    - info: Information générale (bleu)
    - success: Succès (vert)
    - warning: Avertissement (orange)
    - error: Erreur (rouge)
    """
    
    def __init__(self,
                 message: str = "",
                 alert_type: str = "info",
                 title: str = "",
                 dismissible: bool = True,
                 show_icon: bool = True,
                 auto_dismiss: int = 0,
                 **kwargs):
        """
        Initialise l'alerte
        
        Args:
            message: Message d'alerte
            alert_type: Type d'alerte (info, success, warning, error)
            title: Titre optionnel
            dismissible: Peut être fermée par l'utilisateur
            show_icon: Affiche l'icône correspondante
            auto_dismiss: Fermeture automatique après X secondes (0 = pas de fermeture auto)
        """
        super().__init__(**kwargs)
        
        self.message = message
        self.alert_type = alert_type
        self.title = title
        self.dismissible = dismissible
        self.show_icon = show_icon
        self.auto_dismiss = auto_dismiss
        
        # Configuration par type
        self.type_config = {
            'info': {'icon': 'info-circle', 'color': '#2563eb'},
            'success': {'icon': 'check-circle', 'color': '#10b981'},
            'warning': {'icon': 'exclamation-triangle', 'color': '#f59e0b'},
            'error': {'icon': 'times-circle', 'color': '#ef4444'}
        }
        
        # Ajouter classes CSS
        self.add_css_class(f'tc-alert-{alert_type}')
        if self.dismissible:
            self.add_css_class('tc-alert-dismissible')
    
    def dismiss(self) -> 'Alert':
        """Ferme l'alerte"""
        self.hide()
        self.trigger('dismiss')
        return self
    
    def set_message(self, message: str, title: str = None) -> 'Alert':
        """Met à jour le message"""
        self.message = message
        if title is not None:
            self.title = title
        return self
    
    def render(self) -> str:
        """Rend l'alerte en HTML"""
        config = self.type_config.get(self.alert_type, self.type_config['info'])
        
        # Icône
        icon_html = ""
        if self.show_icon:
            icon_html = f'''
                <div class="tc-alert-icon">
                    <i class="tc-icon tc-icon-{config['icon']}"></i>
                </div>
            '''
        
        # Titre
        title_html = ""
        if self.title:
            title_html = f'<div class="tc-alert-title">{self.title}</div>'
        
        # Bouton de fermeture
        close_button = ""
        if self.dismissible:
            close_button = f'''
                <button class="tc-alert-close" 
                        onclick="dismissAlert('{self.id}')"
                        title="Fermer">
                    <i class="tc-icon tc-icon-times"></i>
                </button>
            '''
        
        # Script d'auto-fermeture
        auto_dismiss_script = ""
        if self.auto_dismiss > 0:
            auto_dismiss_script = f'''
                <script>
                    setTimeout(function() {{
                        dismissAlert('{self.id}');
                    }}, {self.auto_dismiss * 1000});
                </script>
            '''
        
        return f'''
            <div class="{self.get_css_classes()}" 
                 id="{self.id}" 
                 style="{self.get_inline_styles()}">
                
                {icon_html}
                
                <div class="tc-alert-content">
                    {title_html}
                    <div class="tc-alert-message">{self.message}</div>
                </div>
                
                {close_button}
            </div>
            {auto_dismiss_script}
        '''


class Toast(Alert):
    """
    Notification toast qui apparaît temporairement
    """
    
    def __init__(self,
                 position: str = "top-right",
                 duration: int = 5,
                 **kwargs):
        """
        Initialise le toast
        
        Args:
            position: Position (top-left, top-right, bottom-left, bottom-right, top-center, bottom-center)
            duration: Durée d'affichage en secondes
        """
        super().__init__(auto_dismiss=duration, **kwargs)
        
        self.position = position
        self.duration = duration
        
        # Ajouter classes CSS spécifiques
        self.add_css_class('tc-toast')
        self.add_css_class(f'tc-toast-{position}')
    
    def show_toast(self) -> 'Toast':
        """Affiche le toast avec animation"""
        self.show()
        self.add_css_class('tc-toast-show')
        self.trigger('show')
        return self
    
    def hide_toast(self) -> 'Toast':
        """Cache le toast avec animation"""
        self.add_css_class('tc-toast-hide')
        # Cacher complètement après l'animation
        self.trigger('hide')
        return self
    
    def render(self) -> str:
        """Rend le toast avec positionnement"""
        alert_html = super().render()
        
        # Wrapper avec positionnement
        return f'''
            <div class="tc-toast-container tc-toast-container-{self.position}">
                {alert_html}
            </div>
        '''


class NotificationCenter(BaseComponent):
    """
    Centre de notifications pour gérer plusieurs toasts
    """
    
    def __init__(self,
                 max_notifications: int = 5,
                 default_position: str = "top-right",
                 **kwargs):
        """
        Initialise le centre de notifications
        
        Args:
            max_notifications: Nombre maximum de notifications simultanées
            default_position: Position par défaut des notifications
        """
        super().__init__(**kwargs)
        
        self.max_notifications = max_notifications
        self.default_position = default_position
        self.notifications = []
        
        self.add_css_class('tc-notification-center')
    
    def add_notification(self, message: str, alert_type: str = "info", 
                        title: str = "", duration: int = 5) -> 'NotificationCenter':
        """Ajoute une nouvelle notification"""
        # Supprimer les anciennes notifications si limite atteinte
        if len(self.notifications) >= self.max_notifications:
            oldest = self.notifications.pop(0)
            oldest.hide_toast()
        
        # Créer nouvelle notification
        toast = Toast(
            message=message,
            alert_type=alert_type,
            title=title,
            position=self.default_position,
            duration=duration,
            component_id=f"{self.id}-toast-{len(self.notifications)}"
        )
        
        self.notifications.append(toast)
        toast.show_toast()
        
        return self
    
    def clear_all(self) -> 'NotificationCenter':
        """Supprime toutes les notifications"""
        for notification in self.notifications:
            notification.hide_toast()
        self.notifications.clear()
        return self
    
    def render(self) -> str:
        """Rend le centre de notifications"""
        notifications_html = ""
        for notification in self.notifications:
            notifications_html += notification.render()
        
        return f'''
            <div class="{self.get_css_classes()}" 
                 id="{self.id}" 
                 style="{self.get_inline_styles()}">
                {notifications_html}
            </div>
        '''


class ProgressAlert(Alert):
    """
    Alerte avec barre de progression
    """
    
    def __init__(self,
                 progress_value: int = 0,
                 show_percentage: bool = True,
                 **kwargs):
        """
        Initialise l'alerte de progression
        
        Args:
            progress_value: Valeur de progression (0-100)
            show_percentage: Affiche le pourcentage
        """
        super().__init__(**kwargs)
        
        self.progress_value = max(0, min(100, progress_value))
        self.show_percentage = show_percentage
        
        self.add_css_class('tc-progress-alert')
    
    def set_progress(self, value: int) -> 'ProgressAlert':
        """Met à jour la progression"""
        self.progress_value = max(0, min(100, value))
        return self
    
    def render(self) -> str:
        """Rend l'alerte avec barre de progression"""
        # Barre de progression
        progress_html = f'''
            <div class="tc-progress-container">
                <div class="tc-progress-bar">
                    <div class="tc-progress-fill" style="width: {self.progress_value}%"></div>
                </div>
        '''
        
        if self.show_percentage:
            progress_html += f'<div class="tc-progress-percentage">{self.progress_value}%</div>'
        
        progress_html += '</div>'
        
        # Ajouter la progression au message
        original_message = self.message
        self.message = f'{original_message}{progress_html}'
        
        result = super().render()
        
        # Restaurer le message original
        self.message = original_message
        
        return result


class BannerAlert(Alert):
    """
    Alerte bannière qui s'affiche en haut de page
    """
    
    def __init__(self,
                 sticky: bool = True,
                 full_width: bool = True,
                 **kwargs):
        """
        Initialise l'alerte bannière
        
        Args:
            sticky: Reste collée en haut lors du scroll
            full_width: Prend toute la largeur
        """
        super().__init__(**kwargs)
        
        self.sticky = sticky
        self.full_width = full_width
        
        # Ajouter classes CSS spécifiques
        self.add_css_class('tc-banner-alert')
        if self.sticky:
            self.add_css_class('tc-banner-sticky')
        if self.full_width:
            self.add_css_class('tc-banner-full-width')
    
    def render(self) -> str:
        """Rend l'alerte bannière"""
        alert_html = super().render()
        
        return f'''
            <div class="tc-banner-container">
                {alert_html}
            </div>
        '''
