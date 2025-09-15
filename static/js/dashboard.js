// ===========================================
// File: static/js/dashboard.js
// Purpose: JavaScript pour tableau de bord
// ===========================================

// Configuration globale
window.TrackC = window.TrackC || {};
window.TrackC.dashboard = window.TrackC.dashboard || {};
window.TrackC.charts = window.TrackC.charts || {};

/**
 * Initialise le tableau de bord
 */
function initializeDashboard() {
    console.log('📊 Initialisation tableau de bord');
    
    // Charger les données
    loadDashboardData();
    
    // Initialiser les événements
    setupDashboardEventListeners();
    
    // Mettre à jour les statistiques
    updateDashboardStats();
}

/**
 * Initialise les graphiques
 */
function initializeCharts() {
    // Graphique évolution des coûts
    initializeCostTrendChart();
    
    // Graphique distribution des risques
    initializeRiskDistributionChart();
}

/**
 * Initialise le graphique d'évolution des coûts
 */
function initializeCostTrendChart() {
    const canvas = document.getElementById('costTrendChart');
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    const data = window.chartData?.costTrend;
    
    if (!data) return;
    
    new Chart(ctx, {
        type: 'line',
        data: data,
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: 'Évolution des Coûts SPV'
                },
                legend: {
                    position: 'bottom'
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return formatCurrency(value);
                        }
                    }
                }
            },
            interaction: {
                intersect: false,
                mode: 'index'
            }
        }
    });
}

/**
 * Initialise le graphique de distribution des risques
 */
function initializeRiskDistributionChart() {
    const canvas = document.getElementById('riskDistributionChart');
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    const data = window.chartData?.riskDistribution;
    
    if (!data) return;
    
    new Chart(ctx, {
        type: 'doughnut',
        data: data,
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: 'Distribution des Risques MAPAQ'
                },
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

/**
 * Configure les écouteurs d'événements
 */
function setupDashboardEventListeners() {
    // Boutons d'action du tableau
    setupTableActions();
    
    // Filtres et recherche
    setupFilters();
    
    // Événements de rafraîchissement
    setupRefreshEvents();
}

/**
 * Configure les actions du tableau
 */
function setupTableActions() {
    // Boutons d'action des lignes
    document.addEventListener('click', function(event) {
        if (event.target.matches('[data-action]')) {
            const action = event.target.dataset.action;
            const rowId = event.target.closest('tr')?.dataset.id;
            
            handleTableAction(action, rowId);
        }
    });
    
    // Sélection des lignes
    document.addEventListener('change', function(event) {
        if (event.target.matches('.tc-table-checkbox')) {
            handleRowSelection(event.target);
        }
    });
}

/**
 * Gère les actions du tableau
 */
function handleTableAction(action, rowId) {
    switch (action) {
        case 'viewDetails':
            viewItemDetails(rowId);
            break;
        case 'duplicate':
            duplicateItem(rowId);
            break;
        case 'export':
            exportItem(rowId);
            break;
        default:
            console.warn('Action inconnue:', action);
    }
}

/**
 * Affiche les détails d'un élément
 */
function viewItemDetails(itemId) {
    if (!itemId) return;
    
    // Déterminer le type d'élément
    const itemType = itemId.startsWith('sim_') ? 'simulation' : 'prediction';
    
    if (itemType === 'simulation') {
        window.location.href = `/simulate?id=${itemId}`;
    } else {
        window.location.href = `/predict?id=${itemId}`;
    }
}

/**
 * Duplique un élément
 */
function duplicateItem(itemId) {
    if (!itemId) return;
    
    showDashboardAlert(`Duplication de ${itemId} en cours...`, 'info');
    
    // Ici on pourrait faire un appel API pour dupliquer
    setTimeout(() => {
        showDashboardAlert('Élément dupliqué avec succès', 'success');
        refreshDashboard();
    }, 1000);
}

/**
 * Exporte un élément
 */
function exportItem(itemId) {
    if (!itemId) return;
    
    showDashboardAlert(`Export de ${itemId} en cours...`, 'info');
    
    // Simulation d'export
    setTimeout(() => {
        showDashboardAlert('Export terminé', 'success');
    }, 500);
}

/**
 * Gère la sélection des lignes
 */
function handleRowSelection(checkbox) {
    const row = checkbox.closest('tr');
    if (!row) return;
    
    if (checkbox.checked) {
        row.classList.add('tc-table-row-selected');
    } else {
        row.classList.remove('tc-table-row-selected');
    }
    
    updateSelectionActions();
}

/**
 * Met à jour les actions de sélection
 */
function updateSelectionActions() {
    const selectedRows = document.querySelectorAll('.tc-table-row-selected');
    const selectionActions = document.getElementById('selection-actions');
    
    if (selectionActions) {
        if (selectedRows.length > 0) {
            selectionActions.style.display = 'block';
            selectionActions.querySelector('.selection-count').textContent = selectedRows.length;
        } else {
            selectionActions.style.display = 'none';
        }
    }
}

/**
 * Configure les filtres
 */
function setupFilters() {
    const searchInput = document.querySelector('.tc-table-search input');
    if (searchInput) {
        searchInput.addEventListener('input', debounce(handleSearch, 300));
    }
    
    const filterSelects = document.querySelectorAll('.tc-table-filter select');
    filterSelects.forEach(select => {
        select.addEventListener('change', handleFilter);
    });
}

/**
 * Gère la recherche
 */
function handleSearch(event) {
    const query = event.target.value.toLowerCase();
    const rows = document.querySelectorAll('.tc-table tbody tr');
    
    rows.forEach(row => {
        const text = row.textContent.toLowerCase();
        if (text.includes(query)) {
            row.style.display = '';
        } else {
            row.style.display = 'none';
        }
    });
}

/**
 * Gère les filtres
 */
function handleFilter(event) {
    const filterType = event.target.dataset.filter;
    const filterValue = event.target.value;
    
    // Appliquer le filtre selon le type
    applyTableFilter(filterType, filterValue);
}

/**
 * Applique un filtre au tableau
 */
function applyTableFilter(type, value) {
    const rows = document.querySelectorAll('.tc-table tbody tr');
    
    rows.forEach(row => {
        let shouldShow = true;
        
        if (value && value !== 'all') {
            const cellValue = row.querySelector(`[data-${type}]`)?.textContent || '';
            shouldShow = cellValue.toLowerCase().includes(value.toLowerCase());
        }
        
        row.style.display = shouldShow ? '' : 'none';
    });
}

/**
 * Configure les événements de rafraîchissement
 */
function setupRefreshEvents() {
    // Bouton de rafraîchissement manuel
    const refreshBtn = document.querySelector('[onclick="refreshDashboard()"]');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', refreshDashboard);
    }
}

/**
 * Démarre le rafraîchissement automatique
 */
function startAutoRefresh() {
    const interval = window.TrackC.refreshInterval || 30000;
    
    setInterval(() => {
        refreshDashboard(true); // true = silencieux
    }, interval);
}

/**
 * Rafraîchit le tableau de bord
 */
function refreshDashboard(silent = false) {
    if (!silent) {
        showDashboardAlert('Actualisation en cours...', 'info');
    }
    
    // Mettre à jour les statistiques
    updateDashboardStats();
    
    // Recharger les données du tableau
    loadDashboardData();
    
    // Mettre à jour les graphiques
    updateCharts();
    
    if (!silent) {
        setTimeout(() => {
            showDashboardAlert('Tableau de bord actualisé', 'success');
        }, 1000);
    }
}

/**
 * Charge les données du tableau de bord
 */
async function loadDashboardData() {
    try {
        // Ici on ferait des appels API réels
        // const response = await fetch('/api/dashboard/data');
        // const data = await response.json();
        
        // Pour la démo, on simule les données
        const mockData = {
            stats: {
                simulations: 24,
                predictions: 18,
                avgCost: 67200,
                avgRisk: 'medium'
            },
            recentActivity: [
                // Données déjà présentes dans le HTML
            ]
        };
        
        window.TrackC.dashboard.data = mockData;
        
    } catch (error) {
        console.error('Erreur chargement données:', error);
        showDashboardAlert('Erreur lors du chargement des données', 'error');
    }
}

/**
 * Met à jour les statistiques
 */
function updateDashboardStats() {
    const data = window.TrackC.dashboard.data;
    if (!data) return;
    
    // Mettre à jour les cartes de statistiques
    updateStatCard('dash-simulations', data.stats.simulations);
    updateStatCard('dash-predictions', data.stats.predictions);
    updateStatCard('dash-avg-cost', formatCurrency(data.stats.avgCost));
    updateStatCard('dash-avg-risk', data.stats.avgRisk);
}

/**
 * Met à jour une carte de statistique
 */
function updateStatCard(cardId, value) {
    const card = document.getElementById(cardId);
    if (card) {
        const valueElement = card.querySelector('.tc-stat-value');
        if (valueElement) {
            valueElement.textContent = value;
        }
    }
}

/**
 * Met à jour les graphiques
 */
function updateCharts() {
    // Ici on pourrait mettre à jour les données des graphiques
    // et les redessiner si nécessaire
}

/**
 * Bascule le thème
 */
function toggleTheme() {
    const currentTheme = window.TrackC.currentTheme || 'light';
    const newTheme = currentTheme === 'light' ? 'dark' : 'light';
    
    document.documentElement.setAttribute('data-theme', newTheme);
    window.TrackC.currentTheme = newTheme;
    
    // Sauvegarder la préférence
    try {
        localStorage.setItem('trackc_theme', newTheme);
    } catch (error) {
        console.warn('Impossible de sauvegarder le thème:', error);
    }
    
    // Mettre à jour l'icône du bouton
    const themeBtn = document.querySelector('[onclick="toggleTheme()"]');
    if (themeBtn) {
        const icon = themeBtn.querySelector('i');
        if (icon) {
            icon.className = newTheme === 'dark' ? 'fas fa-sun' : 'fas fa-moon';
        }
    }
    
    showDashboardAlert(`Thème ${newTheme === 'dark' ? 'sombre' : 'clair'} activé`, 'info');
}

/**
 * Ouvre les paramètres du tableau de bord
 */
function openDashboardSettings() {
    showDashboardAlert('Paramètres en cours de développement', 'info');
}

/**
 * Exporte les données du tableau de bord
 */
function exportDashboardData() {
    const data = window.TrackC.dashboard.data;
    if (!data) {
        showDashboardAlert('Aucune donnée à exporter', 'warning');
        return;
    }
    
    // Export JSON
    const dataStr = JSON.stringify(data, null, 2);
    const dataBlob = new Blob([dataStr], {type: 'application/json'});
    const url = URL.createObjectURL(dataBlob);
    
    const link = document.createElement('a');
    link.href = url;
    link.download = `dashboard-data-${new Date().toISOString().split('T')[0]}.json`;
    link.click();
    
    URL.revokeObjectURL(url);
    showDashboardAlert('Export terminé', 'success');
}

/**
 * Affiche une alerte
 */
function showDashboardAlert(message, type = 'info') {
    const alertContainer = document.querySelector('.tc-alerts-container') || createAlertContainer();
    
    const alert = document.createElement('div');
    alert.className = `tc-alert tc-alert-${type} tc-alert-dismissible`;
    alert.innerHTML = `
        <div class="tc-alert-content">
            <i class="tc-alert-icon fas fa-${getAlertIcon(type)}"></i>
            <span class="tc-alert-message">${message}</span>
        </div>
        <button class="tc-alert-close" onclick="this.parentElement.remove()">
            <i class="fas fa-times"></i>
        </button>
    `;
    
    alertContainer.appendChild(alert);
    
    // Auto-dismiss après 3 secondes pour les infos
    if (type === 'info') {
        setTimeout(() => {
            if (alert.parentElement) {
                alert.remove();
            }
        }, 3000);
    }
}

/**
 * Crée le conteneur d'alertes
 */
function createAlertContainer() {
    const container = document.createElement('div');
    container.className = 'tc-alerts-container';
    
    const main = document.querySelector('.tc-main');
    if (main) {
        main.insertBefore(container, main.firstChild);
    }
    
    return container;
}

/**
 * Retourne l'icône pour un type d'alerte
 */
function getAlertIcon(type) {
    const icons = {
        'success': 'check-circle',
        'error': 'exclamation-circle',
        'warning': 'exclamation-triangle',
        'info': 'info-circle'
    };
    return icons[type] || 'info-circle';
}

/**
 * Formate une valeur monétaire
 */
function formatCurrency(value) {
    return new Intl.NumberFormat('fr-FR', {
        style: 'currency',
        currency: 'EUR',
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
    }).format(value);
}

/**
 * Fonction debounce pour limiter les appels
 */
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Charger le thème sauvegardé au démarrage
document.addEventListener('DOMContentLoaded', function() {
    try {
        const savedTheme = localStorage.getItem('trackc_theme');
        if (savedTheme) {
            document.documentElement.setAttribute('data-theme', savedTheme);
            window.TrackC.currentTheme = savedTheme;
            
            // Mettre à jour l'icône du bouton
            const themeBtn = document.querySelector('[onclick="toggleTheme()"]');
            if (themeBtn) {
                const icon = themeBtn.querySelector('i');
                if (icon) {
                    icon.className = savedTheme === 'dark' ? 'fas fa-sun' : 'fas fa-moon';
                }
            }
        }
    } catch (error) {
        console.warn('Impossible de charger le thème sauvegardé:', error);
    }
});
