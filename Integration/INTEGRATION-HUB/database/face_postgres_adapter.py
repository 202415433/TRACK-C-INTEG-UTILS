"""
Adaptateur PostgreSQL pour Track A - FACE
Migration et adaptation des données SQLite vers PostgreSQL centralisé
"""

import asyncio
import logging
import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime
from pathlib import Path
import asyncpg
import sqlite3

from config import settings
from logging_config import get_logger

logger = get_logger(__name__)

class FacePostgresAdapter:
    """Adaptateur PostgreSQL pour Track A - FACE"""
    
    def __init__(self):
        self.pg_pool = None
        self.sqlite_path = Path(__file__).parent.parent.parent / "Track-A-FACE" / "data" / "face_engine.db"
    
    async def initialize(self):
        """Initialise la connexion PostgreSQL"""
        try:
            self.pg_pool = await asyncpg.create_pool(
                settings.DATABASE_URL,
                min_size=1,
                max_size=5,
                command_timeout=60
            )
            logger.info("Pool PostgreSQL initialisé pour FACE")
            
            # Vérifier que les tables existent
            await self._ensure_tables_exist()
            
        except Exception as e:
            logger.error(f"Erreur initialisation PostgreSQL FACE: {e}")
            raise
    
    async def _ensure_tables_exist(self):
        """S'assure que les tables FACE existent dans PostgreSQL"""
        async with self.pg_pool.acquire() as conn:
            # Vérifier si les tables face_simulations existent
            result = await conn.fetchval("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_name = 'face_simulations'
                )
            """)
            
            if not result:
                logger.warning("Tables FACE non trouvées dans PostgreSQL - création nécessaire")
                await self._create_face_tables(conn)
            else:
                logger.info("Tables FACE trouvées dans PostgreSQL")
    
    async def _create_face_tables(self, conn):
        """Crée les tables FACE dans PostgreSQL"""
        
        # Table des simulations
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS face_simulations (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                user_id UUID,
                simulation_name VARCHAR(255),
                session_name VARCHAR(255),
                restaurant_theme VARCHAR(100) NOT NULL,
                revenue_size VARCHAR(50) NOT NULL,
                kitchen_size_sqm DECIMAL(8,2),
                kitchen_workstations INTEGER,
                daily_capacity INTEGER NOT NULL,
                staff_count INTEGER NOT NULL,
                staff_experience_level VARCHAR(50),
                training_hours_needed INTEGER,
                equipment_age_years INTEGER,
                equipment_condition VARCHAR(50),
                equipment_value DECIMAL(12,2),
                location_rent_sqm DECIMAL(8,2),
                
                -- Résultats calculés
                total_cost DECIMAL(12,2) NOT NULL,
                staff_costs DECIMAL(12,2) NOT NULL,
                equipment_costs DECIMAL(12,2) NOT NULL,
                location_costs DECIMAL(12,2) NOT NULL,
                operational_costs DECIMAL(12,2) NOT NULL,
                
                -- Métadonnées
                calculation_engine VARCHAR(50) DEFAULT 'Track-A-FACE',
                engine_version VARCHAR(20) DEFAULT '1.0.0',
                status VARCHAR(50) DEFAULT 'completed',
                created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Table des détails de simulation
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS face_simulation_details (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                simulation_id UUID REFERENCES face_simulations(id) ON DELETE CASCADE,
                category VARCHAR(100) NOT NULL,
                subcategory VARCHAR(100) NOT NULL,
                amount DECIMAL(12,2) NOT NULL,
                formula TEXT,
                details JSONB,
                created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Table des facteurs de coût (migration depuis SQLite)
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS face_cost_factors (
                id SERIAL PRIMARY KEY,
                factor_name VARCHAR(100) NOT NULL,
                factor_category VARCHAR(50) NOT NULL,
                restaurant_theme VARCHAR(50),
                revenue_size VARCHAR(20),
                multiplier DECIMAL(8,4) NOT NULL DEFAULT 1.0,
                base_cost DECIMAL(10,2) DEFAULT 0,
                description TEXT,
                is_active BOOLEAN DEFAULT true,
                migrated_from_sqlite BOOLEAN DEFAULT false,
                created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Table des scénarios (migration depuis SQLite)
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS face_scenarios (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                comparison_name VARCHAR(100) NOT NULL,
                scenario_name VARCHAR(100) NOT NULL,
                simulation_id UUID REFERENCES face_simulations(id) ON DELETE CASCADE,
                total_cost DECIMAL(12,2),
                migrated_from_sqlite BOOLEAN DEFAULT false,
                created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Index pour performance
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_face_simulations_user ON face_simulations (user_id)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_face_simulations_theme ON face_simulations (restaurant_theme)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_face_simulations_created ON face_simulations (created_at)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_face_simulation_details_sim ON face_simulation_details (simulation_id)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_face_cost_factors_name ON face_cost_factors (factor_name)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_face_scenarios_comparison ON face_scenarios (comparison_name)")
        
        logger.info("Tables FACE créées dans PostgreSQL")
    
    async def save_simulation(self, simulation_id: str, summary, user_id: str, original_data: Dict[str, Any]):
        """Sauvegarde une simulation dans PostgreSQL"""
        try:
            async with self.pg_pool.acquire() as conn:
                async with conn.transaction():
                    # Insérer la simulation principale
                    await conn.execute("""
                        INSERT INTO face_simulations (
                            id, user_id, simulation_name, session_name, restaurant_theme, 
                            revenue_size, kitchen_size_sqm, kitchen_workstations, daily_capacity,
                            staff_count, staff_experience_level, training_hours_needed,
                            equipment_age_years, equipment_condition, equipment_value,
                            location_rent_sqm, total_cost, staff_costs, equipment_costs,
                            location_costs, operational_costs
                        ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, $16, $17, $18, $19, $20, $21)
                    """,
                    simulation_id, user_id,
                    original_data.get('session_name', 'Simulation'),
                    original_data.get('session_name', 'Simulation'),
                    original_data.get('restaurant_theme'),
                    original_data.get('revenue_size'),
                    original_data.get('kitchen_size_sqm'),
                    original_data.get('kitchen_workstations'),
                    original_data.get('daily_capacity'),
                    original_data.get('staff_count'),
                    original_data.get('staff_experience_level'),
                    original_data.get('training_hours_needed'),
                    original_data.get('equipment_age_years'),
                    original_data.get('equipment_condition'),
                    original_data.get('equipment_value'),
                    original_data.get('location_rent_sqm'),
                    summary.total_cost,
                    summary.staff_costs,
                    summary.equipment_costs,
                    summary.location_costs,
                    summary.operational_costs
                    )
                    
                    # Insérer les détails de calcul
                    for breakdown in summary.cost_breakdowns:
                        await conn.execute("""
                            INSERT INTO face_simulation_details (
                                simulation_id, category, subcategory, amount, formula, details
                            ) VALUES ($1, $2, $3, $4, $5, $6)
                        """,
                        simulation_id,
                        breakdown.category,
                        breakdown.subcategory,
                        breakdown.amount,
                        breakdown.formula,
                        breakdown.details
                        )
            
            logger.info(f"Simulation {simulation_id} sauvegardée dans PostgreSQL")
            
        except Exception as e:
            logger.error(f"Erreur sauvegarde simulation PostgreSQL: {e}")
            raise
    
    async def get_simulation(self, simulation_id: str) -> Optional[Dict[str, Any]]:
        """Récupère une simulation depuis PostgreSQL"""
        try:
            async with self.pg_pool.acquire() as conn:
                # Récupérer la simulation
                sim_row = await conn.fetchrow("""
                    SELECT * FROM face_simulations WHERE id = $1
                """, simulation_id)
                
                if not sim_row:
                    return None
                
                # Récupérer les détails
                details_rows = await conn.fetch("""
                    SELECT * FROM face_simulation_details 
                    WHERE simulation_id = $1 
                    ORDER BY category, subcategory
                """, simulation_id)
                
                return {
                    "simulation": dict(sim_row),
                    "details": [dict(row) for row in details_rows]
                }
                
        except Exception as e:
            logger.error(f"Erreur récupération simulation: {e}")
            return None
    
    async def migrate_sqlite_data(self) -> Dict[str, int]:
        """Migre les données depuis SQLite vers PostgreSQL"""
        if not self.sqlite_path.exists():
            logger.warning(f"Base SQLite non trouvée: {self.sqlite_path}")
            return {"cost_factors": 0, "inputs": 0, "scenarios": 0}
        
        migration_stats = {"cost_factors": 0, "inputs": 0, "scenarios": 0}
        
        try:
            # Connexion SQLite
            sqlite_conn = sqlite3.connect(str(self.sqlite_path))
            sqlite_conn.row_factory = sqlite3.Row
            
            # Migrer les facteurs de coût
            await self._migrate_cost_factors(sqlite_conn, migration_stats)
            
            # Migrer les inputs (sessions)
            await self._migrate_inputs(sqlite_conn, migration_stats)
            
            # Migrer les scénarios
            await self._migrate_scenarios(sqlite_conn, migration_stats)
            
            sqlite_conn.close()
            
            logger.info(f"Migration terminée: {migration_stats}")
            return migration_stats
            
        except Exception as e:
            logger.error(f"Erreur migration SQLite: {e}")
            raise
    
    async def _migrate_cost_factors(self, sqlite_conn, stats):
        """Migre les facteurs de coût"""
        try:
            cursor = sqlite_conn.execute("SELECT * FROM cost_factors")
            factors = cursor.fetchall()
            
            async with self.pg_pool.acquire() as conn:
                for factor in factors:
                    # Vérifier si déjà migré
                    exists = await conn.fetchval("""
                        SELECT EXISTS(
                            SELECT 1 FROM face_cost_factors 
                            WHERE factor_name = $1 AND restaurant_theme IS NOT DISTINCT FROM $2 
                            AND revenue_size IS NOT DISTINCT FROM $3
                        )
                    """, factor['factor_name'], factor['restaurant_theme'], factor['revenue_size'])
                    
                    if not exists:
                        await conn.execute("""
                            INSERT INTO face_cost_factors (
                                factor_name, factor_category, restaurant_theme, revenue_size,
                                multiplier, base_cost, description, is_active, migrated_from_sqlite
                            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, true)
                        """,
                        factor['factor_name'],
                        factor['factor_category'],
                        factor['restaurant_theme'],
                        factor['revenue_size'],
                        factor['multiplier'],
                        factor['base_cost'],
                        factor['description'],
                        bool(factor['is_active'])
                        )
                        stats["cost_factors"] += 1
            
            logger.info(f"Facteurs de coût migrés: {stats['cost_factors']}")
            
        except Exception as e:
            logger.error(f"Erreur migration facteurs: {e}")
    
    async def _migrate_inputs(self, sqlite_conn, stats):
        """Migre les sessions d'inputs comme simulations"""
        try:
            cursor = sqlite_conn.execute("SELECT * FROM inputs")
            inputs = cursor.fetchall()
            
            async with self.pg_pool.acquire() as conn:
                for input_row in inputs:
                    # Créer une simulation à partir de l'input
                    simulation_id = str(uuid.uuid4())
                    
                    await conn.execute("""
                        INSERT INTO face_simulations (
                            id, simulation_name, session_name, restaurant_theme, revenue_size,
                            kitchen_size_sqm, kitchen_workstations, daily_capacity, staff_count,
                            staff_experience_level, training_hours_needed, equipment_age_years,
                            equipment_condition, equipment_value, location_rent_sqm,
                            total_cost, staff_costs, equipment_costs, location_costs, operational_costs,
                            status, created_at
                        ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, $16, $17, $18, $19, $20, $21, $22)
                    """,
                    simulation_id,
                    input_row['session_name'],
                    input_row['session_name'],
                    input_row['restaurant_theme'],
                    input_row['revenue_size'],
                    input_row['kitchen_size_sqm'],
                    input_row.get('kitchen_workstations', 4),
                    input_row['daily_capacity'],
                    input_row['staff_count'],
                    input_row.get('staff_experience_level', 'intermediate'),
                    input_row.get('training_hours_needed', 40),
                    input_row.get('equipment_age_years', 3),
                    input_row['equipment_condition'],
                    input_row['equipment_value'],
                    input_row['location_rent_sqm'],
                    0.0, 0.0, 0.0, 0.0, 0.0,  # Coûts à recalculer
                    'migrated',
                    input_row['created_at']
                    )
                    
                    stats["inputs"] += 1
            
            logger.info(f"Sessions d'inputs migrées: {stats['inputs']}")
            
        except Exception as e:
            logger.error(f"Erreur migration inputs: {e}")
    
    async def _migrate_scenarios(self, sqlite_conn, stats):
        """Migre les scénarios"""
        try:
            cursor = sqlite_conn.execute("SELECT * FROM scenarios")
            scenarios = cursor.fetchall()
            
            async with self.pg_pool.acquire() as conn:
                for scenario in scenarios:
                    # Créer un ID de simulation fictif pour les scénarios orphelins
                    simulation_id = str(uuid.uuid4())
                    
                    await conn.execute("""
                        INSERT INTO face_scenarios (
                            comparison_name, scenario_name, simulation_id, total_cost,
                            migrated_from_sqlite, created_at
                        ) VALUES ($1, $2, $3, $4, true, $5)
                    """,
                    scenario['comparison_name'],
                    scenario['scenario_name'],
                    simulation_id,
                    scenario['total_cost'],
                    scenario['created_at']
                    )
                    
                    stats["scenarios"] += 1
            
            logger.info(f"Scénarios migrés: {stats['scenarios']}")
            
        except Exception as e:
            logger.error(f"Erreur migration scénarios: {e}")
    
    async def get_cost_factor(self, factor_name: str, theme: str = None, revenue_size: str = None) -> Optional[float]:
        """Récupère un facteur de coût depuis PostgreSQL"""
        try:
            async with self.pg_pool.acquire() as conn:
                result = await conn.fetchrow("""
                    SELECT multiplier, base_cost FROM face_cost_factors 
                    WHERE factor_name = $1
                    AND is_active = true
                    AND (restaurant_theme IS NULL OR restaurant_theme = $2)
                    AND (revenue_size IS NULL OR revenue_size = $3)
                    ORDER BY restaurant_theme DESC NULLS LAST, revenue_size DESC NULLS LAST
                    LIMIT 1
                """, factor_name, theme, revenue_size)
                
                if result:
                    return result['base_cost'] if result['base_cost'] > 0 else result['multiplier']
                return None
                
        except Exception as e:
            logger.error(f"Erreur récupération facteur: {e}")
            return None
    
    async def close(self):
        """Ferme les connexions"""
        if self.pg_pool:
            await self.pg_pool.close()
            logger.info("Pool PostgreSQL FACE fermé")

# Instance globale
face_postgres_adapter = FacePostgresAdapter()
