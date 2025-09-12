# ===========================================
# File: shared/components/modals.py
# Purpose: Composants modaux et fenêtres popup
# ===========================================

from typing import Dict, Any, Optional, List
from .base import BaseComponent


class Modal(BaseComponent):
    """
    Composant modal moderne avec overlay et animations
    
    Features:
    - Overlay avec fermeture au clic
    - Animations d'ouverture/fermeture
    - Tailles configurables
    - Boutons d'action personnalisables
    - Fermeture par Escape
    """
    
    def __init__(self,
                 title: str = "",
                 content: str = "",
                 size: str = "medium",
                 closable: bool = True,
                 close_on_overlay: bool = True,
                 actions: Optional[List[Dict[str, str]]] = None,
                 **kwargs):
        """
        Initialise le modal
        
        Args:
            title: Titre du modal
            content: Contenu HTML
            size: Taille (small, medium, large, fullscreen)
            closable: Affiche le bouton de fermeture
            close_on_overlay: Ferme au clic sur l'overlay
            actions: Boutons d'action du modal
        """
        super().__init__(**kwargs)
        
        self.title = title
        self.content = content
        self.size = size
        self.closable = closable
        self.close_on_overlay = close_on_overlay
        self.actions = actions or []
        self.is_open = False
        
        # Ajouter classes CSS
        self.add_css_class(f'tc-modal-{size}')
        if not self.is_visible:
            self.add_css_class('tc-modal-hidden')
    
    def open(self) -> 'Modal':
        """Ouvre le modal"""
        self.is_open = True
        self.show()
        self.remove_css_class('tc-modal-hidden')
        self.trigger('open')
        return self
    
    def close(self) -> 'Modal':
        """Ferme le modal"""
        self.is_open = False
        self.hide()
        self.add_css_class('tc-modal-hidden')
        self.trigger('close')
        return self
    
    def toggle(self) -> 'Modal':
        """Bascule l'état du modal"""
        if self.is_open:
            self.close()
        else:
            self.open()
        return self
    
    def set_content(self, content: str) -> 'Modal':
        """Définit le contenu du modal"""
        self.content = content
        return self
    
    def add_action(self, text: str, onclick: str, variant: str = "primary") -> 'Modal':
        """Ajoute un bouton d'action"""
        self.actions.append({
            'text': text,
            'onclick': onclick,
            'variant': variant
        })
        return self
    
    def render(self) -> str:
        """Rend le modal en HTML"""
        # Bouton de fermeture
        close_button = ""
        if self.closable:
            close_button = f'''
                <button class="tc-modal-close" 
                        onclick="closeModal('{self.id}')"
                        title="Fermer">
                    <i class="tc-icon tc-icon-times"></i>
                </button>
            '''
        
        # En-tête
        header_html = ""
        if self.title or self.closable:
            title_html = f'<h2 class="tc-modal-title">{self.title}</h2>' if self.title else ''
            header_html = f'''
                <div class="tc-modal-header">
                    {title_html}
                    {close_button}
                </div>
            '''
        
        # Corps
        body_html = f'<div class="tc-modal-body">{self.content}</div>'
        
        # Actions
        footer_html = ""
        if self.actions:
            actions_html = ""
            for action in self.actions:
                actions_html += f'''
                    <button class="tc-btn tc-btn-{action['variant']}" 
                            onclick="{action['onclick']}">
                        {action['text']}
                    </button>
                '''
            footer_html = f'<div class="tc-modal-footer">{actions_html}</div>'
        
        # Overlay
        overlay_onclick = f'onclick="closeModal(\'{self.id}\')"' if self.close_on_overlay else ''
        
        return f'''
            <div class="{self.get_css_classes()}" 
                 id="{self.id}" 
                 style="{self.get_inline_styles()}">
                
                <div class="tc-modal-overlay" {overlay_onclick}></div>
                
                <div class="tc-modal-container">
                    <div class="tc-modal-content">
                        {header_html}
                        {body_html}
                        {footer_html}
                    </div>
                </div>
            </div>
        '''


class ConfirmModal(Modal):
    """
    Modal de confirmation avec boutons OK/Annuler
    """
    
    def __init__(self,
                 message: str = "Êtes-vous sûr ?",
                 confirm_text: str = "Confirmer",
                 cancel_text: str = "Annuler",
                 confirm_variant: str = "primary",
                 on_confirm: Optional[str] = None,
                 on_cancel: Optional[str] = None,
                 **kwargs):
        """
        Initialise le modal de confirmation
        
        Args:
            message: Message de confirmation
            confirm_text: Texte du bouton de confirmation
            cancel_text: Texte du bouton d'annulation
            confirm_variant: Variante du bouton de confirmation
            on_confirm: Fonction JavaScript à exécuter lors de la confirmation
            on_cancel: Fonction JavaScript à exécuter lors de l'annulation
        """
        super().__init__(content=f'<p class="tc-confirm-message">{message}</p>', **kwargs)
        
        self.message = message
        self.confirm_text = confirm_text
        self.cancel_text = cancel_text
        self.confirm_variant = confirm_variant
        self.on_confirm = on_confirm
        self.on_cancel = on_cancel
        
        # Ajouter les actions par défaut
        self.actions = [
            {
                'text': cancel_text,
                'onclick': f"cancelConfirm('{self.id}')",
                'variant': 'secondary'
            },
            {
                'text': confirm_text,
                'onclick': f"confirmAction('{self.id}')",
                'variant': confirm_variant
            }
        ]
        
        self.add_css_class('tc-confirm-modal')
    
    def set_message(self, message: str) -> 'ConfirmModal':
        """Définit le message de confirmation"""
        self.message = message
        self.content = f'<p class="tc-confirm-message">{message}</p>'
        return self


class AlertModal(Modal):
    """
    Modal d'alerte avec icône et style spécialisé
    """
    
    def __init__(self,
                 alert_type: str = "info",
                 message: str = "",
                 auto_close: int = 0,
                 **kwargs):
        """
        Initialise le modal d'alerte
        
        Args:
            alert_type: Type d'alerte (info, success, warning, error)
            message: Message d'alerte
            auto_close: Fermeture automatique après X secondes (0 = pas de fermeture auto)
        """
        super().__init__(**kwargs)
        
        self.alert_type = alert_type
        self.message = message
        self.auto_close = auto_close
        
        # Configuration par type
        self.type_config = {
            'info': {'icon': 'info-circle', 'title': 'Information'},
            'success': {'icon': 'check-circle', 'title': 'Succès'},
            'warning': {'icon': 'exclamation-triangle', 'title': 'Attention'},
            'error': {'icon': 'times-circle', 'title': 'Erreur'}
        }
        
        config = self.type_config.get(alert_type, self.type_config['info'])
        
        if not self.title:
            self.title = config['title']
        
        # Contenu avec icône
        self.content = f'''
            <div class="tc-alert-content tc-alert-{alert_type}">
                <div class="tc-alert-icon">
                    <i class="tc-icon tc-icon-{config['icon']}"></i>
                </div>
                <div class="tc-alert-message">
                    {message}
                </div>
            </div>
        '''
        
        # Action par défaut
        self.actions = [{
            'text': 'OK',
            'onclick': f"closeModal('{self.id}')",
            'variant': 'primary'
        }]
        
        self.add_css_class(f'tc-alert-modal-{alert_type}')
    
    def render(self) -> str:
        """Rend le modal d'alerte avec auto-fermeture"""
        modal_html = super().render()
        
        # Ajouter script d'auto-fermeture si nécessaire
        auto_close_script = ""
        if self.auto_close > 0:
            auto_close_script = f'''
                <script>
                    setTimeout(function() {{
                        closeModal('{self.id}');
                    }}, {self.auto_close * 1000});
                </script>
            '''
        
        return modal_html + auto_close_script


class LoadingModal(Modal):
    """
    Modal de chargement avec spinner
    """
    
    def __init__(self,
                 loading_text: str = "Chargement en cours...",
                 show_progress: bool = False,
                 progress_value: int = 0,
                 **kwargs):
        """
        Initialise le modal de chargement
        
        Args:
            loading_text: Texte de chargement
            show_progress: Affiche une barre de progression
            progress_value: Valeur de progression (0-100)
        """
        super().__init__(
            title="",
            closable=False,
            close_on_overlay=False,
            **kwargs
        )
        
        self.loading_text = loading_text
        self.show_progress = show_progress
        self.progress_value = max(0, min(100, progress_value))
        
        # Contenu de chargement
        progress_html = ""
        if self.show_progress:
            progress_html = f'''
                <div class="tc-progress-bar">
                    <div class="tc-progress-fill" style="width: {self.progress_value}%"></div>
                </div>
                <div class="tc-progress-text">{self.progress_value}%</div>
            '''
        
        self.content = f'''
            <div class="tc-loading-content">
                <div class="tc-loading-spinner"></div>
                <div class="tc-loading-text">{loading_text}</div>
                {progress_html}
            </div>
        '''
        
        self.add_css_class('tc-loading-modal')
    
    def set_progress(self, value: int, text: str = None) -> 'LoadingModal':
        """Met à jour la progression"""
        self.progress_value = max(0, min(100, value))
        
        if text:
            self.loading_text = text
        
        # Reconstruire le contenu
        progress_html = ""
        if self.show_progress:
            progress_html = f'''
                <div class="tc-progress-bar">
                    <div class="tc-progress-fill" style="width: {self.progress_value}%"></div>
                </div>
                <div class="tc-progress-text">{self.progress_value}%</div>
            '''
        
        self.content = f'''
            <div class="tc-loading-content">
                <div class="tc-loading-spinner"></div>
                <div class="tc-loading-text">{self.loading_text}</div>
                {progress_html}
            </div>
        '''
        
        return self
