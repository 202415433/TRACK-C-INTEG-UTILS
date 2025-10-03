/**
 * FACE Financial Calculator - Vue.js Application
 * Interface web moderne pour remplacer l'interface C# de Track A
 */

const { createApp } = Vue;

createApp({
    data() {
        return {
            // État de l'application
            isLoading: false,
            isConnected: false,
            notification: null,
            showMobileMenu: false,
            
            // Token d'authentification
            authToken: null,
            
            // Formulaire de simulation
            simulationForm: {
                session_name: '',
                restaurant_theme: 'casual_dining',
                revenue_size: 'medium',
                kitchen_size_sqm: 80,
                kitchen_workstations: 4,
                daily_capacity: 120,
                staff_count: 8,
                staff_experience_level: 'intermediate',
                training_hours_needed: 40,
                equipment_age_years: 3,
                equipment_condition: 'good',
                equipment_value: 150000,
                location_rent_sqm: 45
            },
            
            // Résultats de simulation
            simulationResult: null,
            
            // Historique des simulations
            simulationHistory: [],
            
            // Graphique des coûts
            costChart: null,
            
            // Configuration API
            apiBaseUrl: window.location.origin,
            
            // Labels pour l'interface
            themeLabels: {
                'fast_food': 'Fast Food',
                'casual_dining': 'Casual Dining',
                'fine_dining': 'Fine Dining',
                'cloud_kitchen': 'Cloud Kitchen',
                'food_truck': 'Food Truck'
            }
        }
    },
    
    async mounted() {
        console.log('🚀 FACE Calculator - Interface Web Initialisée');
        
        // Initialiser l'application
        await this.initializeApp();
        
        // Générer un nom de session par défaut
        this.generateDefaultSessionName();
        
        // Vérifier la connexion périodiquement
        setInterval(this.checkConnection, 30000);
    },
    
    methods: {
        /**
         * Toggle du menu mobile
         */
        toggleMobileMenu() {
            this.showMobileMenu = !this.showMobileMenu;
        },
        
        /**
         * Initialise l'application
         */
        async initializeApp() {
            try {
                // Récupérer le token d'authentification
                await this.getAuthToken();
                
                // Vérifier la connexion
                await this.checkConnection();
                
                // Charger l'historique des simulations
                await this.loadSimulationHistory();
                
                this.showNotification('Application initialisée avec succès');
                
            } catch (error) {
                console.error('Erreur initialisation:', error);
                this.showNotification('Erreur lors de l\'initialisation', 'error');
            }
        },
        
        /**
         * Récupère le token d'authentification
         */
        async getAuthToken() {
            try {
                const response = await axios.get(`${this.apiBaseUrl}/auth/test-tokens`);
                this.authToken = response.data.user_token;
                
                // Configurer axios avec le token
                axios.defaults.headers.common['Authorization'] = `Bearer ${this.authToken}`;
                
            } catch (error) {
                console.error('Erreur récupération token:', error);
                throw error;
            }
        },
        
        /**
         * Vérifie la connexion au serveur
         */
        async checkConnection() {
            try {
                const response = await axios.get(`${this.apiBaseUrl}/api/v1/face/health`);
                this.isConnected = response.status === 200;
                
            } catch (error) {
                this.isConnected = false;
                console.error('Connexion serveur échouée:', error);
            }
        },
        
        /**
         * Génère un nom de session par défaut
         */
        generateDefaultSessionName() {
            const now = new Date();
            const timestamp = now.toLocaleString('fr-FR', {
                day: '2-digit',
                month: '2-digit',
                year: 'numeric',
                hour: '2-digit',
                minute: '2-digit'
            });
            this.simulationForm.session_name = `Simulation ${timestamp}`;
        },
        
        /**
         * Lance une simulation financière
         */
        async runSimulation() {
            if (this.isLoading) return;
            
            this.isLoading = true;
            
            try {
                console.log('🧮 Lancement simulation:', this.simulationForm);
                
                const response = await axios.post(
                    `${this.apiBaseUrl}/api/v1/face/simulate`,
                    this.simulationForm
                );
                
                this.simulationResult = response.data;
                
                // Ajouter à l'historique
                this.simulationHistory.unshift(this.simulationResult);
                
                // Mettre à jour le graphique
                this.$nextTick(() => {
                    this.updateCostChart();
                });
                
                // Générer un nouveau nom de session
                this.generateDefaultSessionName();
                
                this.showNotification('Simulation terminée avec succès');
                
            } catch (error) {
                console.error('Erreur simulation:', error);
                this.showNotification('Erreur lors de la simulation', 'error');
                
            } finally {
                this.isLoading = false;
            }
        },
        
        /**
         * Met à jour le graphique des coûts
         */
        updateCostChart() {
            if (!this.simulationResult) return;
            
            const ctx = document.getElementById('costChart');
            if (!ctx) return;
            
            // Détruire le graphique existant
            if (this.costChart) {
                this.costChart.destroy();
            }
            
            const results = this.simulationResult.results;
            
            this.costChart = new Chart(ctx, {
                type: 'doughnut',
                data: {
                    labels: ['Personnel', 'Équipement', 'Immobilier', 'Opérationnel'],
                    datasets: [{
                        data: [
                            results.staff_costs,
                            results.equipment_costs,
                            results.location_costs,
                            results.operational_costs
                        ],
                        backgroundColor: [
                            '#3B82F6', // Bleu
                            '#F59E0B', // Orange
                            '#8B5CF6', // Violet
                            '#EF4444'  // Rouge
                        ],
                        borderWidth: 2,
                        borderColor: '#ffffff'
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: {
                                padding: 15,
                                usePointStyle: true,
                                font: {
                                    size: 12
                                }
                            }
                        },
                        tooltip: {
                            callbacks: {
                                label: (context) => {
                                    const label = context.label || '';
                                    const value = this.formatCurrency(context.parsed);
                                    const percentage = ((context.parsed / results.total_cost) * 100).toFixed(1);
                                    return `${label}: ${value} (${percentage}%)`;
                                }
                            }
                        }
                    }
                }
            });
        },
        
        /**
         * Exporte une simulation
         */
        async exportSimulation(format, simulationId = null) {
            try {
                const targetId = simulationId || this.simulationResult?.simulation_id;
                
                if (!targetId) {
                    this.showNotification('Aucune simulation à exporter', 'error');
                    return;
                }
                
                const response = await axios.post(
                    `${this.apiBaseUrl}/api/v1/face/export`,
                    {
                        simulation_id: targetId,
                        format: format,
                        include_details: true
                    }
                );
                
                // Télécharger le fichier
                const downloadUrl = `${this.apiBaseUrl}${response.data.download_url}`;
                const link = document.createElement('a');
                link.href = downloadUrl;
                link.download = response.data.filename;
                document.body.appendChild(link);
                link.click();
                document.body.removeChild(link);
                
                this.showNotification(`Export ${format.toUpperCase()} généré avec succès`);
                
            } catch (error) {
                console.error('Erreur export:', error);
                this.showNotification('Erreur lors de l\'export', 'error');
            }
        },
        
        /**
         * Charge l'historique des simulations
         */
        async loadSimulationHistory() {
            try {
                // Pour l'instant, on utilise les scénarios existants
                const response = await axios.get(`${this.apiBaseUrl}/api/v1/face/scenarios`);
                
                // Convertir les scénarios en format historique
                this.simulationHistory = response.data.scenarios.map(scenario => ({
                    simulation_id: scenario.scenario_id,
                    parameters: {
                        session_name: scenario.session_name,
                        restaurant_theme: scenario.restaurant_theme
                    },
                    results: {
                        total_cost: scenario.total_cost
                    },
                    created_at: scenario.created_at
                }));
                
            } catch (error) {
                console.error('Erreur chargement historique:', error);
            }
        },
        
        /**
         * Charge une simulation existante
         */
        loadSimulation(simulation) {
            // Charger les paramètres dans le formulaire
            if (simulation.parameters) {
                Object.assign(this.simulationForm, simulation.parameters);
            }
            
            // Afficher les résultats
            this.simulationResult = simulation;
            
            // Mettre à jour le graphique
            this.$nextTick(() => {
                this.updateCostChart();
            });
            
            this.showNotification('Simulation chargée');
        },
        
        /**
         * Affiche une notification
         */
        showNotification(message, type = 'success') {
            this.notification = message;
            
            setTimeout(() => {
                this.notification = null;
            }, 3000);
        },
        
        /**
         * Formate un montant en devise
         */
        formatCurrency(amount) {
            if (typeof amount !== 'number') return 'N/A';
            
            return new Intl.NumberFormat('fr-CA', {
                style: 'currency',
                currency: 'CAD',
                minimumFractionDigits: 0,
                maximumFractionDigits: 0
            }).format(amount);
        },
        
        /**
         * Formate une date
         */
        formatDate(dateString) {
            if (!dateString) return 'N/A';
            
            const date = new Date(dateString);
            return date.toLocaleString('fr-FR', {
                day: '2-digit',
                month: '2-digit',
                year: 'numeric',
                hour: '2-digit',
                minute: '2-digit'
            });
        },
        
        /**
         * Retourne le label d'un thème
         */
        getThemeLabel(theme) {
            return this.themeLabels[theme] || theme;
        },
        
        /**
         * Valide le formulaire
         */
        validateForm() {
            const form = this.simulationForm;
            
            // Validations de base
            if (!form.session_name.trim()) {
                this.showNotification('Le nom de session est requis', 'error');
                return false;
            }
            
            if (form.kitchen_size_sqm <= 0) {
                this.showNotification('La taille de cuisine doit être positive', 'error');
                return false;
            }
            
            if (form.daily_capacity <= 0) {
                this.showNotification('La capacité quotidienne doit être positive', 'error');
                return false;
            }
            
            if (form.staff_count <= 0) {
                this.showNotification('Le nombre d\'employés doit être positif', 'error');
                return false;
            }
            
            if (form.equipment_value < 0) {
                this.showNotification('La valeur d\'équipement ne peut pas être négative', 'error');
                return false;
            }
            
            // Validation de cohérence
            const capacityPerStaff = form.daily_capacity / form.staff_count;
            if (capacityPerStaff > 100) {
                this.showNotification('Capacité trop élevée par rapport au personnel (max 100 couverts/employé)', 'error');
                return false;
            }
            
            const capacityPerSqm = form.daily_capacity / form.kitchen_size_sqm;
            if (capacityPerSqm > 10) {
                this.showNotification('Capacité trop élevée pour la taille de cuisine (max 10 couverts/m²)', 'error');
                return false;
            }
            
            return true;
        }
    },
    
    watch: {
        // Surveiller les changements du formulaire pour validation en temps réel
        simulationForm: {
            handler(newForm) {
                // Validation en temps réel (optionnelle)
                // this.validateForm();
            },
            deep: true
        }
    }
}).mount('#app');
