// ===========================================
// File: static/js/spv-interface.js
// Purpose: JavaScript pour interface SPV
// ===========================================

// Configuration globale
window.TrackC = window.TrackC || {};
window.TrackC.components = window.TrackC.components || {};
window.TrackC.spv = window.TrackC.spv || {};

/**
 * Initialise l'interface SPV
 */
function initializeSPVInterface() {
    console.log('🚀 Initialisation interface SPV');
    
    // Initialiser le formulaire
    initializeSPVForm();
    
    // Initialiser les événements
    setupSPVEventListeners();
    
    // Charger les données sauvegardées
    loadSavedSPVData();
}

/**
 * Initialise le formulaire SPV
 */
function initializeSPVForm() {
    const form = document.getElementById('spv-simulation-form');
    if (!form) return;
    
    // Validation en temps réel
    const inputs = form.querySelectorAll('input, select, textarea');
    inputs.forEach(input => {
        input.addEventListener('input', validateSPVField);
        input.addEventListener('blur', validateSPVField);
    });
    
    // Soumission du formulaire
    form.addEventListener('submit', handleSPVSubmit);
    
    // Bouton reset
    const resetBtn = form.querySelector('[type="reset"]');
    if (resetBtn) {
        resetBtn.addEventListener('click', resetSPVForm);
    }
}

/**
 * Configure les écouteurs d'événements
 */
function setupSPVEventListeners() {
    // Dropdown niveau de risque
    const riskDropdown = document.getElementById('spv-risk-level');
    if (riskDropdown) {
        riskDropdown.addEventListener('change', updateRiskPreview);
    }
    
    // Champs budget et durée
    const budgetField = document.getElementById('spv-budget');
    const durationField = document.getElementById('spv-duration');
    
    if (budgetField) budgetField.addEventListener('input', updateCostPreview);
    if (durationField) durationField.addEventListener('input', updateCostPreview);
}

/**
 * Valide un champ du formulaire
 */
function validateSPVField(event) {
    const field = event.target;
    const fieldId = field.id;
    const value = field.value;
    
    // Règles de validation
    const validationRules = {
        'spv-duration': {
            required: true,
            min: 1,
            max: 60,
            type: 'number'
        },
        'spv-budget': {
            required: true,
            min: 1000,
            max: 10000000,
            type: 'number'
        },
        'spv-team-size': {
            min: 1,
            max: 50,
            type: 'number'
        }
    };
    
    const rule = validationRules[fieldId];
    if (!rule) return;
    
    let isValid = true;
    let errorMessage = '';
    
    // Validation required
    if (rule.required && (!value || value.trim() === '')) {
        isValid = false;
        errorMessage = 'Ce champ est requis';
    }
    
    // Validation type number
    if (rule.type === 'number' && value) {
        const numValue = parseFloat(value);
        if (isNaN(numValue)) {
            isValid = false;
            errorMessage = 'Veuillez saisir un nombre valide';
        } else {
            if (rule.min !== undefined && numValue < rule.min) {
                isValid = false;
                errorMessage = `La valeur doit être supérieure à ${rule.min}`;
            }
            if (rule.max !== undefined && numValue > rule.max) {
                isValid = false;
                errorMessage = `La valeur doit être inférieure à ${rule.max}`;
            }
        }
    }
    
    // Afficher le résultat de validation
    showFieldValidation(field, isValid, errorMessage);
    
    return isValid;
}

/**
 * Affiche le résultat de validation d'un champ
 */
function showFieldValidation(field, isValid, errorMessage) {
    const container = field.closest('.tc-field-container');
    if (!container) return;
    
    // Supprimer les messages d'erreur existants
    const existingError = container.querySelector('.tc-field-error');
    if (existingError) {
        existingError.remove();
    }
    
    // Mettre à jour les classes CSS
    field.classList.remove('tc-field-valid', 'tc-field-invalid');
    
    if (isValid) {
        field.classList.add('tc-field-valid');
    } else {
        field.classList.add('tc-field-invalid');
        
        // Ajouter le message d'erreur
        const errorDiv = document.createElement('div');
        errorDiv.className = 'tc-field-error';
        errorDiv.textContent = errorMessage;
        container.appendChild(errorDiv);
    }
}

/**
 * Met à jour l'aperçu du niveau de risque
 */
function updateRiskPreview(event) {
    const riskLevel = event.target.value;
    const preview = document.getElementById('risk-preview');
    
    if (!preview) return;
    
    const riskInfo = {
        'low': {
            label: 'Risque Faible',
            description: 'Projet standard avec peu de complexité',
            color: '#10b981'
        },
        'medium': {
            label: 'Risque Moyen',
            description: 'Complexité modérée, surveillance recommandée',
            color: '#f59e0b'
        },
        'high': {
            label: 'Risque Élevé',
            description: 'Projet complexe nécessitant une attention particulière',
            color: '#ef4444'
        }
    };
    
    const info = riskInfo[riskLevel];
    if (info) {
        preview.innerHTML = `
            <div class="tc-risk-preview" style="border-left: 4px solid ${info.color}">
                <div class="tc-risk-label">${info.label}</div>
                <div class="tc-risk-description">${info.description}</div>
            </div>
        `;
    }
}

/**
 * Met à jour l'aperçu des coûts
 */
function updateCostPreview() {
    const budget = parseFloat(document.getElementById('spv-budget')?.value || 0);
    const duration = parseFloat(document.getElementById('spv-duration')?.value || 0);
    
    if (budget > 0 && duration > 0) {
        const estimatedCost = budget * 1.1; // Estimation simple
        const monthlyBudget = budget / duration;
        
        const preview = document.getElementById('cost-preview') || createCostPreview();
        preview.innerHTML = `
            <div class="tc-cost-preview">
                <div class="tc-cost-item">
                    <span class="tc-cost-label">Coût estimé:</span>
                    <span class="tc-cost-value">${formatCurrency(estimatedCost)}</span>
                </div>
                <div class="tc-cost-item">
                    <span class="tc-cost-label">Budget mensuel:</span>
                    <span class="tc-cost-value">${formatCurrency(monthlyBudget)}</span>
                </div>
            </div>
        `;
    }
}

/**
 * Crée l'élément d'aperçu des coûts
 */
function createCostPreview() {
    const preview = document.createElement('div');
    preview.id = 'cost-preview';
    preview.className = 'tc-preview-container';
    
    const form = document.getElementById('spv-simulation-form');
    if (form) {
        form.appendChild(preview);
    }
    
    return preview;
}

/**
 * Gère la soumission du formulaire SPV
 */
async function handleSPVSubmit(event) {
    event.preventDefault();
    
    const form = event.target;
    const formData = new FormData(form);
    const data = Object.fromEntries(formData.entries());
    
    // Ajouter les données des dropdowns
    const riskLevel = document.getElementById('spv-risk-level')?.value;
    if (riskLevel) {
        data['risk_level'] = riskLevel;
    }
    
    // Validation complète
    if (!validateSPVForm(data)) {
        showSPVAlert('Veuillez corriger les erreurs dans le formulaire', 'error');
        return;
    }
    
    // Afficher le loading
    showSPVLoading(true);
    
    try {
        // Appel API
        const response = await fetch('/api/simulate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                duration: parseInt(data['spv-duration']),
                budget: parseFloat(data['spv-budget']),
                risk_level: data['risk_level'] || 'medium'
            })
        });
        
        if (!response.ok) {
            throw new Error(`Erreur API: ${response.status}`);
        }
        
        const result = await response.json();
        
        // Afficher les résultats
        displaySPVResults(result);
        
        // Sauvegarder les données
        saveSPVData(data);
        
        showSPVAlert('Simulation terminée avec succès!', 'success');
        
    } catch (error) {
        console.error('Erreur simulation SPV:', error);
        showSPVAlert('Erreur lors de la simulation. Veuillez réessayer.', 'error');
    } finally {
        showSPVLoading(false);
    }
}

/**
 * Valide le formulaire complet
 */
function validateSPVForm(data) {
    let isValid = true;
    
    // Validation durée
    const duration = parseInt(data['spv-duration']);
    if (!duration || duration < 1 || duration > 60) {
        isValid = false;
    }
    
    // Validation budget
    const budget = parseFloat(data['spv-budget']);
    if (!budget || budget < 1000 || budget > 10000000) {
        isValid = false;
    }
    
    // Validation niveau de risque
    if (!data['risk_level']) {
        isValid = false;
    }
    
    return isValid;
}

/**
 * Affiche les résultats de simulation
 */
function displaySPVResults(results) {
    // Mettre à jour les cartes de statistiques
    updateStatCard('spv-total-cost', `${formatCurrency(results.total_cost)}`);
    updateStatCard('spv-confidence', `${(results.confidence_score * 100).toFixed(1)}%`);
    updateStatCard('spv-duration-result', `${results.estimated_duration} mois`);
    updateStatCard('spv-risk-result', results.risk_assessment?.overall_risk || 'medium');
    
    // Mettre à jour la répartition des coûts
    updateCostBreakdown(results.cost_breakdown);
    
    // Mettre à jour les recommandations
    updateRecommendations(results.recommendations);
    
    // Afficher la section résultats
    const resultsSection = document.getElementById('spv-results-section');
    if (resultsSection) {
        resultsSection.style.display = 'block';
        resultsSection.scrollIntoView({ behavior: 'smooth' });
    }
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
 * Met à jour la répartition des coûts
 */
function updateCostBreakdown(breakdown) {
    const card = document.getElementById('spv-breakdown-card');
    if (!card || !breakdown) return;
    
    const total = Object.values(breakdown).reduce((sum, value) => sum + value, 0);
    
    let content = '<div class="tc-cost-breakdown">';
    for (const [category, amount] of Object.entries(breakdown)) {
        const percentage = ((amount / total) * 100).toFixed(1);
        const label = category.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase());
        
        content += `
            <div class="tc-cost-item">
                <div class="tc-cost-label">${label}</div>
                <div class="tc-cost-amount">${formatCurrency(amount)}</div>
                <div class="tc-cost-percentage">(${percentage}%)</div>
            </div>
        `;
    }
    content += '</div>';
    
    const contentElement = card.querySelector('.tc-card-content');
    if (contentElement) {
        contentElement.innerHTML = content;
    }
}

/**
 * Met à jour les recommandations
 */
function updateRecommendations(recommendations) {
    const card = document.getElementById('spv-recommendations');
    if (!card || !recommendations) return;
    
    let content = '<ul class="tc-recommendations-list">';
    recommendations.forEach(rec => {
        content += `<li>${rec}</li>`;
    });
    content += '</ul>';
    
    const contentElement = card.querySelector('.tc-card-content');
    if (contentElement) {
        contentElement.innerHTML = content;
    }
}

/**
 * Affiche/masque le loading
 */
function showSPVLoading(show) {
    const submitBtn = document.querySelector('#spv-simulation-form [type="submit"]');
    if (submitBtn) {
        if (show) {
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Simulation en cours...';
        } else {
            submitBtn.disabled = false;
            submitBtn.innerHTML = 'Lancer la Simulation';
        }
    }
}

/**
 * Affiche une alerte
 */
function showSPVAlert(message, type = 'info') {
    const alertContainer = document.getElementById('spv-alerts') || createAlertContainer();
    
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
    
    // Auto-dismiss après 5 secondes
    setTimeout(() => {
        if (alert.parentElement) {
            alert.remove();
        }
    }, 5000);
}

/**
 * Crée le conteneur d'alertes
 */
function createAlertContainer() {
    const container = document.createElement('div');
    container.id = 'spv-alerts';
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
 * Sauvegarde les données du formulaire
 */
function saveSPVData(data) {
    try {
        localStorage.setItem('trackc_spv_data', JSON.stringify(data));
    } catch (error) {
        console.warn('Impossible de sauvegarder les données SPV:', error);
    }
}

/**
 * Charge les données sauvegardées
 */
function loadSavedSPVData() {
    try {
        const saved = localStorage.getItem('trackc_spv_data');
        if (saved) {
            const data = JSON.parse(saved);
            
            // Remplir les champs
            Object.entries(data).forEach(([key, value]) => {
                const field = document.getElementById(key);
                if (field) {
                    field.value = value;
                }
            });
        }
    } catch (error) {
        console.warn('Impossible de charger les données SPV sauvegardées:', error);
    }
}

/**
 * Réinitialise le formulaire
 */
function resetSPVForm() {
    // Masquer les résultats
    const resultsSection = document.getElementById('spv-results-section');
    if (resultsSection) {
        resultsSection.style.display = 'none';
    }
    
    // Supprimer les données sauvegardées
    try {
        localStorage.removeItem('trackc_spv_data');
    } catch (error) {
        console.warn('Impossible de supprimer les données sauvegardées:', error);
    }
    
    // Supprimer les messages de validation
    document.querySelectorAll('.tc-field-error').forEach(error => error.remove());
    document.querySelectorAll('.tc-field-valid, .tc-field-invalid').forEach(field => {
        field.classList.remove('tc-field-valid', 'tc-field-invalid');
    });
}

/**
 * Exporte les résultats SPV
 */
function exportSPVResults(format) {
    const results = window.TrackC.spv.lastResults;
    if (!results) {
        showSPVAlert('Aucun résultat à exporter', 'warning');
        return;
    }
    
    if (format === 'pdf') {
        // Génération PDF (nécessiterait une librairie comme jsPDF)
        showSPVAlert('Export PDF en cours de développement', 'info');
    } else if (format === 'excel') {
        // Export Excel (nécessiterait une librairie comme SheetJS)
        showSPVAlert('Export Excel en cours de développement', 'info');
    }
}

/**
 * Partage les résultats SPV
 */
function shareSPVResults() {
    if (navigator.share) {
        navigator.share({
            title: 'Résultats Simulation SPV - Track-C',
            text: 'Découvrez les résultats de ma simulation SPV',
            url: window.location.href
        });
    } else {
        // Fallback: copier l'URL
        navigator.clipboard.writeText(window.location.href).then(() => {
            showSPVAlert('Lien copié dans le presse-papiers', 'success');
        });
    }
}
