"""
Service d'intégration Track A - FACE
Adaptation du moteur de calcul financier pour architecture microservice
"""

import sys
import os
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid
import asyncio

# Configuration des chemins
TRACK_A_PATH = Path(__file__).parent.parent.parent / "Track-A-FACE"
HUB_PATH = Path(__file__).parent.parent

# Imports Hub d'abord
sys.path.insert(0, str(HUB_PATH))
from config import settings
from logging_config import get_logger
from database.face_postgres_adapter import face_postgres_adapter
from cache.redis_cache import redis_cache, cache_simulation
from async_processing.task_queue import task_queue, TaskPriority

# Puis imports Track A
TRACK_A_AVAILABLE = False
CalculationEngine = None
TotalCostSummary = None
CostBreakdown = None
RestaurantInputs = None
InputHandler = None
SQLiteManager = None

if TRACK_A_PATH.exists():
    try:
        # Ajouter temporairement Track A au path
        sys.path.insert(0, str(TRACK_A_PATH))
        
        # Imports Track A
        from engine import CalculationEngine
        from engine_classes import TotalCostSummary, CostBreakdown
        from input_handler import RestaurantInputs, InputHandler
        from sql import DatabaseManager as SQLiteManager
        
        # Retirer Track A du path pour éviter les conflits
        sys.path.remove(str(TRACK_A_PATH))
        
        TRACK_A_AVAILABLE = True
        logging.info("Track A importé avec succès")
        
    except ImportError as e:
        logging.warning(f"Track A non disponible: {e}")
        TRACK_A_AVAILABLE = False
        if str(TRACK_A_PATH) in sys.path:
            sys.path.remove(str(TRACK_A_PATH))
else:
    logging.warning(f"Chemin Track A non trouvé: {TRACK_A_PATH}")

logger = get_logger(__name__)

class FaceService:
    """Service d'intégration pour Track A - FACE"""
    
    def __init__(self):
        self.track_a_available = TRACK_A_AVAILABLE
        self.calculation_engine = None
        self.input_handler = None
        
        if self.track_a_available:
            self._initialize_track_a()
        else:
            logger.warning("Track A non disponible - mode simulation")
    
    def _initialize_track_a(self):
        """Initialise le moteur Track A"""
        try:
            # Initialiser le moteur avec la DB SQLite existante
            db_path = TRACK_A_PATH / "data" / "face_engine.db"
            self.calculation_engine = CalculationEngine(db_path)
            self.input_handler = InputHandler()
            
            logger.info("Moteur Track A initialisé avec succès")
            
        except Exception as e:
            logger.error(f"Erreur initialisation Track A: {e}")
            self.track_a_available = False
    
    async def simulate_restaurant_costs(self, simulation_data: Dict[str, Any], user_id: str, 
                                      use_cache: bool = True, force_async: bool = False) -> Dict[str, Any]:
        """
        Simule les coûts d'un restaurant avec optimisations de performance
        
        Args:
            simulation_data: Paramètres de simulation
            user_id: ID de l'utilisateur
            use_cache: Utiliser le cache Redis si disponible
            force_async: Forcer le traitement asynchrone
            
        Returns:
            Résultats de simulation avec ID ou task_id si asynchrone
        """
        
        # Vérifier le cache en premier si activé
        if use_cache and redis_cache.is_connected:
            cached_result = await redis_cache.get_simulation_cache(simulation_data)
            if cached_result:
                logger.info("Résultat trouvé en cache Redis")
                return cached_result
        
        # Déterminer si on doit traiter en asynchrone
        should_process_async = force_async or self._should_process_async(simulation_data)
        
        if should_process_async:
            # Traitement asynchrone pour les gros calculs
            task_id = await task_queue.submit_task(
                task_type="face_simulation",
                user_id=user_id,
                parameters={
                    'simulation_data': simulation_data,
                    'user_id': user_id,
                    'detailed_analysis': True
                },
                priority=TaskPriority.NORMAL,
                estimated_duration=30  # 30 secondes estimées
            )
            
            return {
                "task_id": task_id,
                "status": "processing_async",
                "message": "Simulation en cours de traitement asynchrone",
                "estimated_completion": "30 secondes"
            }
        
        # Traitement synchrone standard
        if not self.track_a_available:
            result = self._simulate_mock_calculation(simulation_data, user_id)
        else:
            result = await self._execute_track_a_simulation(simulation_data, user_id)
        
        # Mettre en cache le résultat
        if use_cache and redis_cache.is_connected and result:
            await redis_cache.set_simulation_cache(simulation_data, result, ttl=3600)
        
        return result
    
    def _should_process_async(self, simulation_data: Dict[str, Any]) -> bool:
        """Détermine si une simulation doit être traitée en asynchrone"""
        # Critères pour traitement asynchrone
        daily_capacity = simulation_data.get('daily_capacity', 0)
        staff_count = simulation_data.get('staff_count', 0)
        equipment_value = simulation_data.get('equipment_value', 0)
        
        # Traitement asynchrone pour les gros restaurants
        return (
            daily_capacity > 500 or  # Plus de 500 couverts/jour
            staff_count > 20 or      # Plus de 20 employés
            equipment_value > 500000 # Plus de 500K$ d'équipement
        )
    
    async def _execute_track_a_simulation(self, simulation_data: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """Exécute une simulation avec le moteur Track A réel"""
        try:
            # Convertir les données en RestaurantInputs
            restaurant_inputs = self._convert_to_restaurant_inputs(simulation_data)
            
            # Exécuter le calcul via Track A
            summary = await asyncio.to_thread(
                self.calculation_engine.calculate_restaurant_costs,
                restaurant_inputs
            )
            
            # Générer un ID unique pour cette simulation
            simulation_id = str(uuid.uuid4())
            
            # Sauvegarder dans PostgreSQL (Hub)
            await self._save_simulation_to_postgres(simulation_id, summary, user_id, simulation_data)
            
            # Retourner les résultats
            return {
                "simulation_id": simulation_id,
                "user_id": user_id,
                "parameters": simulation_data,
                "results": {
                    "total_cost": summary.total_cost,
                    "staff_costs": summary.staff_costs,
                    "equipment_costs": summary.equipment_costs,
                    "location_costs": summary.location_costs,
                    "operational_costs": summary.operational_costs
                },
                "cost_breakdowns": [
                    {
                        "category": breakdown.category,
                        "subcategory": breakdown.subcategory,
                        "amount": breakdown.amount,
                        "formula": breakdown.formula,
                        "details": breakdown.details
                    }
                    for breakdown in summary.cost_breakdowns
                ],
                "status": "completed",
                "created_at": datetime.now().isoformat(),
                "calculation_engine": "Track-A-FACE",
                "version": "1.0.0"
            }
            
        except Exception as e:
            logger.error(f"Erreur simulation Track A: {e}")
            raise Exception(f"Erreur lors de la simulation: {str(e)}")
    
    def _convert_to_restaurant_inputs(self, data: Dict[str, Any]) -> 'RestaurantInputs':
        """Convertit les données API en RestaurantInputs Track A"""
        
        # Valeurs par défaut et validation
        defaults = {
            'session_name': data.get('session_name', f"Simulation_{datetime.now().strftime('%Y%m%d_%H%M%S')}"),
            'restaurant_theme': data.get('restaurant_theme', 'casual_dining'),
            'revenue_size': data.get('revenue_size', 'medium'),
            'kitchen_size_sqm': float(data.get('kitchen_size_sqm', 80.0)),
            'kitchen_workstations': int(data.get('kitchen_workstations', 4)),
            'daily_capacity': int(data.get('daily_capacity', 120)),
            'staff_count': int(data.get('staff_count', 8)),
            'staff_experience_level': data.get('staff_experience_level', 'intermediate'),
            'training_hours_needed': int(data.get('training_hours_needed', 40)),
            'equipment_age_years': int(data.get('equipment_age_years', 3)),
            'equipment_condition': data.get('equipment_condition', 'good'),
            'equipment_value': float(data.get('equipment_value', 150000.0)),
            'location_rent_sqm': float(data.get('location_rent_sqm', 45.0))
        }
        
        # Créer l'objet RestaurantInputs via InputHandler
        return self.input_handler.create_inputs(**defaults)
    
    async def _save_simulation_to_postgres(self, simulation_id: str, summary: 'TotalCostSummary', 
                                         user_id: str, original_data: Dict[str, Any]):
        """Sauvegarde la simulation dans PostgreSQL (Hub)"""
        try:
            # Initialiser l'adaptateur si nécessaire
            if not face_postgres_adapter.pg_pool:
                await face_postgres_adapter.initialize()
            
            # Sauvegarder via l'adaptateur
            await face_postgres_adapter.save_simulation(simulation_id, summary, user_id, original_data)
            
            logger.info(
                f"Simulation sauvegardée dans PostgreSQL: {simulation_id}",
                extra={
                    "simulation_id": simulation_id,
                    "user_id": user_id,
                    "total_cost": summary.total_cost,
                    "theme": original_data.get('restaurant_theme'),
                    "revenue_size": original_data.get('revenue_size')
                }
            )
            
        except Exception as e:
            logger.error(f"Erreur sauvegarde PostgreSQL: {e}")
            # Ne pas faire échouer la simulation pour un problème de sauvegarde
    
    def _simulate_mock_calculation(self, simulation_data: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """Simulation mock si Track A non disponible"""
        simulation_id = str(uuid.uuid4())
        
        # Calculs simplifiés pour la démo
        theme = simulation_data.get('restaurant_theme', 'casual_dining')
        revenue_size = simulation_data.get('revenue_size', 'medium')
        daily_capacity = int(simulation_data.get('daily_capacity', 120))
        staff_count = int(simulation_data.get('staff_count', 8))
        equipment_value = float(simulation_data.get('equipment_value', 150000.0))
        
        # Facteurs simplifiés
        theme_multipliers = {
            'fast_food': 0.8,
            'casual_dining': 1.0,
            'fine_dining': 1.5,
            'cloud_kitchen': 0.9,
            'food_truck': 0.7
        }
        
        size_multipliers = {
            'small': 0.8,
            'medium': 1.0,
            'large': 1.3,
            'enterprise': 1.6
        }
        
        theme_mult = theme_multipliers.get(theme, 1.0)
        size_mult = size_multipliers.get(revenue_size, 1.0)
        
        # Calculs mock
        base_staff_cost = staff_count * 45000 * theme_mult * size_mult
        base_equipment_cost = equipment_value * 0.15 * theme_mult
        base_location_cost = daily_capacity * 200 * theme_mult
        base_operational_cost = daily_capacity * 300 * 12 * theme_mult * size_mult
        
        total_cost = base_staff_cost + base_equipment_cost + base_location_cost + base_operational_cost
        
        return {
            "simulation_id": simulation_id,
            "user_id": user_id,
            "parameters": simulation_data,
            "results": {
                "total_cost": round(total_cost, 2),
                "staff_costs": round(base_staff_cost, 2),
                "equipment_costs": round(base_equipment_cost, 2),
                "location_costs": round(base_location_cost, 2),
                "operational_costs": round(base_operational_cost, 2)
            },
            "cost_breakdowns": [
                {
                    "category": "staff",
                    "subcategory": "salaires_annuels",
                    "amount": round(base_staff_cost, 2),
                    "formula": f"{staff_count} × 45000 × {theme_mult} × {size_mult}",
                    "details": {"mode": "mock_calculation"}
                },
                {
                    "category": "equipment", 
                    "subcategory": "depreciation_annuelle",
                    "amount": round(base_equipment_cost, 2),
                    "formula": f"{equipment_value} × 0.15 × {theme_mult}",
                    "details": {"mode": "mock_calculation"}
                }
            ],
            "status": "completed",
            "created_at": datetime.now().isoformat(),
            "calculation_engine": "Mock-FACE",
            "version": "1.0.0-mock",
            "warning": "Track A non disponible - calculs simplifiés"
        }
    
    async def get_scenarios(self, comparison_name: Optional[str] = None, user_id: Optional[str] = None, 
                          use_cache: bool = True) -> List[Dict[str, Any]]:
        """Récupère les scénarios de comparaison avec cache"""
        
        # Vérifier le cache en premier
        if use_cache and redis_cache.is_connected:
            cached_scenarios = await redis_cache.get_scenarios_cache(comparison_name)
            if cached_scenarios:
                logger.info("Scénarios trouvés en cache Redis")
                return cached_scenarios
        
        if not self.track_a_available:
            scenarios = self._get_mock_scenarios(comparison_name, user_id)
        else:
            scenarios = await self._get_scenarios_from_db(comparison_name, user_id)
        
        # Mettre en cache les résultats
        if use_cache and redis_cache.is_connected and scenarios:
            await redis_cache.set_scenarios_cache(scenarios, comparison_name, ttl=1800)
        
        return scenarios
    
    async def _get_scenarios_from_db(self, comparison_name: Optional[str] = None, 
                                   user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Récupère les scénarios depuis la base de données"""
        try:
            scenarios = []
            
            # Accéder aux DAOs Track A
            from sql import get_all_daos
            db_manager = SQLiteManager(TRACK_A_PATH / "data" / "face_engine.db")
            db_manager.connect()
            
            try:
                daos = get_all_daos(db_manager)
                scenarios_dao = daos['scenarios']
                
                if comparison_name:
                    scenario_rows = scenarios_dao.get_comparison_scenarios(comparison_name)
                else:
                    # Récupérer tous les scénarios (limité)
                    query = """
                    SELECT s.*, i.session_name, i.restaurant_theme 
                    FROM scenarios s
                    JOIN inputs i ON s.input_session_id = i.id
                    ORDER BY s.created_at DESC
                    LIMIT 50
                    """
                    scenario_rows = db_manager.execute_query(query)
                
                for row in scenario_rows:
                    scenarios.append({
                        "scenario_id": row['id'],
                        "comparison_name": row['comparison_name'],
                        "scenario_name": row['scenario_name'],
                        "session_name": row['session_name'],
                        "restaurant_theme": row['restaurant_theme'],
                        "total_cost": row['total_cost'],
                        "created_at": row['created_at']
                    })
                    
            finally:
                db_manager.disconnect()
            
            return scenarios
            
        except Exception as e:
            logger.error(f"Erreur récupération scénarios: {e}")
            return self._get_mock_scenarios(comparison_name, user_id)
    
    def _get_mock_scenarios(self, comparison_name: Optional[str] = None, user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Scénarios mock si Track A non disponible"""
        mock_scenarios = [
            {
                "scenario_id": "mock-1",
                "comparison_name": comparison_name or "Demo Comparison",
                "scenario_name": "Restaurant Fast Food",
                "session_name": "Fast Food Demo",
                "restaurant_theme": "fast_food",
                "total_cost": 185000.00,
                "created_at": "2025-09-29T10:00:00"
            },
            {
                "scenario_id": "mock-2", 
                "comparison_name": comparison_name or "Demo Comparison",
                "scenario_name": "Restaurant Casual",
                "session_name": "Casual Dining Demo",
                "restaurant_theme": "casual_dining",
                "total_cost": 245000.00,
                "created_at": "2025-09-29T10:30:00"
            },
            {
                "scenario_id": "mock-3",
                "comparison_name": comparison_name or "Demo Comparison", 
                "scenario_name": "Restaurant Fine Dining",
                "session_name": "Fine Dining Demo",
                "restaurant_theme": "fine_dining",
                "total_cost": 425000.00,
                "created_at": "2025-09-29T11:00:00"
            }
        ]
        
        if comparison_name:
            return [s for s in mock_scenarios if s["comparison_name"] == comparison_name]
        
        return mock_scenarios
    
    async def export_simulation(self, simulation_id: str, export_format: str, user_id: str) -> Dict[str, Any]:
        """Exporte une simulation en PDF ou CSV"""
        
        try:
            # TODO: Récupérer la simulation depuis PostgreSQL
            # Pour l'instant, on génère un export mock
            
            if export_format.lower() not in ['pdf', 'csv']:
                raise ValueError("Format d'export non supporté. Utilisez 'pdf' ou 'csv'")
            
            # Générer le nom de fichier
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"face_simulation_{simulation_id[:8]}_{timestamp}.{export_format.lower()}"
            filepath = Path(settings.EXPORT_DIR) / filename
            
            # Créer le répertoire d'export
            filepath.parent.mkdir(parents=True, exist_ok=True)
            
            if export_format.lower() == 'pdf':
                await self._generate_pdf_export(simulation_id, filepath)
            else:  # CSV
                await self._generate_csv_export(simulation_id, filepath)
            
            return {
                "export_id": str(uuid.uuid4()),
                "simulation_id": simulation_id,
                "format": export_format.lower(),
                "filename": filename,
                "filepath": str(filepath),
                "size_bytes": filepath.stat().st_size if filepath.exists() else 0,
                "created_at": datetime.now().isoformat(),
                "download_url": f"/exports/{filename}",
                "status": "completed"
            }
            
        except Exception as e:
            logger.error(f"Erreur export simulation {simulation_id}: {e}")
            raise Exception(f"Erreur lors de l'export: {str(e)}")
    
    async def _generate_pdf_export(self, simulation_id: str, filepath: Path):
        """Génère un export PDF"""
        try:
            # Import conditionnel de reportlab
            from reportlab.lib.pagesizes import letter, A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.lib import colors
            
            # Créer le document PDF
            doc = SimpleDocTemplate(str(filepath), pagesize=A4)
            styles = getSampleStyleSheet()
            story = []
            
            # Titre
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                spaceAfter=30,
                textColor=colors.HexColor('#2c3e50')
            )
            story.append(Paragraph("Rapport de Simulation FACE", title_style))
            story.append(Spacer(1, 20))
            
            # Informations de simulation
            info_data = [
                ['ID Simulation:', simulation_id],
                ['Date de génération:', datetime.now().strftime('%d/%m/%Y %H:%M:%S')],
                ['Moteur de calcul:', 'Track A - FACE'],
                ['Version:', '1.0.0']
            ]
            
            info_table = Table(info_data, colWidths=[2*inch, 4*inch])
            info_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(info_table)
            story.append(Spacer(1, 30))
            
            # Note
            note = Paragraph(
                "<i>Note: Ce rapport a été généré par l'INTEGRATION-HUB. "
                "Les calculs détaillés sont disponibles via l'API.</i>",
                styles['Normal']
            )
            story.append(note)
            
            # Construire le PDF
            doc.build(story)
            
            logger.info(f"Export PDF généré: {filepath}")
            
        except ImportError:
            # Fallback si reportlab n'est pas disponible
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"Rapport de Simulation FACE\n")
                f.write(f"========================\n\n")
                f.write(f"ID Simulation: {simulation_id}\n")
                f.write(f"Date: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
                f.write(f"Moteur: Track A - FACE\n\n")
                f.write(f"Note: Export PDF complet nécessite reportlab\n")
            
            logger.warning("Export PDF simplifié (reportlab non disponible)")
    
    async def _generate_csv_export(self, simulation_id: str, filepath: Path):
        """Génère un export CSV"""
        import csv
        
        # Données d'exemple pour le CSV
        csv_data = [
            ['simulation_id', 'category', 'subcategory', 'amount', 'formula', 'created_at'],
            [simulation_id, 'staff', 'salaires_annuels', '120000.00', 'Mock formula', datetime.now().isoformat()],
            [simulation_id, 'equipment', 'depreciation', '25000.00', 'Mock formula', datetime.now().isoformat()],
            [simulation_id, 'location', 'loyer_annuel', '48000.00', 'Mock formula', datetime.now().isoformat()],
            [simulation_id, 'operations', 'matieres_premieres', '85000.00', 'Mock formula', datetime.now().isoformat()]
        ]
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerows(csv_data)
        
        logger.info(f"Export CSV généré: {filepath}")
    
    def close(self):
        """Ferme proprement les connexions"""
        if self.calculation_engine:
            self.calculation_engine.close()
        logger.info("Service FACE fermé")

# Instance globale du service
face_service = FaceService()
