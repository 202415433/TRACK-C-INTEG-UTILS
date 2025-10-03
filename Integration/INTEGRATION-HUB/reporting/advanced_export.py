"""
Système d'export et reporting avancé
Génération PDF asynchrone, streaming CSV, historique des simulations
"""

import asyncio
import io
import csv
import json
from typing import Dict, Any, List, Optional, AsyncGenerator
from datetime import datetime, timedelta
from pathlib import Path
import uuid
import logging

from config import settings
from logging_config import get_logger
from async_processing.task_queue import task_queue, TaskPriority

logger = get_logger(__name__)

class AdvancedExportService:
    """Service d'export et reporting avancé"""
    
    def __init__(self):
        self.export_dir = Path(settings.EXPORT_DIR)
        self.export_dir.mkdir(parents=True, exist_ok=True)
        
    async def generate_pdf_async(self, simulation_id: str, user_id: str, 
                               include_charts: bool = True, 
                               include_detailed_breakdown: bool = True) -> str:
        """Génère un PDF de manière asynchrone"""
        
        # Soumettre la tâche d'export PDF
        task_id = await task_queue.submit_task(
            task_type="pdf_export",
            user_id=user_id,
            parameters={
                'simulation_id': simulation_id,
                'user_id': user_id,
                'include_charts': include_charts,
                'include_detailed_breakdown': include_detailed_breakdown,
                'export_type': 'pdf'
            },
            priority=TaskPriority.NORMAL,
            estimated_duration=15  # 15 secondes estimées
        )
        
        logger.info(f"Export PDF asynchrone soumis: {task_id} pour simulation {simulation_id}")
        
        return task_id
    
    async def stream_csv_export(self, simulation_ids: List[str], user_id: str) -> AsyncGenerator[str, None]:
        """Génère un export CSV en streaming pour plusieurs simulations"""
        
        try:
            # En-têtes CSV
            headers = [
                'simulation_id', 'user_id', 'session_name', 'restaurant_theme', 
                'revenue_size', 'daily_capacity', 'staff_count', 'total_cost',
                'staff_costs', 'equipment_costs', 'location_costs', 'operational_costs',
                'created_at', 'calculation_engine'
            ]
            
            # Générer l'en-tête
            output = io.StringIO()
            writer = csv.writer(output)
            writer.writerow(headers)
            yield output.getvalue()
            output.seek(0)
            output.truncate(0)
            
            # Traiter chaque simulation
            for i, simulation_id in enumerate(simulation_ids):
                try:
                    # Récupérer les données de simulation
                    simulation_data = await self._get_simulation_data(simulation_id, user_id)
                    
                    if simulation_data:
                        # Écrire la ligne CSV
                        row = [
                            simulation_data.get('simulation_id', ''),
                            simulation_data.get('user_id', ''),
                            simulation_data.get('parameters', {}).get('session_name', ''),
                            simulation_data.get('parameters', {}).get('restaurant_theme', ''),
                            simulation_data.get('parameters', {}).get('revenue_size', ''),
                            simulation_data.get('parameters', {}).get('daily_capacity', ''),
                            simulation_data.get('parameters', {}).get('staff_count', ''),
                            simulation_data.get('results', {}).get('total_cost', 0),
                            simulation_data.get('results', {}).get('staff_costs', 0),
                            simulation_data.get('results', {}).get('equipment_costs', 0),
                            simulation_data.get('results', {}).get('location_costs', 0),
                            simulation_data.get('results', {}).get('operational_costs', 0),
                            simulation_data.get('created_at', ''),
                            simulation_data.get('calculation_engine', '')
                        ]
                        
                        writer.writerow(row)
                        yield output.getvalue()
                        output.seek(0)
                        output.truncate(0)
                    
                    # Petite pause pour éviter la surcharge
                    if i % 10 == 0:
                        await asyncio.sleep(0.1)
                        
                except Exception as e:
                    logger.warning(f"Erreur export simulation {simulation_id}: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Erreur streaming CSV: {e}")
            yield f"# Erreur: {str(e)}\n"
    
    async def generate_simulation_history_report(self, user_id: str, 
                                               date_from: Optional[datetime] = None,
                                               date_to: Optional[datetime] = None,
                                               format: str = 'json') -> Dict[str, Any]:
        """Génère un rapport d'historique des simulations"""
        
        try:
            # Définir la période par défaut (30 derniers jours)
            if not date_from:
                date_from = datetime.now() - timedelta(days=30)
            if not date_to:
                date_to = datetime.now()
            
            # Récupérer les simulations de l'utilisateur
            simulations = await self._get_user_simulations_history(user_id, date_from, date_to)
            
            # Calculer les statistiques
            stats = self._calculate_simulation_stats(simulations)
            
            # Générer le rapport
            report = {
                "report_id": str(uuid.uuid4()),
                "user_id": user_id,
                "period": {
                    "from": date_from.isoformat(),
                    "to": date_to.isoformat()
                },
                "statistics": stats,
                "simulations": simulations,
                "generated_at": datetime.now().isoformat(),
                "format": format
            }
            
            # Sauvegarder le rapport si demandé
            if format in ['pdf', 'excel']:
                report_file = await self._save_report_file(report, format, user_id)
                report["file_path"] = report_file
            
            return report
            
        except Exception as e:
            logger.error(f"Erreur génération rapport historique: {e}")
            raise
    
    async def generate_comparative_analysis(self, simulation_ids: List[str], 
                                          user_id: str, analysis_type: str = 'cost_comparison') -> Dict[str, Any]:
        """Génère une analyse comparative entre plusieurs simulations"""
        
        try:
            if len(simulation_ids) < 2:
                raise ValueError("Au moins 2 simulations sont nécessaires pour la comparaison")
            
            # Récupérer les données des simulations
            simulations_data = []
            for sim_id in simulation_ids:
                sim_data = await self._get_simulation_data(sim_id, user_id)
                if sim_data:
                    simulations_data.append(sim_data)
            
            if len(simulations_data) < 2:
                raise ValueError("Pas assez de simulations valides pour la comparaison")
            
            # Effectuer l'analyse selon le type
            if analysis_type == 'cost_comparison':
                analysis = self._perform_cost_comparison(simulations_data)
            elif analysis_type == 'efficiency_analysis':
                analysis = self._perform_efficiency_analysis(simulations_data)
            elif analysis_type == 'roi_analysis':
                analysis = self._perform_roi_analysis(simulations_data)
            else:
                raise ValueError(f"Type d'analyse non supporté: {analysis_type}")
            
            return {
                "analysis_id": str(uuid.uuid4()),
                "user_id": user_id,
                "analysis_type": analysis_type,
                "simulation_ids": simulation_ids,
                "simulations_count": len(simulations_data),
                "analysis_results": analysis,
                "generated_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Erreur analyse comparative: {e}")
            raise
    
    async def _get_simulation_data(self, simulation_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        """Récupère les données d'une simulation"""
        try:
            # TODO: Récupérer depuis PostgreSQL
            # Pour l'instant, on simule des données
            return {
                "simulation_id": simulation_id,
                "user_id": user_id,
                "parameters": {
                    "session_name": f"Simulation {simulation_id[:8]}",
                    "restaurant_theme": "casual_dining",
                    "revenue_size": "medium",
                    "daily_capacity": 120,
                    "staff_count": 8
                },
                "results": {
                    "total_cost": 250000.0,
                    "staff_costs": 120000.0,
                    "equipment_costs": 30000.0,
                    "location_costs": 48000.0,
                    "operational_costs": 52000.0
                },
                "created_at": datetime.now().isoformat(),
                "calculation_engine": "Mock-FACE"
            }
            
        except Exception as e:
            logger.error(f"Erreur récupération simulation {simulation_id}: {e}")
            return None
    
    async def _get_user_simulations_history(self, user_id: str, date_from: datetime, 
                                          date_to: datetime) -> List[Dict[str, Any]]:
        """Récupère l'historique des simulations d'un utilisateur"""
        try:
            # TODO: Récupérer depuis PostgreSQL
            # Pour l'instant, on génère des données mock
            simulations = []
            
            for i in range(5):  # 5 simulations d'exemple
                sim_date = date_from + timedelta(days=i*2)
                simulations.append({
                    "simulation_id": str(uuid.uuid4()),
                    "user_id": user_id,
                    "parameters": {
                        "session_name": f"Simulation {i+1}",
                        "restaurant_theme": ["fast_food", "casual_dining", "fine_dining"][i % 3],
                        "revenue_size": ["small", "medium", "large"][i % 3],
                        "daily_capacity": 100 + i * 20,
                        "staff_count": 5 + i * 2
                    },
                    "results": {
                        "total_cost": 200000 + i * 50000,
                        "staff_costs": 100000 + i * 20000,
                        "equipment_costs": 25000 + i * 5000,
                        "location_costs": 40000 + i * 8000,
                        "operational_costs": 35000 + i * 17000
                    },
                    "created_at": sim_date.isoformat(),
                    "calculation_engine": "Mock-FACE"
                })
            
            return simulations
            
        except Exception as e:
            logger.error(f"Erreur récupération historique: {e}")
            return []
    
    def _calculate_simulation_stats(self, simulations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calcule les statistiques des simulations"""
        if not simulations:
            return {}
        
        total_costs = [sim['results']['total_cost'] for sim in simulations]
        themes = [sim['parameters']['restaurant_theme'] for sim in simulations]
        
        # Statistiques de base
        stats = {
            "total_simulations": len(simulations),
            "cost_statistics": {
                "min_cost": min(total_costs),
                "max_cost": max(total_costs),
                "avg_cost": sum(total_costs) / len(total_costs),
                "total_cost_sum": sum(total_costs)
            },
            "theme_distribution": {},
            "period_analysis": {
                "first_simulation": min(sim['created_at'] for sim in simulations),
                "last_simulation": max(sim['created_at'] for sim in simulations)
            }
        }
        
        # Distribution par thème
        for theme in set(themes):
            stats["theme_distribution"][theme] = themes.count(theme)
        
        return stats
    
    def _perform_cost_comparison(self, simulations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Effectue une comparaison des coûts"""
        
        comparison = {
            "comparison_type": "cost_analysis",
            "simulations_compared": len(simulations),
            "cost_categories": {
                "total_cost": [],
                "staff_costs": [],
                "equipment_costs": [],
                "location_costs": [],
                "operational_costs": []
            },
            "rankings": {},
            "insights": []
        }
        
        # Collecter les données par catégorie
        for sim in simulations:
            results = sim['results']
            comparison["cost_categories"]["total_cost"].append({
                "simulation_id": sim['simulation_id'],
                "value": results['total_cost'],
                "theme": sim['parameters']['restaurant_theme']
            })
            comparison["cost_categories"]["staff_costs"].append({
                "simulation_id": sim['simulation_id'],
                "value": results['staff_costs'],
                "theme": sim['parameters']['restaurant_theme']
            })
            # ... autres catégories
        
        # Calculer les classements
        for category, values in comparison["cost_categories"].items():
            sorted_values = sorted(values, key=lambda x: x['value'])
            comparison["rankings"][category] = {
                "lowest": sorted_values[0],
                "highest": sorted_values[-1],
                "median": sorted_values[len(sorted_values)//2]
            }
        
        # Générer des insights
        comparison["insights"] = [
            f"La simulation la moins coûteuse est {comparison['rankings']['total_cost']['lowest']['simulation_id'][:8]}",
            f"L'écart de coût total est de {comparison['rankings']['total_cost']['highest']['value'] - comparison['rankings']['total_cost']['lowest']['value']:,.2f} CAD$"
        ]
        
        return comparison
    
    def _perform_efficiency_analysis(self, simulations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Effectue une analyse d'efficacité"""
        
        efficiency_metrics = []
        
        for sim in simulations:
            params = sim['parameters']
            results = sim['results']
            
            # Calculer des métriques d'efficacité
            cost_per_cover = results['total_cost'] / params['daily_capacity'] / 365
            cost_per_staff = results['total_cost'] / params['staff_count']
            staff_productivity = params['daily_capacity'] / params['staff_count']
            
            efficiency_metrics.append({
                "simulation_id": sim['simulation_id'],
                "theme": params['restaurant_theme'],
                "cost_per_cover_per_day": round(cost_per_cover, 2),
                "cost_per_staff_member": round(cost_per_staff, 2),
                "covers_per_staff_per_day": round(staff_productivity, 2),
                "efficiency_score": round((staff_productivity / cost_per_cover) * 100, 2)
            })
        
        # Trier par score d'efficacité
        efficiency_metrics.sort(key=lambda x: x['efficiency_score'], reverse=True)
        
        return {
            "analysis_type": "efficiency_analysis",
            "metrics": efficiency_metrics,
            "best_performer": efficiency_metrics[0] if efficiency_metrics else None,
            "worst_performer": efficiency_metrics[-1] if efficiency_metrics else None,
            "average_efficiency": sum(m['efficiency_score'] for m in efficiency_metrics) / len(efficiency_metrics) if efficiency_metrics else 0
        }
    
    def _perform_roi_analysis(self, simulations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Effectue une analyse de ROI (Return on Investment)"""
        
        # Estimation simplifiée du ROI basée sur les revenus potentiels
        roi_analysis = []
        
        for sim in simulations:
            params = sim['parameters']
            results = sim['results']
            
            # Estimer les revenus annuels (prix moyen par couvert selon le thème)
            price_per_cover = {
                'fast_food': 12,
                'casual_dining': 25,
                'fine_dining': 65,
                'cloud_kitchen': 18,
                'food_truck': 15
            }.get(params['restaurant_theme'], 25)
            
            annual_revenue = params['daily_capacity'] * price_per_cover * 365 * 0.7  # 70% d'occupation
            annual_profit = annual_revenue * 0.15  # Marge bénéficiaire 15%
            roi_percentage = (annual_profit / results['total_cost']) * 100
            
            roi_analysis.append({
                "simulation_id": sim['simulation_id'],
                "theme": params['restaurant_theme'],
                "estimated_annual_revenue": round(annual_revenue, 2),
                "estimated_annual_profit": round(annual_profit, 2),
                "total_investment": results['total_cost'],
                "roi_percentage": round(roi_percentage, 2),
                "payback_period_years": round(results['total_cost'] / annual_profit, 1) if annual_profit > 0 else float('inf')
            })
        
        # Trier par ROI
        roi_analysis.sort(key=lambda x: x['roi_percentage'], reverse=True)
        
        return {
            "analysis_type": "roi_analysis",
            "roi_metrics": roi_analysis,
            "best_roi": roi_analysis[0] if roi_analysis else None,
            "worst_roi": roi_analysis[-1] if roi_analysis else None,
            "average_roi": sum(r['roi_percentage'] for r in roi_analysis) / len(roi_analysis) if roi_analysis else 0
        }
    
    async def _save_report_file(self, report: Dict[str, Any], format: str, user_id: str) -> str:
        """Sauvegarde un rapport dans un fichier"""
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"report_{user_id}_{timestamp}.{format}"
        filepath = self.export_dir / filename
        
        if format == 'json':
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
        
        # TODO: Implémenter PDF et Excel
        
        return str(filepath)

# Instance globale
advanced_export_service = AdvancedExportService()
