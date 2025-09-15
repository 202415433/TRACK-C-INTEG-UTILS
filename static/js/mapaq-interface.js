// ===========================================
// File: static/js/mapaq-interface.js
// Purpose: JavaScript pour interface MAPAQ
// ===========================================

// Configuration globale
window.TrackC = window.TrackC || {};
window.TrackC.components = window.TrackC.components || {};
window.TrackC.mapaq = window.TrackC.mapaq || {};

/**
 * Initialise l'interface MAPAQ
 */
function initializeMAPAQInterface() {
    console.log('🎯 Initialisation interface MAPAQ');
    
    // Initialiser le formulaire
    initializeMAPAQForm();
    
    // Initialiser les événements
    setupMAPAQEventListeners();
    
    // Charger les données sauvegardées
    loadSavedMAPAQData();
}

/**
 * Initialise le formulaire MAPAQ
 */
function initializeMAPAQForm() {
    const form = document.getElementById('mapaq-prediction-form');
    if (!form) return;
    
    // Validation en temps réel
    const inputs = form.querySelectorAll('input, select, textarea');
    inputs.forEach(input => {
        input.addEventListener('input', validateMAPAQField);
        input.addEventListener('blur', validateMAPAQField);
    });
    
    // Soumission du formulaire
    form.addEventListener('submit', handleMAPAQSubmit);
    
    // Bouton reset
    const resetBtn = form.querySelector('[type="reset"]');
    if (resetBtn) {
        resetBtn.addEventListener('click', resetMAPAQForm);
    }
}

/**
 * Configure les écouteurs d'événements
 */
function setupMAPAQEventListeners() {
    // Slider complexité
    const complexitySlider = document.getElementById('mapaq-complexity');
    if (complexitySlider) {
        complexitySlider.addEventListener('input', updateComplexityPreview);
    }
    
    // Champs pour calcul de score préliminaire
    const riskFields = ['mapaq-incidents', 'mapaq-experience', 'mapaq-budget'];
    riskFields.forEach(fieldId => {
        const field = document.getElementById(fieldId);
        if (field) {
            field.addEventListener('input', updateRiskPreview);
        }
    });
}

/**
 * Valide un champ du formulaire
 */
function validateMAPAQField(event) {
    const field = event.target;
    const fieldId = field.id;
    const value = field.value;
    
    // Règles de validation
    const validationRules = {
        'mapaq-incidents': {
            required: true,
            min: 0,
            max: 100,
            type: 'number'
        },
        'mapaq-experience': {
            required: true,
            min: 0,
            max: 50,
            type: 'number'
        },
        'mapaq-complexity': {
            required: true,
            min: 1,
            max: 10,
            type: 'number'
        },
        'mapaq-budget': {
            required: true,
            min: 1000,
            max: 50000000,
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
 * Met à jour l'aperçu de la complexité
 */
function updateComplexityPreview(event) {
    const complexity = parseInt(event.target.value);
    const preview = document.getElementById('complexity-preview') || createComplexityPreview();
    
    const complexityLabels = {
        1: { label: 'Très Simple', color: '#10b981', description: 'Projet basique, peu de risques' },
        2: { label: 'Simple', color: '#10b981', description: 'Complexité minimale' },
        3: { label: 'Facile', color: '#84cc16', description: 'Quelques défis mineurs' },
        4: { label: 'Modéré', color: '#eab308', description: 'Complexité gérable' },
        5: { label: 'Moyen', color: '#f59e0b', description: 'Attention requise' },
        6: { label: 'Complexe', color: '#f59e0b', description: 'Défis significatifs' },
        7: { label: 'Difficile', color: '#ef4444', description: 'Risques élevés' },
        8: { label: 'Très Difficile', color: '#ef4444', description: 'Expertise requise' },
        9: { label: 'Critique', color: '#dc2626', description: 'Risques majeurs' },
        10: { label: 'Extrême', color: '#dc2626', description: 'Maximum de précautions' }
    };
    
    const info = complexityLabels[complexity];
    if (info) {
        preview.innerHTML = `
            <div class="tc-complexity-preview" style="border-left: 4px solid ${info.color}">
                <div class="tc-complexity-level">${complexity}/10 - ${info.label}</div>
                <div class="tc-complexity-description">${info.description}</div>
            </div>
        `;
    }
}

/**
 * Crée l'aperçu de complexité
 */
function createComplexityPreview() {
    const preview = document.createElement('div');
    preview.id = 'complexity-preview';
    preview.className = 'tc-preview-container';
    
    const complexityField = document.getElementById('mapaq-complexity');
    if (complexityField) {
        const container = complexityField.closest('.tc-field-container');
        if (container) {
            container.appendChild(preview);
        }
    }
    
    return preview;
}

/**
 * Met à jour l'aperçu du risque
 */
function updateRiskPreview() {
    const incidents = parseInt(document.getElementById('mapaq-incidents')?.value || 0);
    const experience = parseFloat(document.getElementById('mapaq-experience')?.value || 0);
    const budget = parseFloat(document.getElementById('mapaq-budget')?.value || 0);
    
    if (incidents >= 0 && experience > 0 && budget > 0) {
        // Calcul simplifié du score de risque
        const incidentScore = Math.min(incidents / 10, 1); // Normaliser sur 10 incidents max
        const experienceScore = Math.max(0, 1 - (experience / 20)); // Plus d'expérience = moins de risque
        const budgetScore = budget > 100000 ? 0.3 : 0.7; // Budget élevé = moins de risque
        
        const preliminaryRisk = (incidentScore * 0.4 + experienceScore * 0.4 + budgetScore * 0.2);
        const riskPercentage = (preliminaryRisk * 100).toFixed(0);
        
        let riskLevel = 'low';
        let riskColor = '#10b981';
        if (preliminaryRisk > 0.6) {
            riskLevel = 'high';
            riskColor = '#ef4444';
        } else if (preliminaryRisk > 0.3) {
            riskLevel = 'medium';
            riskColor = '#f59e0b';
        }
        
        const preview = document.getElementById('risk-preview') || createRiskPreview();
        preview.innerHTML = `
            <div class="tc-risk-preview" style="border-left: 4px solid ${riskColor}">
                <div class="tc-risk-score">Score préliminaire: ${riskPercentage}%</div>
                <div class="tc-risk-level">Niveau: ${riskLevel.toUpperCase()}</div>
                <div class="tc-risk-note">Estimation basée sur les données saisies</div>
            </div>
        `;
    }
}

/**
 * Crée l'aperçu de risque
 */
function createRiskPreview() {
    const preview = document.createElement('div');
    preview.id = 'risk-preview';
    preview.className = 'tc-preview-container';
    
    const form = document.getElementById('mapaq-prediction-form');
    if (form) {
        form.appendChild(preview);
    }
    
    return preview;
}

/**
 * Gère la soumission du formulaire MAPAQ
 */
async function handleMAPAQSubmit(event) {
    event.preventDefault();
    
    const form = event.target;
    const formData = new FormData(form);
    const data = Object.fromEntries(formData.entries());
    
    // Ajouter les données des dropdowns
    const projectType = document.getElementById('mapaq-project-type')?.value;
    const region = document.getElementById('mapaq-region')?.value;
    
    if (projectType) data['project_type'] = projectType;
    if (region) data['geographical_region'] = region;
    
    // Validation complète
    if (!validateMAPAQForm(data)) {
        showMAPAQAlert('Veuillez corriger les erreurs dans le formulaire', 'error');
        return;
    }
    
    // Afficher le loading
    showMAPAQLoading(true);
    
    try {
        // Appel API
        const response = await fetch('/api/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                historical_incidents: parseInt(data['mapaq-incidents']),
                team_experience: parseFloat(data['mapaq-experience']),
                project_complexity: parseInt(data['mapaq-complexity']),
                budget: parseFloat(data['mapaq-budget']),
                project_type: data['project_type'] || 'software',
                geographical_region: data['geographical_region'] || 'europe'
            })
        });
        
        if (!response.ok) {
            throw new Error(`Erreur API: ${response.status}`);
        }
        
        const result = await response.json();
        
        // Sauvegarder les résultats
        window.TrackC.mapaq.lastResults = result;
        
        // Afficher les résultats
        displayMAPAQResults(result);
        
        // Sauvegarder les données
        saveMAPAQData(data);
        
        showMAPAQAlert('Prédiction terminée avec succès!', 'success');
        
    } catch (error) {
        console.error('Erreur prédiction MAPAQ:', error);
        showMAPAQAlert('Erreur lors de la prédiction. Veuillez réessayer.', 'error');
    } finally {
        showMAPAQLoading(false);
    }
}

/**
 * Valide le formulaire complet
 */
function validateMAPAQForm(data) {
    let isValid = true;
    
    // Validation incidents
    const incidents = parseInt(data['mapaq-incidents']);
    if (isNaN(incidents) || incidents < 0 || incidents > 100) {
        isValid = false;
    }
    
    // Validation expérience
    const experience = parseFloat(data['mapaq-experience']);
    if (isNaN(experience) || experience < 0 || experience > 50) {
        isValid = false;
    }
    
    // Validation complexité
    const complexity = parseInt(data['mapaq-complexity']);
    if (isNaN(complexity) || complexity < 1 || complexity > 10) {
        isValid = false;
    }
    
    // Validation budget
    const budget = parseFloat(data['mapaq-budget']);
    if (isNaN(budget) || budget < 1000 || budget > 50000000) {
        isValid = false;
    }
    
    // Validation dropdowns
    if (!data['project_type'] || !data['geographical_region']) {
        isValid = false;
    }
    
    return isValid;
}

/**
 * Affiche les résultats de prédiction
 */
function displayMAPAQResults(results) {
    // Mettre à jour les cartes de prédiction
    updateStatCard('mapaq-risk-score', `${(results.risk_score * 100).toFixed(1)}%`);
    updateRiskLevelCard('mapaq-risk-level', results.risk_level);
    updateStatCard('mapaq-confidence', `${(results.confidence_interval?.confidence * 100).toFixed(1)}%`);
    
    // Mettre à jour l'analyse des facteurs
    updateRiskFactors(results.risk_factors);
    
    // Mettre à jour les recommandations
    updateMAPAQRecommendations(results.recommendations);
    
    // Afficher la section résultats
    const resultsSection = document.getElementById('mapaq-results-section');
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
 * Met à jour la carte de niveau de risque
 */
function updateRiskLevelCard(cardId, riskLevel) {
    const card = document.getElementById(cardId);
    if (card) {
        const contentElement = card.querySelector('.tc-card-content');
        if (contentElement) {
            const levelColors = {
                'low': { color: '#10b981', label: 'FAIBLE' },
                'medium': { color: '#f59e0b', label: 'MOYEN' },
                'high': { color: '#ef4444', label: 'ÉLEVÉ' }
            };
            
            const levelInfo = levelColors[riskLevel] || levelColors['medium'];
            contentElement.innerHTML = `
                <div class='tc-risk-level tc-risk-${riskLevel}' style='color: ${levelInfo.color}'>
                    ${levelInfo.label}
                </div>
            `;
        }
    }
}

/**
 * Met à jour l'analyse des facteurs de risque
 */
function updateRiskFactors(factors) {
    const card = document.getElementById('mapaq-factors-card');
    if (!card || !factors) return;
    
    const factorLabels = {
        'historical': 'Historique',
        'project_type': 'Type de Projet',
        'geographical': 'Géographique',
        'operational': 'Opérationnel',
        'temporal': 'Temporel'
    };
    
    let content = '<div class="tc-risk-factors">';
    for (const [factor, score] of Object.entries(factors)) {
        const label = factorLabels[factor] || factor.charAt(0).toUpperCase() + factor.slice(1);
        const percentage = (score * 100).toFixed(1);
        
        let barClass = 'tc-risk-bar-low';
        if (score > 0.7) barClass = 'tc-risk-bar-high';
        else if (score > 0.4) barClass = 'tc-risk-bar-medium';
        
        content += `
            <div class='tc-risk-factor'>
                <div class='tc-risk-factor-header'>
                    <span class='tc-risk-factor-label'>${label}</span>
                    <span class='tc-risk-factor-score'>${percentage}%</span>
                </div>
                <div class='tc-risk-factor-bar'>
                    <div class='tc-risk-bar ${barClass}' style='width: ${percentage}%'></div>
                </div>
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
function updateMAPAQRecommendations(recommendations) {
    const card = document.getElementById('mapaq-recommendations-card');
    if (!card || !recommendations) return;
    
    let content = '<div class="tc-recommendations">';
    recommendations.forEach((rec, index) => {
        const priority = index < 2 ? 'high' : (index < 4 ? 'medium' : 'low');
        content += `
            <div class='tc-recommendation tc-rec-${priority}'>
                <div class='tc-rec-priority'>#${index + 1}</div>
                <div class='tc-rec-content'>${rec}</div>
            </div>
        `;
    });
    content += '</div>';
    
    const contentElement = card.querySelector('.tc-card-content');
    if (contentElement) {
        contentElement.innerHTML = content;
    }
}

/**
 * Affiche/masque le loading
 */
function showMAPAQLoading(show) {
    const submitBtn = document.querySelector('#mapaq-prediction-form [type="submit"]');
    if (submitBtn) {
        if (show) {
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Analyse en cours...';
        } else {
            submitBtn.disabled = false;
            submitBtn.innerHTML = 'Analyser les Risques';
        }
    }
}

/**
 * Affiche une alerte
 */
function showMAPAQAlert(message, type = 'info') {
    const alertContainer = document.getElementById('mapaq-alerts') || createAlertContainer();
    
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
    container.id = 'mapaq-alerts';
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
 * Sauvegarde les données du formulaire
 */
function saveMAPAQData(data) {
    try {
        localStorage.setItem('trackc_mapaq_data', JSON.stringify(data));
    } catch (error) {
        console.warn('Impossible de sauvegarder les données MAPAQ:', error);
    }
}

/**
 * Charge les données sauvegardées
 */
function loadSavedMAPAQData() {
    try {
        const saved = localStorage.getItem('trackc_mapaq_data');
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
        console.warn('Impossible de charger les données MAPAQ sauvegardées:', error);
    }
}

/**
 * Réinitialise le formulaire
 */
function resetMAPAQForm() {
    // Masquer les résultats
    const resultsSection = document.getElementById('mapaq-results-section');
    if (resultsSection) {
        resultsSection.style.display = 'none';
    }
    
    // Supprimer les données sauvegardées
    try {
        localStorage.removeItem('trackc_mapaq_data');
    } catch (error) {
        console.warn('Impossible de supprimer les données sauvegardées:', error);
    }
    
    // Supprimer les messages de validation
    document.querySelectorAll('.tc-field-error').forEach(error => error.remove());
    document.querySelectorAll('.tc-field-valid, .tc-field-invalid').forEach(field => {
        field.classList.remove('tc-field-valid', 'tc-field-invalid');
    });
    
    // Supprimer les aperçus
    const previews = document.querySelectorAll('#complexity-preview, #risk-preview');
    previews.forEach(preview => preview.remove());
}

/**
 * Génère un rapport détaillé
 */
function generateMAPAQReport() {
    const results = window.TrackC.mapaq.lastResults;
    if (!results) {
        showMAPAQAlert('Aucun résultat à exporter', 'warning');
        return;
    }
    
    showMAPAQAlert('Génération du rapport en cours...', 'info');
    // Ici on pourrait générer un PDF détaillé
}

/**
 * Exporte les résultats MAPAQ
 */
function exportMAPAQResults(format) {
    const results = window.TrackC.mapaq.lastResults;
    if (!results) {
        showMAPAQAlert('Aucun résultat à exporter', 'warning');
        return;
    }
    
    if (format === 'json') {
        // Export JSON
        const dataStr = JSON.stringify(results, null, 2);
        const dataBlob = new Blob([dataStr], {type: 'application/json'});
        const url = URL.createObjectURL(dataBlob);
        
        const link = document.createElement('a');
        link.href = url;
        link.download = `mapaq-prediction-${new Date().toISOString().split('T')[0]}.json`;
        link.click();
        
        URL.revokeObjectURL(url);
        showMAPAQAlert('Export JSON terminé', 'success');
    }
}

/**
 * Compare les résultats MAPAQ
 */
function compareMAPAQResults() {
    showMAPAQAlert('Fonctionnalité de comparaison en cours de développement', 'info');
}
