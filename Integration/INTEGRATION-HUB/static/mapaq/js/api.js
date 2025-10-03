/**
 * Client API pour le dashboard MAPAQ
 */

class MapaqAPI {
    constructor() {
        this.baseUrl = '/api/v1/mapaq';
    }

    // ========== HEALTH & STATUS ==========
    
    async getHealth() {
        try {
            const response = await axios.get(`${this.baseUrl}/health`);
            return response.data;
        } catch (error) {
            console.error('Erreur health check:', error);
            throw error;
        }
    }

    // ========== PRÉDICTIONS ==========
    
    async predictRisk(restaurantData) {
        try {
            const response = await axios.post(`${this.baseUrl}/predict`, {
                restaurant: restaurantData,
                options: { use_cache: true }
            });
            return response.data;
        } catch (error) {
            console.error('Erreur prédiction:', error);
            throw error;
        }
    }

    async getUserPredictions(filters = {}) {
        try {
            const response = await axios.get(`${this.baseUrl}/predictions`, {
                params: filters
            });
            return response.data;
        } catch (error) {
            console.error('Erreur récupération prédictions:', error);
            throw error;
        }
    }

    async getPredictionDetails(predictionId) {
        try {
            const response = await axios.get(`${this.baseUrl}/predictions/${predictionId}`);
            return response.data;
        } catch (error) {
            console.error('Erreur détails prédiction:', error);
            throw error;
        }
    }

    // ========== DASHBOARD DATA ==========
    
    async getDashboardData(filters = {}) {
        try {
            const response = await axios.get(`${this.baseUrl}/dashboard`, {
                params: filters
            });
            return response.data;
        } catch (error) {
            console.error('Erreur données dashboard:', error);
            throw error;
        }
    }

    // ========== ANALYSE BATCH ==========
    
    async analyzeBatch(restaurants, analysisType = 'risk_assessment') {
        try {
            const response = await axios.post(`${this.baseUrl}/analyze`, {
                restaurants: restaurants,
                analysis_type: analysisType
            });
            return response.data;
        } catch (error) {
            console.error('Erreur analyse batch:', error);
            throw error;
        }
    }

    // ========== RESTAURANTS ==========
    
    async getNearbyRestaurants(latitude, longitude, radius = 5.0, limit = 50) {
        try {
            const response = await axios.get(`${this.baseUrl}/restaurants/nearby`, {
                params: {
                    latitude: latitude,
                    longitude: longitude,
                    radius_km: radius,
                    limit: limit
                }
            });
            return response.data;
        } catch (error) {
            console.error('Erreur restaurants proximité:', error);
            throw error;
        }
    }

    // ========== GÉOCODAGE ==========
    
    async geocodeAddress(address, provider = null, useCache = true) {
        try {
            const response = await axios.post(`${this.baseUrl}/geocode`, null, {
                params: {
                    address: address,
                    provider: provider,
                    use_cache: useCache
                }
            });
            return response.data;
        } catch (error) {
            console.error('Erreur géocodage:', error);
            throw error;
        }
    }

    async batchGeocode(addresses, maxConcurrent = 5) {
        try {
            const response = await axios.post(`${this.baseUrl}/geocode/batch`, {
                addresses: addresses,
                max_concurrent: maxConcurrent
            });
            return response.data;
        } catch (error) {
            console.error('Erreur géocodage batch:', error);
            throw error;
        }
    }

    // ========== SPATIAL ==========
    
    async getSpatialClusters(zone = null, maxClusters = 15) {
        try {
            const response = await axios.get(`${this.baseUrl}/spatial/clusters`, {
                params: {
                    zone: zone,
                    max_clusters: maxClusters
                }
            });
            return response.data;
        } catch (error) {
            console.error('Erreur clusters spatiaux:', error);
            throw error;
        }
    }

    async getSpatialStats(zone = null) {
        try {
            const response = await axios.get(`${this.baseUrl}/spatial/stats`, {
                params: { zone: zone }
            });
            return response.data;
        } catch (error) {
            console.error('Erreur stats spatiales:', error);
            throw error;
        }
    }

    async optimizeRoute(restaurantIds) {
        try {
            const response = await axios.post(`${this.baseUrl}/spatial/route`, {
                restaurant_ids: restaurantIds
            });
            return response.data;
        } catch (error) {
            console.error('Erreur optimisation itinéraire:', error);
            throw error;
        }
    }

    // ========== STATISTIQUES ADMIN ==========
    
    async getGeocodingStats() {
        try {
            const response = await axios.get(`${this.baseUrl}/geocoding/stats`);
            return response.data;
        } catch (error) {
            console.error('Erreur stats géocodage:', error);
            throw error;
        }
    }

    // ========== UTILITAIRES ==========
    
    showLoading() {
        const modal = document.getElementById('loading-modal');
        if (modal) {
            modal.classList.remove('hidden');
        }
    }

    hideLoading() {
        const modal = document.getElementById('loading-modal');
        if (modal) {
            modal.classList.add('hidden');
        }
    }

    async makeRequest(requestFn, showLoading = true) {
        try {
            if (showLoading) this.showLoading();
            const result = await requestFn();
            return result;
        } catch (error) {
            console.error('Erreur API:', error);
            
            let errorMessage = 'Erreur de connexion au serveur';
            if (error.response) {
                errorMessage = error.response.data?.detail || `Erreur ${error.response.status}`;
            }
            
            authManager.showError(errorMessage);
            throw error;
        } finally {
            if (showLoading) this.hideLoading();
        }
    }

    // ========== DONNÉES MOCK POUR DÉVELOPPEMENT ==========
    
    getMockDashboardData() {
        return {
            total_restaurants: 1247,
            high_risk_count: 89,
            predictions_count: 3456,
            model_accuracy: 0.847,
            risk_distribution: {
                'HIGH': 89,
                'MEDIUM': 312,
                'LOW': 846
            },
            temporal_trends: [
                { date: '2024-09-01', high_risk: 12, medium_risk: 45, low_risk: 78 },
                { date: '2024-09-02', high_risk: 15, medium_risk: 42, low_risk: 81 },
                { date: '2024-09-03', high_risk: 9, medium_risk: 48, low_risk: 85 },
                { date: '2024-09-04', high_risk: 18, medium_risk: 39, low_risk: 79 },
                { date: '2024-09-05', high_risk: 14, medium_risk: 44, low_risk: 82 }
            ],
            recent_alerts: [
                {
                    id: 1,
                    type: 'HIGH_RISK',
                    restaurant: 'Restaurant ABC',
                    message: 'Score de risque élevé détecté (0.89)',
                    timestamp: '2024-10-01T10:30:00'
                },
                {
                    id: 2,
                    type: 'CLUSTER_ALERT',
                    restaurant: 'Zone Montréal-Centre',
                    message: 'Nouveau cluster à risque identifié',
                    timestamp: '2024-10-01T09:15:00'
                }
            ]
        };
    }

    getMockSpatialData() {
        return {
            total_restaurants: 1247,
            geographic_coverage_km2: 4567.8,
            density_per_km2: 0.27,
            cluster_count: 12,
            hotspot_count: 5,
            clusters: [
                {
                    center_latitude: 45.5017,
                    center_longitude: -73.5673,
                    restaurant_count: 45,
                    avg_risk_score: 0.72,
                    risk_category: 'HIGH'
                },
                {
                    center_latitude: 45.4215,
                    center_longitude: -75.6972,
                    restaurant_count: 32,
                    avg_risk_score: 0.45,
                    risk_category: 'MEDIUM'
                }
            ]
        };
    }
}

// Instance globale
const mapaqAPI = new MapaqAPI();
