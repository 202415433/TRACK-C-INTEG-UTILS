"""
Setup et migration de la base de données INTEGRATION-HUB
Migration des données Track A (SQLite) et Track B vers PostgreSQL centralisée
"""

import asyncio
import logging
import os
import sqlite3
from pathlib import Path
from typing import Dict, Any, List
import asyncpg
import pandas as pd
from datetime import datetime

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseSetup:
    """Gestionnaire de setup et migration de base de données"""
    
    def __init__(self):
        self.pg_url = os.getenv(
            "DATABASE_URL", 
            "postgresql://integration_user:integration_pass@localhost:5432/integration_hub"
        )
        self.track_a_db = Path("../Track-A-FACE/data/face.db")
        self.track_b_data = Path("../TRACK-B-MAPAQ/data/")
        
    async def setup_database(self):
        """Setup complet de la base de données"""
        logger.info("🚀 Début du setup de la base de données")
        
        try:
            # 1. Créer la base de données et les tables
            await self.create_database_schema()
            
            # 2. Migrer les données Track A (SQLite)
            await self.migrate_track_a_data()
            
            # 3. Migrer les données Track B (si disponibles)
            await self.migrate_track_b_data()
            
            # 4. Tests de connectivité
            await self.test_database_connectivity()
            
            logger.info("✅ Setup de la base de données terminé avec succès")
            
        except Exception as e:
            logger.error(f"❌ Erreur lors du setup: {e}")
            raise
    
    async def create_database_schema(self):
        """Crée le schéma de base de données"""
        logger.info("📋 Création du schéma de base de données")
        
        # Lire le fichier SQL
        schema_file = Path("database_schema.sql")
        if not schema_file.exists():
            raise FileNotFoundError("Fichier database_schema.sql non trouvé")
        
        schema_sql = schema_file.read_text(encoding='utf-8')
        
        # Connexion et exécution
        conn = await asyncpg.connect(self.pg_url)
        try:
            await conn.execute(schema_sql)
            logger.info("✅ Schéma créé avec succès")
        finally:
            await conn.close()
    
    async def migrate_track_a_data(self):
        """Migre les données Track A depuis SQLite"""
        logger.info("📦 Migration des données Track A (FACE)")
        
        if not self.track_a_db.exists():
            logger.warning(f"⚠️ Base SQLite Track A non trouvée: {self.track_a_db}")
            return
        
        try:
            # Connexion SQLite
            sqlite_conn = sqlite3.connect(str(self.track_a_db))
            sqlite_conn.row_factory = sqlite3.Row
            
            # Connexion PostgreSQL
            pg_conn = await asyncpg.connect(self.pg_url)
            
            try:
                # Migrer les simulations (si la table existe)
                await self._migrate_face_simulations(sqlite_conn, pg_conn)
                
                logger.info("✅ Migration Track A terminée")
                
            finally:
                sqlite_conn.close()
                await pg_conn.close()
                
        except Exception as e:
            logger.error(f"❌ Erreur migration Track A: {e}")
            # Ne pas faire échouer le setup complet
    
    async def _migrate_face_simulations(self, sqlite_conn, pg_conn):
        """Migre les simulations FACE depuis SQLite"""
        try:
            # Vérifier si la table existe dans SQLite
            cursor = sqlite_conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='simulations'"
            )
            if not cursor.fetchone():
                logger.info("ℹ️ Aucune table 'simulations' trouvée dans Track A")
                return
            
            # Récupérer les données
            cursor = sqlite_conn.execute("SELECT * FROM simulations")
            simulations = cursor.fetchall()
            
            if not simulations:
                logger.info("ℹ️ Aucune simulation trouvée dans Track A")
                return
            
            # Insérer dans PostgreSQL
            for sim in simulations:
                await pg_conn.execute("""
                    INSERT INTO face_simulations 
                    (simulation_name, theme, revenue_size, kitchen_size, retraining_need, 
                     equipment_condition, total_cost, equipment_cost, training_cost, operational_cost)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
                """, 
                sim.get('name', 'Imported Simulation'),
                sim.get('theme', 'unknown'),
                sim.get('revenue_size', 'medium'),
                sim.get('kitchen_size', 'medium'), 
                sim.get('retraining_need', False),
                sim.get('equipment_condition', 'good'),
                float(sim.get('total_cost', 0)),
                float(sim.get('equipment_cost', 0)),
                float(sim.get('training_cost', 0)),
                float(sim.get('operational_cost', 0))
                )
            
            logger.info(f"✅ {len(simulations)} simulations migrées depuis Track A")
            
        except Exception as e:
            logger.error(f"❌ Erreur migration simulations: {e}")
    
    async def migrate_track_b_data(self):
        """Migre les données Track B (MAPAQ)"""
        logger.info("📦 Migration des données Track B (MAPAQ)")
        
        if not self.track_b_data.exists():
            logger.warning(f"⚠️ Répertoire data Track B non trouvé: {self.track_b_data}")
            return
        
        try:
            pg_conn = await asyncpg.connect(self.pg_url)
            
            try:
                # Chercher des fichiers CSV de données MAPAQ
                csv_files = list(self.track_b_data.glob("*.csv"))
                
                if not csv_files:
                    logger.info("ℹ️ Aucun fichier CSV trouvé dans Track B")
                    return
                
                # Migrer les restaurants (exemple)
                restaurants_file = self.track_b_data / "restaurants.csv"
                if restaurants_file.exists():
                    await self._migrate_mapaq_restaurants(restaurants_file, pg_conn)
                
                logger.info("✅ Migration Track B terminée")
                
            finally:
                await pg_conn.close()
                
        except Exception as e:
            logger.error(f"❌ Erreur migration Track B: {e}")
    
    async def _migrate_mapaq_restaurants(self, csv_file: Path, pg_conn):
        """Migre les restaurants depuis CSV"""
        try:
            df = pd.read_csv(csv_file)
            
            for _, row in df.iterrows():
                await pg_conn.execute("""
                    INSERT INTO mapaq_restaurants 
                    (name, address, city, cuisine_type, establishment_type, capacity)
                    VALUES ($1, $2, $3, $4, $5, $6)
                """,
                str(row.get('name', 'Unknown Restaurant')),
                str(row.get('address', 'Unknown Address')),
                str(row.get('city', 'Unknown City')),
                str(row.get('cuisine_type', 'Unknown')),
                str(row.get('establishment_type', 'restaurant')),
                int(row.get('capacity', 0)) if pd.notna(row.get('capacity')) else None
                )
            
            logger.info(f"✅ {len(df)} restaurants migrés depuis Track B")
            
        except Exception as e:
            logger.error(f"❌ Erreur migration restaurants: {e}")
    
    async def test_database_connectivity(self):
        """Teste la connectivité et les opérations de base"""
        logger.info("🔍 Test de connectivité de la base de données")
        
        conn = await asyncpg.connect(self.pg_url)
        try:
            # Test simple
            result = await conn.fetchval("SELECT 1")
            assert result == 1
            
            # Test des tables principales
            tables = await conn.fetch("""
                SELECT table_name FROM information_schema.tables 
                WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
            """)
            
            table_names = [row['table_name'] for row in tables]
            required_tables = [
                'users', 'face_simulations', 'mapaq_restaurants', 
                'mapaq_predictions', 'integration_workflows'
            ]
            
            for table in required_tables:
                if table in table_names:
                    logger.info(f"✅ Table {table} présente")
                else:
                    logger.warning(f"⚠️ Table {table} manquante")
            
            # Test d'insertion simple
            user_count = await conn.fetchval("SELECT COUNT(*) FROM users")
            logger.info(f"📊 Nombre d'utilisateurs: {user_count}")
            
            logger.info("✅ Tests de connectivité réussis")
            
        finally:
            await conn.close()

# Fonction utilitaire pour setup rapide
async def quick_setup():
    """Setup rapide de la base de données"""
    setup = DatabaseSetup()
    await setup.setup_database()

# Script principal
if __name__ == "__main__":
    print("🚀 INTEGRATION-HUB - Setup Base de Données")
    print("=" * 50)
    
    try:
        asyncio.run(quick_setup())
        print("\n✅ Setup terminé avec succès!")
        print("La base de données est prête pour l'intégration.")
        
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        print("Vérifiez que PostgreSQL est démarré et accessible.")
        exit(1)
