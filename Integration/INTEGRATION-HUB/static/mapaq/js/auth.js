/**
 * Gestion de l'authentification pour le dashboard MAPAQ
 */

class AuthManager {
    constructor() {
        this.token = localStorage.getItem('mapaq_token');
        this.user = JSON.parse(localStorage.getItem('mapaq_user') || '{}');
        this.apiBaseUrl = '/api/v1';
    }

    async initialize() {
        // Vérifier si on a un token valide
        if (this.token) {
            try {
                const response = await axios.get('/auth/verify', {
                    headers: { 'Authorization': `Bearer ${this.token}` }
                });
                
                if (response.status === 200) {
                    this.user = response.data.user;
                    this.updateUI();
                    return true;
                }
            } catch (error) {
                console.log('Token invalide, récupération d\'un nouveau token');
            }
        }

        // Récupérer un nouveau token de test
        return await this.getTestToken();
    }

    async getTestToken() {
        try {
            const response = await axios.post('/auth/test-tokens');
            
            if (response.status === 200) {
                this.token = response.data.user_token;
                this.user = {
                    id: 'test-user',
                    username: 'Utilisateur Test',
                    role: 'user'
                };
                
                localStorage.setItem('mapaq_token', this.token);
                localStorage.setItem('mapaq_user', JSON.stringify(this.user));
                
                this.updateUI();
                return true;
            }
        } catch (error) {
            console.error('Erreur récupération token:', error);
            this.showError('Impossible de se connecter au serveur');
            return false;
        }
    }

    updateUI() {
        const userElement = document.getElementById('current-user');
        if (userElement) {
            userElement.textContent = this.user.username || 'Utilisateur';
        }
    }

    getAuthHeaders() {
        return {
            'Authorization': `Bearer ${this.token}`,
            'Content-Type': 'application/json'
        };
    }

    async logout() {
        this.token = null;
        this.user = {};
        localStorage.removeItem('mapaq_token');
        localStorage.removeItem('mapaq_user');
        
        // Rediriger vers la page de connexion ou recharger
        window.location.reload();
    }

    showError(message) {
        // Créer une notification d'erreur
        const notification = document.createElement('div');
        notification.className = 'fixed top-4 right-4 bg-red-500 text-white px-6 py-3 rounded-lg shadow-lg z-50';
        notification.innerHTML = `
            <div class="flex items-center">
                <i class="fas fa-exclamation-circle mr-2"></i>
                <span>${message}</span>
                <button class="ml-4 text-white hover:text-gray-200" onclick="this.parentElement.parentElement.remove()">
                    <i class="fas fa-times"></i>
                </button>
            </div>
        `;
        
        document.body.appendChild(notification);
        
        // Supprimer automatiquement après 5 secondes
        setTimeout(() => {
            if (notification.parentElement) {
                notification.remove();
            }
        }, 5000);
    }

    showSuccess(message) {
        // Créer une notification de succès
        const notification = document.createElement('div');
        notification.className = 'fixed top-4 right-4 bg-green-500 text-white px-6 py-3 rounded-lg shadow-lg z-50';
        notification.innerHTML = `
            <div class="flex items-center">
                <i class="fas fa-check-circle mr-2"></i>
                <span>${message}</span>
                <button class="ml-4 text-white hover:text-gray-200" onclick="this.parentElement.parentElement.remove()">
                    <i class="fas fa-times"></i>
                </button>
            </div>
        `;
        
        document.body.appendChild(notification);
        
        // Supprimer automatiquement après 3 secondes
        setTimeout(() => {
            if (notification.parentElement) {
                notification.remove();
            }
        }, 3000);
    }
}

// Instance globale
const authManager = new AuthManager();

// Initialiser l'authentification au chargement de la page
document.addEventListener('DOMContentLoaded', async () => {
    const success = await authManager.initialize();
    
    if (!success) {
        console.error('Échec de l\'initialisation de l\'authentification');
        return;
    }

    // Configurer Axios pour utiliser le token automatiquement
    axios.defaults.headers.common['Authorization'] = `Bearer ${authManager.token}`;
    
    // Gérer les erreurs d'authentification globalement
    axios.interceptors.response.use(
        response => response,
        error => {
            if (error.response && error.response.status === 401) {
                authManager.showError('Session expirée, reconnexion...');
                authManager.getTestToken();
            }
            return Promise.reject(error);
        }
    );

    // Configurer le bouton de déconnexion
    const logoutBtn = document.getElementById('logout-btn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', () => authManager.logout());
    }
});
