/**
 * INTEGRATION-HUB - Composants UI Partagés
 * Track C - Composants réutilisables entre tous les modules
 */

// ========== COMPOSANTS DE BASE ==========

/**
 * Composant Notification
 */
class NotificationComponent {
    constructor(container = 'body') {
        this.container = document.querySelector(container);
        this.notifications = [];
        this.createNotificationContainer();
    }

    createNotificationContainer() {
        if (!document.getElementById('notification-container')) {
            const container = document.createElement('div');
            container.id = 'notification-container';
            container.style.cssText = `
                position: fixed;
                top: 20px;
                right: 20px;
                z-index: 9999;
                max-width: 400px;
            `;
            document.body.appendChild(container);
        }
    }

    show(message, type = 'info', duration = 5000) {
        const notification = this.createNotification(message, type);
        const container = document.getElementById('notification-container');
        container.appendChild(notification);
        
        // Animation d'entrée
        setTimeout(() => notification.classList.add('show'), 100);
        
        // Auto-suppression
        if (duration > 0) {
            setTimeout(() => this.remove(notification), duration);
        }
        
        return notification;
    }

    createNotification(message, type) {
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        
        const icons = {
            success: '✅',
            error: '❌',
            warning: '⚠️',
            info: 'ℹ️'
        };
        
        notification.innerHTML = `
            <div class="notification-content">
                <span class="notification-icon">${icons[type] || icons.info}</span>
                <span class="notification-message">${message}</span>
                <button class="notification-close" onclick="window.notificationSystem.remove(this.parentElement.parentElement)">×</button>
            </div>
        `;
        
        notification.style.cssText = `
            background: white;
            border-left: 4px solid ${this.getTypeColor(type)};
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            margin-bottom: 10px;
            padding: 16px;
            transform: translateX(100%);
            transition: all 0.3s ease;
            opacity: 0;
        `;
        
        notification.querySelector('.notification-content').style.cssText = `
            display: flex;
            align-items: center;
            gap: 12px;
        `;
        
        notification.querySelector('.notification-close').style.cssText = `
            background: none;
            border: none;
            font-size: 18px;
            cursor: pointer;
            color: #666;
            margin-left: auto;
        `;
        
        return notification;
    }

    getTypeColor(type) {
        const colors = {
            success: '#28a745',
            error: '#dc3545',
            warning: '#ffc107',
            info: '#17a2b8'
        };
        return colors[type] || colors.info;
    }

    remove(notification) {
        notification.style.transform = 'translateX(100%)';
        notification.style.opacity = '0';
        setTimeout(() => {
            if (notification.parentElement) {
                notification.parentElement.removeChild(notification);
            }
        }, 300);
    }

    success(message, duration = 5000) {
        return this.show(message, 'success', duration);
    }

    error(message, duration = 7000) {
        return this.show(message, 'error', duration);
    }

    warning(message, duration = 6000) {
        return this.show(message, 'warning', duration);
    }

    info(message, duration = 5000) {
        return this.show(message, 'info', duration);
    }
}

/**
 * Composant Loading Spinner
 */
class LoadingComponent {
    constructor() {
        this.activeLoaders = new Set();
    }

    show(target = 'body', message = 'Chargement...') {
        const loaderId = 'loader-' + Date.now();
        const targetElement = typeof target === 'string' ? document.querySelector(target) : target;
        
        const loader = document.createElement('div');
        loader.id = loaderId;
        loader.className = 'loading-overlay';
        loader.innerHTML = `
            <div class="loading-content">
                <div class="loading-spinner"></div>
                <div class="loading-message">${message}</div>
            </div>
        `;
        
        loader.style.cssText = `
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: rgba(255,255,255,0.9);
            display: flex;
            align-items: center;
            justify-content: center;
            z-index: 1000;
            backdrop-filter: blur(2px);
        `;
        
        const content = loader.querySelector('.loading-content');
        content.style.cssText = `
            text-align: center;
            color: #667eea;
        `;
        
        const spinner = loader.querySelector('.loading-spinner');
        spinner.style.cssText = `
            width: 40px;
            height: 40px;
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin: 0 auto 16px;
        `;
        
        // Ajouter l'animation CSS si elle n'existe pas
        if (!document.getElementById('loading-styles')) {
            const style = document.createElement('style');
            style.id = 'loading-styles';
            style.textContent = `
                @keyframes spin {
                    0% { transform: rotate(0deg); }
                    100% { transform: rotate(360deg); }
                }
            `;
            document.head.appendChild(style);
        }
        
        // S'assurer que le parent est en position relative
        if (getComputedStyle(targetElement).position === 'static') {
            targetElement.style.position = 'relative';
        }
        
        targetElement.appendChild(loader);
        this.activeLoaders.add(loaderId);
        
        return loaderId;
    }

    hide(loaderId) {
        const loader = document.getElementById(loaderId);
        if (loader) {
            loader.style.opacity = '0';
            setTimeout(() => {
                if (loader.parentElement) {
                    loader.parentElement.removeChild(loader);
                }
                this.activeLoaders.delete(loaderId);
            }, 300);
        }
    }

    hideAll() {
        this.activeLoaders.forEach(loaderId => this.hide(loaderId));
    }
}

/**
 * Composant Modal
 */
class ModalComponent {
    constructor() {
        this.activeModals = new Set();
    }

    show(title, content, options = {}) {
        const modalId = 'modal-' + Date.now();
        const modal = document.createElement('div');
        modal.id = modalId;
        modal.className = 'modal-overlay';
        
        const {
            width = '500px',
            height = 'auto',
            closable = true,
            buttons = []
        } = options;
        
        modal.innerHTML = `
            <div class="modal-content" style="width: ${width}; height: ${height};">
                <div class="modal-header">
                    <h3 class="modal-title">${title}</h3>
                    ${closable ? '<button class="modal-close">×</button>' : ''}
                </div>
                <div class="modal-body">
                    ${content}
                </div>
                ${buttons.length > 0 ? `
                    <div class="modal-footer">
                        ${buttons.map(btn => `
                            <button class="modal-btn modal-btn-${btn.type || 'default'}" 
                                    onclick="${btn.onclick || ''}">${btn.text}</button>
                        `).join('')}
                    </div>
                ` : ''}
            </div>
        `;
        
        // Styles
        modal.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: rgba(0,0,0,0.5);
            display: flex;
            align-items: center;
            justify-content: center;
            z-index: 10000;
            opacity: 0;
            transition: opacity 0.3s ease;
        `;
        
        const modalContent = modal.querySelector('.modal-content');
        modalContent.style.cssText = `
            background: white;
            border-radius: 12px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.3);
            max-width: 90vw;
            max-height: 90vh;
            overflow: hidden;
            transform: scale(0.9);
            transition: transform 0.3s ease;
        `;
        
        // Event listeners
        if (closable) {
            modal.querySelector('.modal-close').onclick = () => this.hide(modalId);
            modal.onclick = (e) => {
                if (e.target === modal) this.hide(modalId);
            };
        }
        
        document.body.appendChild(modal);
        this.activeModals.add(modalId);
        
        // Animation d'entrée
        setTimeout(() => {
            modal.style.opacity = '1';
            modalContent.style.transform = 'scale(1)';
        }, 10);
        
        return modalId;
    }

    hide(modalId) {
        const modal = document.getElementById(modalId);
        if (modal) {
            modal.style.opacity = '0';
            modal.querySelector('.modal-content').style.transform = 'scale(0.9)';
            setTimeout(() => {
                if (modal.parentElement) {
                    modal.parentElement.removeChild(modal);
                }
                this.activeModals.delete(modalId);
            }, 300);
        }
    }

    confirm(title, message, onConfirm, onCancel) {
        return this.show(title, `<p>${message}</p>`, {
            buttons: [
                {
                    text: 'Annuler',
                    type: 'secondary',
                    onclick: `window.modalSystem.hide('${Date.now()}'); ${onCancel || ''}`
                },
                {
                    text: 'Confirmer',
                    type: 'primary',
                    onclick: `window.modalSystem.hide('${Date.now()}'); ${onConfirm || ''}`
                }
            ]
        });
    }
}

/**
 * Composant Session Manager
 */
class SessionManager {
    constructor() {
        this.sessionData = {};
        this.sessionTimeout = 30 * 60 * 1000; // 30 minutes
        this.warningTimeout = 5 * 60 * 1000; // 5 minutes avant expiration
        this.init();
    }

    init() {
        // Charger la session existante
        this.loadSession();
        
        // Démarrer le monitoring de session
        this.startSessionMonitoring();
        
        // Écouter l'activité utilisateur
        this.setupActivityListeners();
    }

    loadSession() {
        const stored = localStorage.getItem('integration_hub_session');
        if (stored) {
            try {
                this.sessionData = JSON.parse(stored);
                if (this.isSessionExpired()) {
                    this.clearSession();
                }
            } catch (e) {
                console.error('Erreur chargement session:', e);
                this.clearSession();
            }
        }
    }

    saveSession() {
        this.sessionData.lastActivity = Date.now();
        localStorage.setItem('integration_hub_session', JSON.stringify(this.sessionData));
    }

    isSessionExpired() {
        if (!this.sessionData.lastActivity) return true;
        return (Date.now() - this.sessionData.lastActivity) > this.sessionTimeout;
    }

    startSession(userData) {
        this.sessionData = {
            user: userData,
            startTime: Date.now(),
            lastActivity: Date.now(),
            trackAccess: {
                face: false,
                mapaq: false
            }
        };
        this.saveSession();
        
        window.notificationSystem?.success('Session démarrée avec succès');
    }

    updateActivity() {
        if (this.sessionData.lastActivity) {
            this.sessionData.lastActivity = Date.now();
            this.saveSession();
        }
    }

    trackAccess(trackName) {
        if (this.sessionData.trackAccess) {
            this.sessionData.trackAccess[trackName] = true;
            this.saveSession();
        }
    }

    clearSession() {
        this.sessionData = {};
        localStorage.removeItem('integration_hub_session');
        window.notificationSystem?.info('Session terminée');
    }

    setupActivityListeners() {
        const events = ['mousedown', 'mousemove', 'keypress', 'scroll', 'touchstart'];
        events.forEach(event => {
            document.addEventListener(event, () => this.updateActivity(), true);
        });
    }

    startSessionMonitoring() {
        setInterval(() => {
            if (this.sessionData.lastActivity) {
                const timeLeft = this.sessionTimeout - (Date.now() - this.sessionData.lastActivity);
                
                if (timeLeft <= 0) {
                    this.clearSession();
                    window.location.reload();
                } else if (timeLeft <= this.warningTimeout) {
                    const minutes = Math.ceil(timeLeft / 60000);
                    window.notificationSystem?.warning(
                        `Session expire dans ${minutes} minute(s)`,
                        0 // Pas d'auto-hide
                    );
                }
            }
        }, 60000); // Vérifier chaque minute
    }

    getSessionInfo() {
        return {
            isActive: !!this.sessionData.lastActivity && !this.isSessionExpired(),
            user: this.sessionData.user,
            duration: this.sessionData.startTime ? Date.now() - this.sessionData.startTime : 0,
            tracksAccessed: this.sessionData.trackAccess || {}
        };
    }
}

// ========== INITIALISATION GLOBALE ==========

// Initialiser les systèmes globaux
window.notificationSystem = new NotificationComponent();
window.loadingSystem = new LoadingComponent();
window.modalSystem = new ModalComponent();
window.sessionManager = new SessionManager();

// Fonctions utilitaires globales
window.showNotification = (message, type, duration) => window.notificationSystem.show(message, type, duration);
window.showLoading = (target, message) => window.loadingSystem.show(target, message);
window.hideLoading = (loaderId) => window.loadingSystem.hide(loaderId);
window.showModal = (title, content, options) => window.modalSystem.show(title, content, options);

console.log('✅ Composants UI partagés chargés - Track C initialisé');
