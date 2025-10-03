/**
 * Gestion des graphiques Plotly pour le dashboard MAPAQ
 */

class ChartManager {
    constructor() {
        this.charts = {};
        this.colors = {
            high: '#ef4444',
            medium: '#f59e0b',
            low: '#10b981',
            primary: '#3b82f6',
            secondary: '#8b5cf6'
        };
    }

    // ========== GRAPHIQUES VUE D'ENSEMBLE ==========

    createRiskDistributionChart(data) {
        const chartData = [{
            values: [data.HIGH || 0, data.MEDIUM || 0, data.LOW || 0],
            labels: ['Risque Élevé', 'Risque Moyen', 'Risque Faible'],
            type: 'pie',
            marker: {
                colors: [this.colors.high, this.colors.medium, this.colors.low]
            },
            textinfo: 'label+percent+value',
            textposition: 'auto',
            hovertemplate: '<b>%{label}</b><br>Nombre: %{value}<br>Pourcentage: %{percent}<extra></extra>'
        }];

        const layout = {
            title: {
                text: 'Distribution des Niveaux de Risque',
                font: { size: 16 }
            },
            showlegend: true,
            legend: {
                orientation: 'h',
                y: -0.1
            },
            margin: { t: 50, b: 50, l: 50, r: 50 }
        };

        const config = {
            responsive: true,
            displayModeBar: false
        };

        Plotly.newPlot('risk-distribution-chart', chartData, layout, config);
        this.charts['risk-distribution'] = true;
    }

    createTemporalTrendChart(data) {
        const dates = data.map(d => d.date);
        
        const traces = [
            {
                x: dates,
                y: data.map(d => d.high_risk),
                name: 'Risque Élevé',
                type: 'scatter',
                mode: 'lines+markers',
                line: { color: this.colors.high, width: 3 },
                marker: { size: 8 }
            },
            {
                x: dates,
                y: data.map(d => d.medium_risk),
                name: 'Risque Moyen',
                type: 'scatter',
                mode: 'lines+markers',
                line: { color: this.colors.medium, width: 3 },
                marker: { size: 8 }
            },
            {
                x: dates,
                y: data.map(d => d.low_risk),
                name: 'Risque Faible',
                type: 'scatter',
                mode: 'lines+markers',
                line: { color: this.colors.low, width: 3 },
                marker: { size: 8 }
            }
        ];

        const layout = {
            title: {
                text: 'Évolution des Risques dans le Temps',
                font: { size: 16 }
            },
            xaxis: {
                title: 'Date',
                type: 'date'
            },
            yaxis: {
                title: 'Nombre de Restaurants'
            },
            hovermode: 'x unified',
            showlegend: true,
            legend: {
                orientation: 'h',
                y: -0.2
            },
            margin: { t: 50, b: 80, l: 60, r: 50 }
        };

        const config = {
            responsive: true,
            displayModeBar: false
        };

        Plotly.newPlot('temporal-trend-chart', traces, layout, config);
        this.charts['temporal-trend'] = true;
    }

    // ========== GRAPHIQUES ANALYTICS ==========

    createThemeAnalysisChart(data) {
        const themes = Object.keys(data);
        const values = Object.values(data);

        const chartData = [{
            x: themes,
            y: values,
            type: 'bar',
            marker: {
                color: this.colors.primary,
                opacity: 0.8
            },
            hovertemplate: '<b>%{x}</b><br>Restaurants: %{y}<extra></extra>'
        }];

        const layout = {
            title: {
                text: 'Répartition par Thème de Restaurant',
                font: { size: 16 }
            },
            xaxis: {
                title: 'Thème',
                tickangle: -45
            },
            yaxis: {
                title: 'Nombre de Restaurants'
            },
            margin: { t: 50, b: 100, l: 60, r: 50 }
        };

        const config = {
            responsive: true,
            displayModeBar: false
        };

        Plotly.newPlot('theme-analysis-chart', chartData, layout, config);
        this.charts['theme-analysis'] = true;
    }

    createModelPerformanceChart(data) {
        const metrics = ['Précision', 'Rappel', 'F1-Score', 'Exactitude'];
        const values = [data.precision || 0.85, data.recall || 0.82, data.f1_score || 0.83, data.accuracy || 0.84];

        const chartData = [{
            x: metrics,
            y: values,
            type: 'bar',
            marker: {
                color: values.map(v => v >= 0.8 ? this.colors.low : v >= 0.7 ? this.colors.medium : this.colors.high),
                opacity: 0.8
            },
            text: values.map(v => (v * 100).toFixed(1) + '%'),
            textposition: 'auto',
            hovertemplate: '<b>%{x}</b><br>Score: %{text}<extra></extra>'
        }];

        const layout = {
            title: {
                text: 'Performance du Modèle de Prédiction',
                font: { size: 16 }
            },
            xaxis: {
                title: 'Métrique'
            },
            yaxis: {
                title: 'Score',
                range: [0, 1],
                tickformat: '.0%'
            },
            margin: { t: 50, b: 60, l: 60, r: 50 }
        };

        const config = {
            responsive: true,
            displayModeBar: false
        };

        Plotly.newPlot('model-performance-chart', chartData, layout, config);
        this.charts['model-performance'] = true;
    }

    createCorrelationChart(data) {
        const variables = ['Taille', 'Âge', 'Localisation', 'Thème', 'Historique'];
        const correlationMatrix = [
            [1.0, 0.3, 0.2, 0.1, 0.4],
            [0.3, 1.0, 0.5, 0.2, 0.6],
            [0.2, 0.5, 1.0, 0.3, 0.4],
            [0.1, 0.2, 0.3, 1.0, 0.2],
            [0.4, 0.6, 0.4, 0.2, 1.0]
        ];

        const chartData = [{
            z: correlationMatrix,
            x: variables,
            y: variables,
            type: 'heatmap',
            colorscale: [
                [0, '#3b82f6'],
                [0.5, '#ffffff'],
                [1, '#ef4444']
            ],
            showscale: true,
            hoverongaps: false,
            hovertemplate: '<b>%{y} vs %{x}</b><br>Corrélation: %{z:.2f}<extra></extra>'
        }];

        const layout = {
            title: {
                text: 'Matrice de Corrélation des Variables',
                font: { size: 16 }
            },
            xaxis: {
                title: 'Variables'
            },
            yaxis: {
                title: 'Variables'
            },
            margin: { t: 50, b: 60, l: 80, r: 50 }
        };

        const config = {
            responsive: true,
            displayModeBar: false
        };

        Plotly.newPlot('correlation-chart', chartData, layout, config);
        this.charts['correlation'] = true;
    }

    createPredictionAccuracyChart(data) {
        const predicted = data.predicted || [0.2, 0.4, 0.6, 0.8, 0.3, 0.7, 0.5, 0.9, 0.1, 0.6];
        const actual = data.actual || [0.1, 0.5, 0.7, 0.8, 0.2, 0.6, 0.4, 0.9, 0.2, 0.7];

        const chartData = [{
            x: predicted,
            y: actual,
            mode: 'markers',
            type: 'scatter',
            marker: {
                size: 10,
                color: this.colors.primary,
                opacity: 0.7
            },
            name: 'Prédictions',
            hovertemplate: '<b>Prédiction vs Réalité</b><br>Prédit: %{x:.2f}<br>Réel: %{y:.2f}<extra></extra>'
        }, {
            x: [0, 1],
            y: [0, 1],
            mode: 'lines',
            type: 'scatter',
            line: {
                color: this.colors.high,
                width: 2,
                dash: 'dash'
            },
            name: 'Prédiction parfaite',
            hoverinfo: 'skip'
        }];

        const layout = {
            title: {
                text: 'Prédictions vs Réalité',
                font: { size: 16 }
            },
            xaxis: {
                title: 'Score Prédit',
                range: [0, 1]
            },
            yaxis: {
                title: 'Score Réel',
                range: [0, 1]
            },
            showlegend: true,
            legend: {
                orientation: 'h',
                y: -0.2
            },
            margin: { t: 50, b: 80, l: 60, r: 50 }
        };

        const config = {
            responsive: true,
            displayModeBar: false
        };

        Plotly.newPlot('prediction-accuracy-chart', chartData, layout, config);
        this.charts['prediction-accuracy'] = true;
    }

    // ========== GRAPHIQUES SPATIAUX ==========

    createSpatialClustersChart(data) {
        if (!data.clusters || data.clusters.length === 0) {
            document.getElementById('spatial-clusters-chart').innerHTML = 
                '<div class="text-center text-gray-500 py-8">Aucun cluster spatial disponible</div>';
            return;
        }

        const chartData = [{
            x: data.clusters.map(c => c.center_longitude),
            y: data.clusters.map(c => c.center_latitude),
            mode: 'markers',
            type: 'scatter',
            marker: {
                size: data.clusters.map(c => Math.max(10, Math.min(50, c.restaurant_count * 2))),
                color: data.clusters.map(c => c.avg_risk_score),
                colorscale: [
                    [0, this.colors.low],
                    [0.5, this.colors.medium],
                    [1, this.colors.high]
                ],
                showscale: true,
                colorbar: {
                    title: 'Score de Risque',
                    titleside: 'right'
                },
                opacity: 0.8
            },
            text: data.clusters.map(c => 
                `Cluster: ${c.restaurant_count} restaurants<br>` +
                `Risque: ${(c.avg_risk_score * 100).toFixed(1)}%<br>` +
                `Catégorie: ${c.risk_category}`
            ),
            hovertemplate: '%{text}<extra></extra>'
        }];

        const layout = {
            title: {
                text: 'Clusters Spatiaux de Restaurants',
                font: { size: 16 }
            },
            xaxis: {
                title: 'Longitude'
            },
            yaxis: {
                title: 'Latitude'
            },
            hovermode: 'closest',
            margin: { t: 50, b: 60, l: 60, r: 100 }
        };

        const config = {
            responsive: true,
            displayModeBar: false
        };

        Plotly.newPlot('spatial-clusters-chart', chartData, layout, config);
        this.charts['spatial-clusters'] = true;
    }

    // ========== UTILITAIRES ==========

    resizeCharts() {
        Object.keys(this.charts).forEach(chartId => {
            const element = document.getElementById(chartId + '-chart');
            if (element && this.charts[chartId]) {
                Plotly.Plots.resize(element);
            }
        });
    }

    clearChart(chartId) {
        const element = document.getElementById(chartId + '-chart');
        if (element) {
            Plotly.purge(element);
            this.charts[chartId] = false;
        }
    }

    clearAllCharts() {
        Object.keys(this.charts).forEach(chartId => {
            this.clearChart(chartId);
        });
    }

    // ========== DONNÉES MOCK ==========

    createMockCharts() {
        // Distribution des risques
        this.createRiskDistributionChart({
            HIGH: 89,
            MEDIUM: 312,
            LOW: 846
        });

        // Tendance temporelle
        this.createTemporalTrendChart([
            { date: '2024-09-27', high_risk: 12, medium_risk: 45, low_risk: 78 },
            { date: '2024-09-28', high_risk: 15, medium_risk: 42, low_risk: 81 },
            { date: '2024-09-29', high_risk: 9, medium_risk: 48, low_risk: 85 },
            { date: '2024-09-30', high_risk: 18, medium_risk: 39, low_risk: 79 },
            { date: '2024-10-01', high_risk: 14, medium_risk: 44, low_risk: 82 }
        ]);

        // Analyse par thème
        this.createThemeAnalysisChart({
            'Restaurant': 456,
            'Restauration rapide': 234,
            'Café/Bar': 178,
            'Épicerie': 145,
            'Boulangerie': 89,
            'Autre': 145
        });

        // Performance du modèle
        this.createModelPerformanceChart({
            precision: 0.847,
            recall: 0.823,
            f1_score: 0.835,
            accuracy: 0.851
        });

        // Corrélations
        this.createCorrelationChart({});

        // Précision des prédictions
        this.createPredictionAccuracyChart({});
    }
}

// Instance globale
const chartManager = new ChartManager();

// Redimensionner les graphiques lors du redimensionnement de la fenêtre
window.addEventListener('resize', () => {
    setTimeout(() => chartManager.resizeCharts(), 100);
});
