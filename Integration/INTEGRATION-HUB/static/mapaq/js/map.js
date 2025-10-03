/**
 * Gestion de la carte interactive Leaflet pour le dashboard MAPAQ
 */

class MapManager {
    constructor() {
        this.map = null;
        this.markers = [];
        this.clusters = [];
        this.heatmapLayer = null;
        this.clustersLayer = null;
        
        // Coordonnées par défaut (Montréal)
        this.defaultCenter = [45.5017, -73.5673];
        this.defaultZoom = 11;
        
        // Styles des marqueurs selon le risque
        this.riskStyles = {
            HIGH: {
                color: '#ef4444',
                fillColor: '#ef4444',
                fillOpacity: 0.8,
                radius: 8
            },
            MEDIUM: {
                color: '#f59e0b',
                fillColor: '#f59e0b',
                fillOpacity: 0.8,
                radius: 6
            },
            LOW: {
                color: '#10b981',
                fillColor: '#10b981',
                fillOpacity: 0.8,
                radius: 4
            }
        };
    }

    // ========== INITIALISATION ==========

    async initialize() {
        try {
            // Initialiser la carte Leaflet
            this.map = L.map('map').setView(this.defaultCenter, this.defaultZoom);

            // Ajouter les tuiles OpenStreetMap
            L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
                attribution: '© OpenStreetMap contributors',
                maxZoom: 18
            }).addTo(this.map);

            // Configurer les contrôles
            this.setupControls();

            // Charger les données initiales
            await this.loadRestaurants();

            console.log('Carte initialisée avec succès');
        } catch (error) {
            console.error('Erreur initialisation carte:', error);
            this.showMapError('Impossible de charger la carte');
        }
    }

    setupControls() {
        // Bouton pour afficher/masquer les clusters
        const showClustersBtn = document.getElementById('show-clusters');
        if (showClustersBtn) {
            showClustersBtn.addEventListener('click', () => this.toggleClusters());
        }

        // Bouton pour afficher/masquer la heatmap
        const showHeatmapBtn = document.getElementById('show-heatmap');
        if (showHeatmapBtn) {
            showHeatmapBtn.addEventListener('click', () => this.toggleHeatmap());
        }
    }

    // ========== CHARGEMENT DES DONNÉES ==========

    async loadRestaurants() {
        try {
            // Essayer de charger les vrais données
            const data = await mapaqAPI.makeRequest(
                () => mapaqAPI.getNearbyRestaurants(
                    this.defaultCenter[0], 
                    this.defaultCenter[1], 
                    50, // 50km de rayon
                    200 // Maximum 200 restaurants
                ),
                false // Pas de loading modal pour la carte
            );

            if (data && data.restaurants && data.restaurants.length > 0) {
                this.displayRestaurants(data.restaurants);
            } else {
                // Utiliser des données mock si pas de vrais données
                this.displayMockRestaurants();
            }
        } catch (error) {
            console.log('Utilisation de données mock pour la carte');
            this.displayMockRestaurants();
        }
    }

    async loadClusters() {
        try {
            const data = await mapaqAPI.makeRequest(
                () => mapaqAPI.getSpatialClusters(null, 20),
                false
            );

            if (data && data.clusters && data.clusters.length > 0) {
                this.displayClusters(data.clusters);
            } else {
                this.displayMockClusters();
            }
        } catch (error) {
            console.log('Utilisation de clusters mock');
            this.displayMockClusters();
        }
    }

    // ========== AFFICHAGE DES RESTAURANTS ==========

    displayRestaurants(restaurants) {
        // Nettoyer les marqueurs existants
        this.clearMarkers();

        restaurants.forEach(restaurant => {
            if (restaurant.latitude && restaurant.longitude) {
                const marker = this.createRestaurantMarker(restaurant);
                this.markers.push(marker);
            }
        });

        // Ajuster la vue pour inclure tous les marqueurs
        if (this.markers.length > 0) {
            const group = new L.featureGroup(this.markers);
            this.map.fitBounds(group.getBounds().pad(0.1));
        }
    }

    createRestaurantMarker(restaurant) {
        const riskCategory = restaurant.risk_category || restaurant.categorie_risque || 'LOW';
        const style = this.riskStyles[riskCategory] || this.riskStyles.LOW;

        const marker = L.circleMarker([restaurant.latitude, restaurant.longitude], style);

        // Popup avec informations du restaurant
        const popupContent = this.createRestaurantPopup(restaurant);
        marker.bindPopup(popupContent);

        // Tooltip au survol
        const tooltipContent = `
            <strong>${restaurant.nom || restaurant.name || 'Restaurant'}</strong><br>
            Risque: ${riskCategory}<br>
            Score: ${restaurant.risk_score ? (restaurant.risk_score * 100).toFixed(1) + '%' : 'N/A'}
        `;
        marker.bindTooltip(tooltipContent);

        marker.addTo(this.map);
        return marker;
    }

    createRestaurantPopup(restaurant) {
        const riskCategory = restaurant.risk_category || restaurant.categorie_risque || 'LOW';
        const riskScore = restaurant.risk_score ? (restaurant.risk_score * 100).toFixed(1) : 'N/A';
        const riskClass = riskCategory === 'HIGH' ? 'risk-high' : 
                         riskCategory === 'MEDIUM' ? 'risk-medium' : 'risk-low';

        return `
            <div class="p-3 min-w-64">
                <h4 class="font-bold text-lg mb-2">${restaurant.nom || restaurant.name || 'Restaurant'}</h4>
                
                <div class="space-y-2 text-sm">
                    <div>
                        <strong>Adresse:</strong><br>
                        ${restaurant.adresse || restaurant.address || 'Adresse non disponible'}
                    </div>
                    
                    <div>
                        <strong>Thème:</strong> ${restaurant.theme || 'Non spécifié'}
                    </div>
                    
                    <div>
                        <strong>Niveau de risque:</strong>
                        <span class="font-bold ${riskClass}">
                            ${riskCategory} (${riskScore}%)
                        </span>
                    </div>
                    
                    ${restaurant.last_inspection ? `
                        <div>
                            <strong>Dernière inspection:</strong> 
                            ${new Date(restaurant.last_inspection).toLocaleDateString('fr-CA')}
                        </div>
                    ` : ''}
                    
                    <div class="pt-2 border-t">
                        <button onclick="viewRestaurantDetails('${restaurant.id}')" 
                                class="bg-blue-500 text-white px-3 py-1 rounded text-xs hover:bg-blue-600">
                            Voir détails
                        </button>
                        <button onclick="predictRestaurantRisk('${restaurant.id}')" 
                                class="bg-green-500 text-white px-3 py-1 rounded text-xs hover:bg-green-600 ml-2">
                            Nouvelle prédiction
                        </button>
                    </div>
                </div>
            </div>
        `;
    }

    // ========== AFFICHAGE DES CLUSTERS ==========

    displayClusters(clusters) {
        this.clearClusters();

        clusters.forEach(cluster => {
            const marker = this.createClusterMarker(cluster);
            this.clusters.push(marker);
        });
    }

    createClusterMarker(cluster) {
        const size = Math.max(20, Math.min(60, cluster.restaurant_count * 2));
        const riskColor = cluster.risk_category === 'HIGH' ? '#ef4444' : 
                         cluster.risk_category === 'MEDIUM' ? '#f59e0b' : '#10b981';

        const icon = L.divIcon({
            html: `
                <div style="
                    background-color: ${riskColor};
                    width: ${size}px;
                    height: ${size}px;
                    border-radius: 50%;
                    border: 3px solid white;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.3);
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    color: white;
                    font-weight: bold;
                    font-size: ${Math.max(10, size/4)}px;
                ">
                    ${cluster.restaurant_count}
                </div>
            `,
            className: 'cluster-marker',
            iconSize: [size, size],
            iconAnchor: [size/2, size/2]
        });

        const marker = L.marker([cluster.center_latitude, cluster.center_longitude], { icon });

        // Popup du cluster
        const popupContent = `
            <div class="p-3">
                <h4 class="font-bold text-lg mb-2">Cluster Spatial</h4>
                <div class="space-y-1 text-sm">
                    <div><strong>Restaurants:</strong> ${cluster.restaurant_count}</div>
                    <div><strong>Risque moyen:</strong> 
                        <span class="${cluster.risk_category === 'HIGH' ? 'risk-high' : 
                                      cluster.risk_category === 'MEDIUM' ? 'risk-medium' : 'risk-low'}">
                            ${cluster.risk_category} (${(cluster.avg_risk_score * 100).toFixed(1)}%)
                        </span>
                    </div>
                    <div><strong>Rayon:</strong> ${cluster.radius_km.toFixed(1)} km</div>
                </div>
            </div>
        `;
        marker.bindPopup(popupContent);

        marker.addTo(this.map);
        return marker;
    }

    // ========== CONTRÔLES ==========

    toggleClusters() {
        const btn = document.getElementById('show-clusters');
        
        if (this.clusters.length === 0) {
            // Charger et afficher les clusters
            this.loadClusters();
            btn.classList.add('bg-blue-500', 'text-white');
            btn.classList.remove('bg-blue-100', 'text-blue-700');
        } else {
            // Masquer les clusters
            this.clearClusters();
            btn.classList.remove('bg-blue-500', 'text-white');
            btn.classList.add('bg-blue-100', 'text-blue-700');
        }
    }

    toggleHeatmap() {
        const btn = document.getElementById('show-heatmap');
        
        if (!this.heatmapLayer) {
            // Créer et afficher la heatmap
            this.createHeatmap();
            btn.classList.add('bg-red-500', 'text-white');
            btn.classList.remove('bg-red-100', 'text-red-700');
        } else {
            // Masquer la heatmap
            this.map.removeLayer(this.heatmapLayer);
            this.heatmapLayer = null;
            btn.classList.remove('bg-red-500', 'text-white');
            btn.classList.add('bg-red-100', 'text-red-700');
        }
    }

    createHeatmap() {
        // Simuler des données de heatmap basées sur les marqueurs
        const heatmapData = this.markers.map(marker => {
            const latlng = marker.getLatLng();
            return [latlng.lat, latlng.lng, Math.random()]; // Intensité aléatoire pour la démo
        });

        if (heatmapData.length > 0) {
            // Note: Pour une vraie heatmap, il faudrait inclure leaflet-heat plugin
            // Ici on simule avec des cercles semi-transparents
            this.heatmapLayer = L.layerGroup();
            
            heatmapData.forEach(point => {
                const circle = L.circle([point[0], point[1]], {
                    radius: 1000,
                    fillColor: '#ff0000',
                    color: '#ff0000',
                    weight: 1,
                    opacity: 0.3,
                    fillOpacity: point[2] * 0.5
                });
                this.heatmapLayer.addLayer(circle);
            });
            
            this.heatmapLayer.addTo(this.map);
        }
    }

    // ========== UTILITAIRES ==========

    clearMarkers() {
        this.markers.forEach(marker => {
            this.map.removeLayer(marker);
        });
        this.markers = [];
    }

    clearClusters() {
        this.clusters.forEach(cluster => {
            this.map.removeLayer(cluster);
        });
        this.clusters = [];
    }

    showMapError(message) {
        const mapElement = document.getElementById('map');
        if (mapElement) {
            mapElement.innerHTML = `
                <div class="flex items-center justify-center h-full bg-gray-100 rounded-lg">
                    <div class="text-center text-gray-500">
                        <i class="fas fa-exclamation-triangle text-4xl mb-4"></i>
                        <p>${message}</p>
                    </div>
                </div>
            `;
        }
    }

    // ========== DONNÉES MOCK ==========

    displayMockRestaurants() {
        const mockRestaurants = [
            {
                id: 'rest_001',
                nom: 'Restaurant Le Gourmet',
                adresse: '1234 Rue Sainte-Catherine, Montréal',
                latitude: 45.5017,
                longitude: -73.5673,
                theme: 'RESTAURANT',
                risk_category: 'HIGH',
                risk_score: 0.85
            },
            {
                id: 'rest_002',
                nom: 'Café Central',
                adresse: '567 Avenue du Parc, Montréal',
                latitude: 45.5200,
                longitude: -73.5800,
                theme: 'CAFE',
                risk_category: 'MEDIUM',
                risk_score: 0.45
            },
            {
                id: 'rest_003',
                nom: 'Fast Food Express',
                adresse: '890 Boulevard Saint-Laurent, Montréal',
                latitude: 45.4900,
                longitude: -73.5500,
                theme: 'FAST_FOOD',
                risk_category: 'LOW',
                risk_score: 0.25
            },
            {
                id: 'rest_004',
                nom: 'Boulangerie Artisanale',
                adresse: '321 Rue de la Montagne, Montréal',
                latitude: 45.5100,
                longitude: -73.5600,
                theme: 'BOULANGERIE',
                risk_category: 'LOW',
                risk_score: 0.15
            },
            {
                id: 'rest_005',
                nom: 'Restaurant Familial',
                adresse: '654 Avenue Papineau, Montréal',
                latitude: 45.5300,
                longitude: -73.5400,
                theme: 'RESTAURANT',
                risk_category: 'MEDIUM',
                risk_score: 0.55
            }
        ];

        this.displayRestaurants(mockRestaurants);
    }

    displayMockClusters() {
        const mockClusters = [
            {
                center_latitude: 45.5017,
                center_longitude: -73.5673,
                restaurant_count: 25,
                avg_risk_score: 0.72,
                risk_category: 'HIGH',
                radius_km: 1.5
            },
            {
                center_latitude: 45.4800,
                center_longitude: -73.5900,
                restaurant_count: 15,
                avg_risk_score: 0.45,
                risk_category: 'MEDIUM',
                radius_km: 2.1
            },
            {
                center_latitude: 45.5300,
                center_longitude: -73.5400,
                restaurant_count: 8,
                avg_risk_score: 0.25,
                risk_category: 'LOW',
                radius_km: 1.8
            }
        ];

        this.displayClusters(mockClusters);
    }
}

// Instance globale
const mapManager = new MapManager();

// Fonctions globales pour les popups
window.viewRestaurantDetails = function(restaurantId) {
    console.log('Voir détails restaurant:', restaurantId);
    authManager.showSuccess('Fonctionnalité en développement');
};

window.predictRestaurantRisk = function(restaurantId) {
    console.log('Prédire risque restaurant:', restaurantId);
    authManager.showSuccess('Fonctionnalité en développement');
};
