"""
Tableau de bord de performance pour Track-C Integration
Interface web pour monitoring et tests de charge
"""

from typing import Dict, Any, List
from datetime import datetime
import json


class PerformanceDashboard:
    """Interface web pour le monitoring des performances"""
    
    def __init__(self):
        self.title = "Performance Dashboard - Track-C"
    
    def generate_html_page(self) -> str:
        """Génère la page HTML du tableau de bord de performance"""
        return f"""
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{self.title}</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        {self._get_css_styles()}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🚀 Performance Dashboard</h1>
            <div class="status-bar">
                <span class="status-indicator" id="systemStatus">🟢 Système Opérationnel</span>
                <span class="last-update" id="lastUpdate">Dernière MAJ: --</span>
            </div>
        </header>

        <div class="controls">
            <button onclick="refreshData()" class="btn btn-primary">🔄 Actualiser</button>
            <button onclick="startLoadTest()" class="btn btn-warning">⚡ Test de Charge</button>
            <button onclick="startMonitoring()" class="btn btn-info">📊 Monitoring</button>
            <button onclick="clearCache()" class="btn btn-secondary">🗑️ Vider Cache</button>
        </div>

        <div class="metrics-grid">
            <div class="metric-card">
                <h3>Temps de Réponse</h3>
                <div class="metric-value" id="responseTime">-- ms</div>
                <div class="metric-trend" id="responseTrend">--</div>
            </div>
            <div class="metric-card">
                <h3>Requêtes/min</h3>
                <div class="metric-value" id="requestsPerMin">--</div>
                <div class="metric-trend" id="requestsTrend">--</div>
            </div>
            <div class="metric-card">
                <h3>Taux d'Erreur</h3>
                <div class="metric-value" id="errorRate">--%</div>
                <div class="metric-trend" id="errorTrend">--</div>
            </div>
            <div class="metric-card">
                <h3>Cache Hit Rate</h3>
                <div class="metric-value" id="cacheHitRate">--%</div>
                <div class="metric-trend" id="cacheTrend">--</div>
            </div>
        </div>

        <div class="charts-section">
            <div class="chart-container">
                <h3>Performance en Temps Réel</h3>
                <canvas id="performanceChart"></canvas>
            </div>
            <div class="chart-container">
                <h3>Utilisation des Ressources</h3>
                <canvas id="resourceChart"></canvas>
            </div>
        </div>

        <div class="alerts-section">
            <h3>🚨 Alertes Récentes</h3>
            <div id="alertsList" class="alerts-list">
                <p class="no-alerts">Aucune alerte récente</p>
            </div>
        </div>

        <div class="load-test-section">
            <h3>⚡ Tests de Charge</h3>
            <div id="loadTestResults" class="load-test-results">
                <p>Aucun test effectué</p>
            </div>
        </div>
    </div>

    <script>
        {self._get_javascript()}
    </script>
</body>
</html>
        """
    
    def _get_css_styles(self) -> str:
        """Retourne les styles CSS"""
        return """
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: #333;
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }

        header {
            background: rgba(255, 255, 255, 0.95);
            padding: 20px;
            border-radius: 15px;
            margin-bottom: 20px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
            backdrop-filter: blur(10px);
        }

        h1 {
            color: #2c3e50;
            margin-bottom: 10px;
        }

        .status-bar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 14px;
        }

        .status-indicator {
            font-weight: bold;
        }

        .controls {
            display: flex;
            gap: 15px;
            margin-bottom: 30px;
            flex-wrap: wrap;
        }

        .btn {
            padding: 12px 24px;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-weight: 600;
            transition: all 0.3s ease;
            text-decoration: none;
            display: inline-block;
        }

        .btn-primary { background: #3498db; color: white; }
        .btn-warning { background: #f39c12; color: white; }
        .btn-info { background: #2ecc71; color: white; }
        .btn-secondary { background: #95a5a6; color: white; }

        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
        }

        .metrics-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }

        .metric-card {
            background: rgba(255, 255, 255, 0.95);
            padding: 25px;
            border-radius: 15px;
            text-align: center;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
            backdrop-filter: blur(10px);
        }

        .metric-card h3 {
            color: #7f8c8d;
            margin-bottom: 15px;
            font-size: 16px;
        }

        .metric-value {
            font-size: 2.5em;
            font-weight: bold;
            color: #2c3e50;
            margin-bottom: 10px;
        }

        .metric-trend {
            font-size: 14px;
            color: #27ae60;
        }

        .charts-section {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-bottom: 30px;
        }

        .chart-container {
            background: rgba(255, 255, 255, 0.95);
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
            backdrop-filter: blur(10px);
        }

        .chart-container h3 {
            margin-bottom: 20px;
            color: #2c3e50;
        }

        .alerts-section, .load-test-section {
            background: rgba(255, 255, 255, 0.95);
            padding: 25px;
            border-radius: 15px;
            margin-bottom: 20px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
            backdrop-filter: blur(10px);
        }

        .alerts-list {
            max-height: 300px;
            overflow-y: auto;
        }

        .alert-item {
            padding: 10px;
            margin: 5px 0;
            border-radius: 5px;
            border-left: 4px solid;
        }

        .alert-warning { 
            background: #fff3cd; 
            border-color: #ffc107; 
            color: #856404; 
        }

        .alert-critical { 
            background: #f8d7da; 
            border-color: #dc3545; 
            color: #721c24; 
        }

        .no-alerts {
            text-align: center;
            color: #6c757d;
            font-style: italic;
        }

        @media (max-width: 768px) {
            .charts-section {
                grid-template-columns: 1fr;
            }
            
            .controls {
                justify-content: center;
            }
        }
        """
    
    def _get_javascript(self) -> str:
        """Retourne le code JavaScript"""
        return """
        let performanceChart, resourceChart;
        let isMonitoring = false;

        // Initialisation
        document.addEventListener('DOMContentLoaded', function() {
            initCharts();
            refreshData();
            setInterval(refreshData, 30000); // Actualisation toutes les 30s
        });

        function initCharts() {
            // Graphique de performance
            const perfCtx = document.getElementById('performanceChart').getContext('2d');
            performanceChart = new Chart(perfCtx, {
                type: 'line',
                data: {
                    labels: [],
                    datasets: [{
                        label: 'Temps de Réponse (ms)',
                        data: [],
                        borderColor: '#3498db',
                        backgroundColor: 'rgba(52, 152, 219, 0.1)',
                        tension: 0.4
                    }]
                },
                options: {
                    responsive: true,
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    }
                }
            });

            // Graphique des ressources
            const resCtx = document.getElementById('resourceChart').getContext('2d');
            resourceChart = new Chart(resCtx, {
                type: 'doughnut',
                data: {
                    labels: ['CPU', 'Mémoire', 'Cache'],
                    datasets: [{
                        data: [30, 45, 25],
                        backgroundColor: ['#e74c3c', '#f39c12', '#2ecc71']
                    }]
                },
                options: {
                    responsive: true
                }
            });
        }

        async function refreshData() {
            try {
                // Récupérer les données de performance
                const response = await fetch('/api/performance/report');
                const data = await response.json();
                
                updateMetrics(data);
                updateCharts(data);
                updateAlerts(data);
                
                document.getElementById('lastUpdate').textContent = 
                    'Dernière MAJ: ' + new Date().toLocaleTimeString();
                
            } catch (error) {
                console.error('Erreur lors de l\\'actualisation:', error);
                document.getElementById('systemStatus').innerHTML = '🔴 Erreur de Connexion';
            }
        }

        function updateMetrics(data) {
            if (data.system_performance) {
                const perf = data.system_performance;
                document.getElementById('responseTime').textContent = 
                    Math.round(perf.avg_response_time * 1000) + ' ms';
                document.getElementById('requestsPerMin').textContent = 
                    Math.round(perf.requests_per_minute);
                document.getElementById('errorRate').textContent = 
                    (perf.error_rate * 100).toFixed(1) + '%';
                document.getElementById('cacheHitRate').textContent = 
                    (perf.cache_hit_rate * 100).toFixed(1) + '%';
            }
        }

        function updateCharts(data) {
            // Mise à jour du graphique de performance
            if (data.system_performance && data.system_performance.avg_response_time) {
                const now = new Date().toLocaleTimeString();
                const responseTime = data.system_performance.avg_response_time * 1000;
                
                performanceChart.data.labels.push(now);
                performanceChart.data.datasets[0].data.push(responseTime);
                
                // Garder seulement les 20 derniers points
                if (performanceChart.data.labels.length > 20) {
                    performanceChart.data.labels.shift();
                    performanceChart.data.datasets[0].data.shift();
                }
                
                performanceChart.update();
            }
        }

        function updateAlerts(data) {
            const alertsList = document.getElementById('alertsList');
            
            if (data.system_performance && data.system_performance.recent_slow_requests && 
                data.system_performance.recent_slow_requests.length > 0) {
                
                alertsList.innerHTML = '';
                data.system_performance.recent_slow_requests.forEach(alert => {
                    const alertDiv = document.createElement('div');
                    alertDiv.className = 'alert-item alert-warning';
                    alertDiv.innerHTML = `
                        <strong>Requête lente:</strong> ${alert.endpoint} 
                        (${alert.response_time.toFixed(2)}s)
                        <small style="float: right;">${alert.timestamp}</small>
                    `;
                    alertsList.appendChild(alertDiv);
                });
            } else {
                alertsList.innerHTML = '<p class="no-alerts">Aucune alerte récente</p>';
            }
        }

        async function startLoadTest() {
            const btn = event.target;
            btn.disabled = true;
            btn.textContent = '⏳ Test en cours...';
            
            try {
                const response = await fetch('/api/performance/load-test', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    }
                });
                
                const results = await response.json();
                displayLoadTestResults(results);
                
            } catch (error) {
                console.error('Erreur lors du test de charge:', error);
                alert('Erreur lors du test de charge');
            } finally {
                btn.disabled = false;
                btn.textContent = '⚡ Test de Charge';
            }
        }

        function displayLoadTestResults(results) {
            const container = document.getElementById('loadTestResults');
            
            if (results.individual_results && results.individual_results.length > 0) {
                let html = '<div class="test-results">';
                
                results.individual_results.forEach((result, index) => {
                    html += `
                        <div class="test-result-card">
                            <h4>Test ${index + 1}</h4>
                            <p><strong>Requêtes totales:</strong> ${result.total_requests}</p>
                            <p><strong>Succès:</strong> ${result.successful_requests}</p>
                            <p><strong>Temps moyen:</strong> ${result.avg_response_time.toFixed(2)}s</p>
                            <p><strong>Req/sec:</strong> ${result.requests_per_second.toFixed(1)}</p>
                        </div>
                    `;
                });
                
                html += '</div>';
                container.innerHTML = html;
            }
        }

        async function startMonitoring() {
            if (isMonitoring) return;
            
            isMonitoring = true;
            const btn = event.target;
            btn.textContent = '📊 Monitoring actif...';
            btn.disabled = true;
            
            try {
                await fetch('/api/performance/monitoring/start', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        duration: 300,
                        interval: 30
                    })
                });
                
                setTimeout(() => {
                    isMonitoring = false;
                    btn.textContent = '📊 Monitoring';
                    btn.disabled = false;
                }, 300000); // 5 minutes
                
            } catch (error) {
                console.error('Erreur lors du démarrage du monitoring:', error);
                isMonitoring = false;
                btn.textContent = '📊 Monitoring';
                btn.disabled = false;
            }
        }

        async function clearCache() {
            if (!confirm('Êtes-vous sûr de vouloir vider le cache ?')) return;
            
            try {
                const response = await fetch('/api/performance/cache/clear', {
                    method: 'POST'
                });
                
                const result = await response.json();
                alert('Cache vidé avec succès');
                refreshData();
                
            } catch (error) {
                console.error('Erreur lors du vidage du cache:', error);
                alert('Erreur lors du vidage du cache');
            }
        }
        """
