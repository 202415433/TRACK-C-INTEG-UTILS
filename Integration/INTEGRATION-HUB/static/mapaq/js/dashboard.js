/**
 * Contrôleur principal du dashboard MAPAQ
 */

class DashboardController {
    constructor() {
        this.currentTab = 'overview';
        this.filters = {
            zone: '',
            risk_category: '',
            period: '30'
        };
        this.refreshInterval = null;
        this.autoRefreshEnabled = false;
    }

    // ========== INITIALISATION ==========

    async initialize() {
        try {
            console.log('Initialisation du dashboard MAPAQ...');

            // Attendre que l'authentification soit prête
            if (!authManager.token) {
                console.log('En attente de l\'authentification...');
                await new Promise(resolve => {
                    const checkAuth = () => {
                        if (authManager.token) {
                            resolve();
                        } else {
                            setTimeout(checkAuth, 100);
                        }
                    };
                    checkAuth();
                });
            }

            // Initialiser les composants
            this.setupEventListeners();
            this.setupTabNavigation();
            
            // Charger les données initiales
            await this.loadInitialData();

            console.log('Dashboard MAPAQ initialisé avec succès');
        } catch (error) {
            console.error('Erreur initialisation dashboard:', error);
            authManager.showError('Erreur lors de l\'initialisation du dashboard');
        }
    }

    setupEventListeners() {
        // Filtres
        const applyFiltersBtn = document.getElementById('apply-filters');
        if (applyFiltersBtn) {
            applyFiltersBtn.addEventListener('click', () => this.applyFilters());
        }

        // Formulaire de prédiction
        const predictionForm = document.getElementById('prediction-form');
        if (predictionForm) {
            predictionForm.addEventListener('submit', (e) => this.handlePredictionSubmit(e));
        }

        // Optimisation d'itinéraire
        const optimizeRouteBtn = document.getElementById('optimize-route');
        if (optimizeRouteBtn) {
            optimizeRouteBtn.addEventListener('click', () => this.optimizeRoute());
        }

        // Raccourcis clavier
        document.addEventListener('keydown', (e) => this.handleKeyboardShortcuts(e));
    }

    setupTabNavigation() {
        const navTabs = document.querySelectorAll('.nav-tab');
        
        navTabs.forEach(tab => {
            tab.addEventListener('click', (e) => {
                e.preventDefault();
                const tabName = tab.getAttribute('data-tab');
                this.switchTab(tabName);
            });
        });
    }

    // ========== NAVIGATION DES ONGLETS ==========

    switchTab(tabName) {
        if (this.currentTab === tabName) return;

        // Mettre à jour la navigation
        document.querySelectorAll('.nav-tab').forEach(tab => {
            tab.classList.remove('active', 'border-blue-500', 'text-blue-600');
            tab.classList.add('border-transparent', 'text-gray-500');
        });

        const activeTab = document.querySelector(`[data-tab="${tabName}"]`);
        if (activeTab) {
            activeTab.classList.add('active', 'border-blue-500', 'text-blue-600');
            activeTab.classList.remove('border-transparent', 'text-gray-500');
        }

        // Masquer tous les contenus d'onglets
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.add('hidden');
        });

        // Afficher le contenu de l'onglet actif
        const tabContent = document.getElementById(`${tabName}-tab`);
        if (tabContent) {
            tabContent.classList.remove('hidden');
        }

        this.currentTab = tabName;

        // Charger les données spécifiques à l'onglet
        this.loadTabData(tabName);
    }

    async loadTabData(tabName) {
        try {
            switch (tabName) {
                case 'overview':
                    await this.loadOverviewData();
                    break;
                case 'predictions':
                    await this.loadPredictionsData();
                    break;
                case 'map':
                    await this.loadMapData();
                    break;
                case 'analytics':
                    await this.loadAnalyticsData();
                    break;
                case 'spatial':
                    await this.loadSpatialData();
                    break;
            }
        } catch (error) {
            console.error(`Erreur chargement données onglet ${tabName}:`, error);
        }
    }

    // ========== CHARGEMENT DES DONNÉES ==========

    async loadInitialData() {
        // Charger les données de l'onglet actuel
        await this.loadTabData(this.currentTab);
    }

    async loadOverviewData() {
        try {
            // Essayer de charger les vraies données
            let dashboardData;
            try {
                dashboardData = await mapaqAPI.makeRequest(
                    () => mapaqAPI.getDashboardData(this.filters)
                );
            } catch (error) {
                console.log('Utilisation de données mock pour l\'overview');
                dashboardData = mapaqAPI.getMockDashboardData();
            }

            // Mettre à jour les KPIs
            this.updateKPIs(dashboardData);

            // Mettre à jour les graphiques
            chartManager.createRiskDistributionChart(dashboardData.risk_distribution);
            chartManager.createTemporalTrendChart(dashboardData.temporal_trends);

            // Mettre à jour les alertes
            this.updateRecentAlerts(dashboardData.recent_alerts);

        } catch (error) {
            console.error('Erreur chargement overview:', error);
            // Utiliser des données mock en cas d'erreur
            const mockData = mapaqAPI.getMockDashboardData();
            this.updateKPIs(mockData);
            chartManager.createMockCharts();
        }
    }

    async loadPredictionsData() {
        try {
            const predictions = await mapaqAPI.makeRequest(
                () => mapaqAPI.getUserPredictions({ limit: 10 })
            );
            
            this.updatePredictionsHistory(predictions.predictions || []);
        } catch (error) {
            console.log('Erreur chargement prédictions, utilisation de données mock');
            this.updatePredictionsHistory([]);
        }
    }

    async loadMapData() {
        if (!mapManager.map) {
            await mapManager.initialize();
        }
    }

    async loadAnalyticsData() {
        // Créer les graphiques d'analyse
        chartManager.createMockCharts();
    }

    async loadSpatialData() {
        try {
            const spatialStats = await mapaqAPI.makeRequest(
                () => mapaqAPI.getSpatialStats()
            );
            
            this.updateSpatialStats(spatialStats);
            chartManager.createSpatialClustersChart(spatialStats);
        } catch (error) {
            console.log('Utilisation de données spatiales mock');
            const mockData = mapaqAPI.getMockSpatialData();
            this.updateSpatialStats(mockData);
            chartManager.createSpatialClustersChart(mockData);
        }
    }

    // ========== MISE À JOUR DE L'INTERFACE ==========

    updateKPIs(data) {
        const elements = {
            'total-restaurants': data.total_restaurants || 0,
            'high-risk-count': data.high_risk_count || 0,
            'predictions-count': data.predictions_count || 0,
            'model-accuracy': data.model_accuracy ? `${(data.model_accuracy * 100).toFixed(1)}%` : 'N/A'
        };

        Object.entries(elements).forEach(([id, value]) => {
            const element = document.getElementById(id);
            if (element) {
                element.textContent = value;
            }
        });
    }

    updateRecentAlerts(alerts) {
        const container = document.getElementById('recent-alerts');
        if (!container) return;

        if (!alerts || alerts.length === 0) {
            container.innerHTML = '<p class="text-gray-500 text-center py-4">Aucune alerte récente</p>';
            return;
        }

        const alertsHTML = alerts.map(alert => {
            const alertClass = alert.type === 'HIGH_RISK' ? 'border-red-200 bg-red-50' :
                              alert.type === 'CLUSTER_ALERT' ? 'border-yellow-200 bg-yellow-50' :
                              'border-blue-200 bg-blue-50';
            
            const iconClass = alert.type === 'HIGH_RISK' ? 'fas fa-exclamation-triangle text-red-500' :
                             alert.type === 'CLUSTER_ALERT' ? 'fas fa-layer-group text-yellow-500' :
                             'fas fa-info-circle text-blue-500';

            return `
                <div class="border rounded-lg p-3 ${alertClass}">
                    <div class="flex items-start space-x-3">
                        <i class="${iconClass}"></i>
                        <div class="flex-1">
                            <h4 class="font-medium">${alert.restaurant}</h4>
                            <p class="text-sm text-gray-600">${alert.message}</p>
                            <p class="text-xs text-gray-500 mt-1">
                                ${new Date(alert.timestamp).toLocaleString('fr-CA')}
                            </p>
                        </div>
                    </div>
                </div>
            `;
        }).join('');

        container.innerHTML = alertsHTML;
    }

    updatePredictionsHistory(predictions) {
        const container = document.getElementById('predictions-history');
        if (!container) return;

        if (!predictions || predictions.length === 0) {
            container.innerHTML = '<p class="text-gray-500 text-center py-4">Aucune prédiction récente</p>';
            return;
        }

        const predictionsHTML = predictions.map(prediction => {
            const riskClass = prediction.categorie_risque === 'HIGH' ? 'risk-high' :
                             prediction.categorie_risque === 'MEDIUM' ? 'risk-medium' : 'risk-low';

            return `
                <div class="border rounded-lg p-3 hover:bg-gray-50">
                    <div class="flex justify-between items-start">
                        <div>
                            <h4 class="font-medium">${prediction.restaurant_name || 'Restaurant'}</h4>
                            <p class="text-sm text-gray-600">${prediction.address || ''}</p>
                            <p class="text-sm ${riskClass} font-medium">
                                ${prediction.categorie_risque} (${(prediction.score_risque * 100).toFixed(1)}%)
                            </p>
                        </div>
                        <div class="text-right text-xs text-gray-500">
                            ${new Date(prediction.created_at).toLocaleDateString('fr-CA')}
                        </div>
                    </div>
                </div>
            `;
        }).join('');

        container.innerHTML = predictionsHTML;
    }

    updateSpatialStats(data) {
        const container = document.getElementById('spatial-stats');
        if (!container) return;

        const statsHTML = `
            <div class="space-y-3">
                <div class="flex justify-between">
                    <span class="text-gray-600">Total restaurants:</span>
                    <span class="font-medium">${data.total_restaurants || 0}</span>
                </div>
                <div class="flex justify-between">
                    <span class="text-gray-600">Couverture géographique:</span>
                    <span class="font-medium">${data.geographic_coverage_km2 ? data.geographic_coverage_km2.toFixed(1) : 0} km²</span>
                </div>
                <div class="flex justify-between">
                    <span class="text-gray-600">Densité:</span>
                    <span class="font-medium">${data.density_per_km2 ? data.density_per_km2.toFixed(2) : 0} /km²</span>
                </div>
                <div class="flex justify-between">
                    <span class="text-gray-600">Clusters:</span>
                    <span class="font-medium">${data.cluster_count || 0}</span>
                </div>
                <div class="flex justify-between">
                    <span class="text-gray-600">Hotspots:</span>
                    <span class="font-medium text-red-600">${data.hotspot_count || 0}</span>
                </div>
            </div>
        `;

        container.innerHTML = statsHTML;
    }

    // ========== GESTION DES FORMULAIRES ==========

    async handlePredictionSubmit(event) {
        event.preventDefault();

        const formData = {
            nom: document.getElementById('restaurant-name').value,
            adresse: document.getElementById('restaurant-address').value,
            theme: document.getElementById('restaurant-theme').value,
            taille: document.getElementById('restaurant-size').value
        };

        try {
            const result = await mapaqAPI.makeRequest(
                () => mapaqAPI.predictRisk(formData)
            );

            this.displayPredictionResult(result);
            authManager.showSuccess('Prédiction effectuée avec succès');
            
            // Recharger l'historique des prédictions
            await this.loadPredictionsData();

        } catch (error) {
            console.error('Erreur prédiction:', error);
            authManager.showError('Erreur lors de la prédiction');
        }
    }

    displayPredictionResult(result) {
        const container = document.getElementById('prediction-result');
        if (!container) return;

        const prediction = result.prediction;
        const riskClass = prediction.categorie_risque === 'HIGH' ? 'risk-high' :
                         prediction.categorie_risque === 'MEDIUM' ? 'risk-medium' : 'risk-low';

        const resultHTML = `
            <div class="bg-white border rounded-lg p-6">
                <h4 class="text-lg font-bold mb-4">Résultat de la Prédiction</h4>
                
                <div class="grid grid-cols-2 gap-4 mb-4">
                    <div class="text-center">
                        <div class="text-3xl font-bold ${riskClass}">
                            ${(prediction.score_risque * 100).toFixed(1)}%
                        </div>
                        <div class="text-sm text-gray-600">Score de Risque</div>
                    </div>
                    <div class="text-center">
                        <div class="text-xl font-bold ${riskClass}">
                            ${prediction.categorie_risque}
                        </div>
                        <div class="text-sm text-gray-600">Catégorie</div>
                    </div>
                </div>

                <div class="mb-4">
                    <h5 class="font-medium mb-2">Facteurs de Risque:</h5>
                    <div class="space-y-1 text-sm">
                        ${prediction.facteurs_risque ? Object.entries(prediction.facteurs_risque).map(([key, value]) => 
                            `<div class="flex justify-between">
                                <span>${key}:</span>
                                <span class="font-medium">${value}</span>
                            </div>`
                        ).join('') : 'Aucun facteur spécifique identifié'}
                    </div>
                </div>

                ${prediction.recommandations && prediction.recommandations.length > 0 ? `
                    <div>
                        <h5 class="font-medium mb-2">Recommandations:</h5>
                        <ul class="text-sm space-y-1">
                            ${prediction.recommandations.map(rec => 
                                `<li class="flex items-start">
                                    <i class="fas fa-check-circle text-green-500 mr-2 mt-0.5"></i>
                                    ${rec}
                                </li>`
                            ).join('')}
                        </ul>
                    </div>
                ` : ''}
            </div>
        `;

        container.innerHTML = resultHTML;
    }

    // ========== FILTRES ==========

    applyFilters() {
        // Récupérer les valeurs des filtres
        this.filters = {
            zone: document.getElementById('zone-filter').value,
            risk_category: document.getElementById('risk-filter').value,
            period: document.getElementById('period-filter').value
        };

        // Recharger les données avec les nouveaux filtres
        this.loadTabData(this.currentTab);
        
        authManager.showSuccess('Filtres appliqués');
    }

    // ========== OPTIMISATION D'ITINÉRAIRE ==========

    async optimizeRoute() {
        const textarea = document.getElementById('route-restaurants');
        if (!textarea) return;

        const restaurantIds = textarea.value
            .split('\n')
            .map(id => id.trim())
            .filter(id => id.length > 0);

        if (restaurantIds.length < 2) {
            authManager.showError('Veuillez entrer au moins 2 IDs de restaurants');
            return;
        }

        try {
            const result = await mapaqAPI.makeRequest(
                () => mapaqAPI.optimizeRoute(restaurantIds)
            );

            this.displayRouteResult(result);
            authManager.showSuccess('Itinéraire optimisé avec succès');

        } catch (error) {
            console.error('Erreur optimisation itinéraire:', error);
            authManager.showError('Erreur lors de l\'optimisation de l\'itinéraire');
        }
    }

    displayRouteResult(result) {
        const container = document.getElementById('route-result');
        if (!container) return;

        const routeHTML = `
            <div class="bg-white border rounded-lg p-4">
                <h4 class="font-bold mb-3">Itinéraire Optimisé</h4>
                
                <div class="grid grid-cols-3 gap-4 mb-4 text-center">
                    <div>
                        <div class="text-xl font-bold text-blue-600">${result.total_distance_km} km</div>
                        <div class="text-sm text-gray-600">Distance totale</div>
                    </div>
                    <div>
                        <div class="text-xl font-bold text-green-600">${result.estimated_time_hours}h</div>
                        <div class="text-sm text-gray-600">Temps estimé</div>
                    </div>
                    <div>
                        <div class="text-xl font-bold text-purple-600">${result.optimized_count}</div>
                        <div class="text-sm text-gray-600">Restaurants</div>
                    </div>
                </div>

                <div class="space-y-2">
                    <h5 class="font-medium">Ordre de visite:</h5>
                    ${result.route.map(stop => `
                        <div class="flex items-center space-x-3 p-2 bg-gray-50 rounded">
                            <div class="w-6 h-6 bg-blue-500 text-white rounded-full flex items-center justify-center text-xs font-bold">
                                ${stop.order}
                            </div>
                            <div class="flex-1">
                                <div class="font-medium">${stop.name}</div>
                                <div class="text-sm text-gray-600">${stop.address}</div>
                            </div>
                            <div class="text-sm text-gray-500">
                                Risque: ${(stop.risk_score * 100).toFixed(0)}%
                            </div>
                        </div>
                    `).join('')}
                </div>
            </div>
        `;

        container.innerHTML = routeHTML;
    }

    // ========== RACCOURCIS CLAVIER ==========

    handleKeyboardShortcuts(event) {
        // Alt + numéro pour changer d'onglet
        if (event.altKey && !event.ctrlKey && !event.shiftKey) {
            const tabs = ['overview', 'predictions', 'map', 'analytics', 'spatial'];
            const num = parseInt(event.key);
            
            if (num >= 1 && num <= tabs.length) {
                event.preventDefault();
                this.switchTab(tabs[num - 1]);
            }
        }

        // F5 pour actualiser les données
        if (event.key === 'F5' && !event.ctrlKey) {
            event.preventDefault();
            this.loadTabData(this.currentTab);
            authManager.showSuccess('Données actualisées');
        }
    }

    // ========== ACTUALISATION AUTOMATIQUE ==========

    enableAutoRefresh(intervalMinutes = 5) {
        if (this.refreshInterval) {
            clearInterval(this.refreshInterval);
        }

        this.refreshInterval = setInterval(() => {
            this.loadTabData(this.currentTab);
            console.log('Actualisation automatique des données');
        }, intervalMinutes * 60 * 1000);

        this.autoRefreshEnabled = true;
    }

    disableAutoRefresh() {
        if (this.refreshInterval) {
            clearInterval(this.refreshInterval);
            this.refreshInterval = null;
        }
        this.autoRefreshEnabled = false;
    }
}

// Instance globale
const dashboardController = new DashboardController();

// Initialisation au chargement de la page
document.addEventListener('DOMContentLoaded', () => {
    // Attendre un peu que tous les scripts soient chargés
    setTimeout(() => {
        dashboardController.initialize();
    }, 500);
});
