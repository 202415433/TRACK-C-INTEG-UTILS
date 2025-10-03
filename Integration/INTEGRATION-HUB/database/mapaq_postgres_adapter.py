"""
Adaptateur PostgreSQL pour Track B - MAPAQ
Gestion des données géospatiales et prédictions de risque
"""

import asyncio
import asyncpg
import json
import logging
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timedelta
from pathlib import Path

from config import settings
from logging_config import get_logger

logger = get_logger(__name__)

class MapaqPostgresAdapter:
    """Adaptateur PostgreSQL pour les données MAPAQ"""
    
    def __init__(self):
        self.pg_pool = None
        self.is_initialized = False
        
    async def initialize(self):
        """Initialise la connexion PostgreSQL et crée les tables"""
        try:
            # Créer le pool de connexions
            self.pg_pool = await asyncpg.create_pool(
                settings.DATABASE_URL,
                min_size=2,
                max_size=10,
                command_timeout=60
            )
            
            # Créer les tables si elles n'existent pas
            await self._ensure_tables_exist()
            
            self.is_initialized = True
            logger.info("Adaptateur PostgreSQL MAPAQ initialisé")
            
        except Exception as e:
            logger.error(f"Erreur initialisation PostgreSQL MAPAQ: {e}")
            raise
    
    async def _ensure_tables_exist(self):
        """Crée les tables MAPAQ si elles n'existent pas"""
        
        async with self.pg_pool.acquire() as conn:
            # Activer l'extension PostGIS pour les données géospatiales
            await conn.execute("CREATE EXTENSION IF NOT EXISTS postgis;")
            
            # Table des restaurants
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS mapaq_restaurants (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    nom VARCHAR(200) NOT NULL,
                    theme VARCHAR(50) NOT NULL,
                    taille VARCHAR(20) NOT NULL,
                    zone VARCHAR(100) NOT NULL,
                    adresse TEXT NOT NULL,
                    location GEOMETRY(POINT, 4326),
                    latitude DECIMAL(10, 8),
                    longitude DECIMAL(11, 8),
                    nombre_employes INTEGER,
                    chiffre_affaires_annuel DECIMAL(15, 2),
                    derniere_inspection TIMESTAMP,
                    historique_infractions JSONB DEFAULT '[]',
                    metadata JSONB DEFAULT '{}',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    user_id VARCHAR(100)
                );
            """)
            
            # Table des prédictions
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS mapaq_predictions (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    prediction_id VARCHAR(100) UNIQUE NOT NULL,
                    restaurant_id UUID REFERENCES mapaq_restaurants(id),
                    user_id VARCHAR(100) NOT NULL,
                    input_data JSONB NOT NULL,
                    score_risque DECIMAL(5, 4) NOT NULL,
                    categorie_risque VARCHAR(20) NOT NULL,
                    probabilite_infraction DECIMAL(5, 4) NOT NULL,
                    confiance DECIMAL(5, 4) NOT NULL,
                    facteurs_risque JSONB NOT NULL,
                    recommandations JSONB NOT NULL,
                    model_version VARCHAR(50) NOT NULL,
                    processing_time_ms INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata JSONB DEFAULT '{}'
                );
            """)
            
            # Table des analyses en lot
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS mapaq_batch_analyses (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    batch_id VARCHAR(100) UNIQUE NOT NULL,
                    user_id VARCHAR(100) NOT NULL,
                    analysis_type VARCHAR(50) NOT NULL,
                    input_count INTEGER NOT NULL,
                    success_count INTEGER NOT NULL,
                    error_count INTEGER NOT NULL,
                    processing_time_seconds DECIMAL(10, 3),
                    statistics JSONB DEFAULT '{}',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata JSONB DEFAULT '{}'
                );
            """)
            
            # Table des zones géographiques
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS mapaq_geographic_zones (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    zone_name VARCHAR(100) UNIQUE NOT NULL,
                    zone_type VARCHAR(50) NOT NULL,
                    boundary GEOMETRY(POLYGON, 4326),
                    center_point GEOMETRY(POINT, 4326),
                    latitude DECIMAL(10, 8),
                    longitude DECIMAL(11, 8),
                    population INTEGER,
                    restaurant_count INTEGER DEFAULT 0,
                    avg_risk_score DECIMAL(5, 4) DEFAULT 0,
                    metadata JSONB DEFAULT '{}',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            
            # Table de cache des géocodages
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS mapaq_geocoding_cache (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    address_hash VARCHAR(64) UNIQUE NOT NULL,
                    original_address TEXT NOT NULL,
                    normalized_address TEXT,
                    latitude DECIMAL(10, 8),
                    longitude DECIMAL(11, 8),
                    location GEOMETRY(POINT, 4326),
                    geocoding_service VARCHAR(50),
                    confidence_score DECIMAL(5, 4),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_used_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    use_count INTEGER DEFAULT 1
                );
            """)
            
            # Index pour les performances
            await self._create_indexes(conn)
            
            logger.info("Tables MAPAQ créées/vérifiées avec succès")
    
    async def _create_indexes(self, conn):
        """Crée les index pour optimiser les performances"""
        
        indexes = [
            # Index géospatiaux
            "CREATE INDEX IF NOT EXISTS idx_restaurants_location ON mapaq_restaurants USING GIST (location);",
            "CREATE INDEX IF NOT EXISTS idx_zones_boundary ON mapaq_geographic_zones USING GIST (boundary);",
            "CREATE INDEX IF NOT EXISTS idx_zones_center ON mapaq_geographic_zones USING GIST (center_point);",
            "CREATE INDEX IF NOT EXISTS idx_geocoding_location ON mapaq_geocoding_cache USING GIST (location);",
            
            # Index sur les colonnes fréquemment utilisées
            "CREATE INDEX IF NOT EXISTS idx_restaurants_theme ON mapaq_restaurants (theme);",
            "CREATE INDEX IF NOT EXISTS idx_restaurants_zone ON mapaq_restaurants (zone);",
            "CREATE INDEX IF NOT EXISTS idx_restaurants_user_created ON mapaq_restaurants (user_id, created_at DESC);",
            
            "CREATE INDEX IF NOT EXISTS idx_predictions_user_created ON mapaq_predictions (user_id, created_at DESC);",
            "CREATE INDEX IF NOT EXISTS idx_predictions_restaurant ON mapaq_predictions (restaurant_id);",
            "CREATE INDEX IF NOT EXISTS idx_predictions_category ON mapaq_predictions (categorie_risque);",
            "CREATE INDEX IF NOT EXISTS idx_predictions_score ON mapaq_predictions (score_risque DESC);",
            
            "CREATE INDEX IF NOT EXISTS idx_batch_user_created ON mapaq_batch_analyses (user_id, created_at DESC);",
            
            "CREATE INDEX IF NOT EXISTS idx_geocoding_hash ON mapaq_geocoding_cache (address_hash);",
            "CREATE INDEX IF NOT EXISTS idx_geocoding_last_used ON mapaq_geocoding_cache (last_used_at DESC);"
        ]
        
        for index_sql in indexes:
            try:
                await conn.execute(index_sql)
            except Exception as e:
                logger.warning(f"Erreur création index: {e}")
    
    async def save_restaurant(self, restaurant_data: Dict[str, Any]) -> str:
        """Sauvegarde un restaurant en base"""
        
        if not self.is_initialized:
            await self.initialize()
        
        async with self.pg_pool.acquire() as conn:
            # Préparer les données
            location_wkt = None
            if restaurant_data.get('latitude') and restaurant_data.get('longitude'):
                location_wkt = f"POINT({restaurant_data['longitude']} {restaurant_data['latitude']})"
            
            # Insérer le restaurant
            restaurant_id = await conn.fetchval("""
                INSERT INTO mapaq_restaurants (
                    nom, theme, taille, zone, adresse, location, latitude, longitude,
                    nombre_employes, chiffre_affaires_annuel, derniere_inspection,
                    historique_infractions, user_id, metadata
                ) VALUES (
                    $1, $2, $3, $4, $5, ST_GeomFromText($6, 4326), $7, $8,
                    $9, $10, $11, $12, $13, $14
                ) RETURNING id;
            """,
                restaurant_data.get('nom'),
                restaurant_data.get('theme'),
                restaurant_data.get('taille'),
                restaurant_data.get('zone'),
                restaurant_data.get('adresse'),
                location_wkt,
                restaurant_data.get('latitude'),
                restaurant_data.get('longitude'),
                restaurant_data.get('nombre_employes'),
                restaurant_data.get('chiffre_affaires_annuel'),
                restaurant_data.get('derniere_inspection'),
                json.dumps(restaurant_data.get('historique_infractions', [])),
                restaurant_data.get('user_id'),
                json.dumps(restaurant_data.get('metadata', {}))
            )
            
            logger.info(f"Restaurant sauvegardé: {restaurant_id}")
            return str(restaurant_id)
    
    async def save_prediction(self, prediction_data: Dict[str, Any]) -> str:
        """Sauvegarde une prédiction en base"""
        
        if not self.is_initialized:
            await self.initialize()
        
        async with self.pg_pool.acquire() as conn:
            # Récupérer ou créer le restaurant
            restaurant_id = None
            if 'input_data' in prediction_data:
                restaurant_id = await self.save_restaurant({
                    **prediction_data['input_data'],
                    'user_id': prediction_data.get('user_id')
                })
            
            # Sauvegarder la prédiction
            prediction_id = await conn.fetchval("""
                INSERT INTO mapaq_predictions (
                    prediction_id, restaurant_id, user_id, input_data,
                    score_risque, categorie_risque, probabilite_infraction, confiance,
                    facteurs_risque, recommandations, model_version, processing_time_ms, metadata
                ) VALUES (
                    $1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13
                ) RETURNING id;
            """,
                prediction_data.get('prediction_id'),
                restaurant_id,
                prediction_data.get('user_id'),
                json.dumps(prediction_data.get('input_data', {})),
                prediction_data['prediction']['score_risque'],
                prediction_data['prediction']['categorie_risque'],
                prediction_data['prediction']['probabilite_infraction'],
                prediction_data['prediction']['confiance'],
                json.dumps(prediction_data['prediction']['facteurs_risque']),
                json.dumps(prediction_data['prediction']['recommandations']),
                prediction_data['metadata'].get('model_version', '1.0.0'),
                prediction_data['metadata'].get('processing_time_ms', 0),
                json.dumps(prediction_data.get('metadata', {}))
            )
            
            logger.info(f"Prédiction sauvegardée: {prediction_data.get('prediction_id')}")
            return str(prediction_id)
    
    async def get_prediction(self, prediction_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        """Récupère une prédiction par ID"""
        
        if not self.is_initialized:
            await self.initialize()
        
        async with self.pg_pool.acquire() as conn:
            row = await conn.fetchrow("""
                SELECT p.*, r.nom as restaurant_nom, r.adresse as restaurant_adresse
                FROM mapaq_predictions p
                LEFT JOIN mapaq_restaurants r ON p.restaurant_id = r.id
                WHERE p.prediction_id = $1 AND p.user_id = $2;
            """, prediction_id, user_id)
            
            if row:
                return dict(row)
            return None
    
    async def get_user_predictions(self, user_id: str, limit: int = 50, offset: int = 0,
                                 filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Récupère les prédictions d'un utilisateur"""
        
        if not self.is_initialized:
            await self.initialize()
        
        # Construire la requête avec filtres
        where_clauses = ["p.user_id = $1"]
        params = [user_id]
        param_count = 1
        
        if filters:
            if filters.get('categorie_risque'):
                param_count += 1
                where_clauses.append(f"p.categorie_risque = ${param_count}")
                params.append(filters['categorie_risque'])
            
            if filters.get('date_from'):
                param_count += 1
                where_clauses.append(f"p.created_at >= ${param_count}")
                params.append(filters['date_from'])
            
            if filters.get('date_to'):
                param_count += 1
                where_clauses.append(f"p.created_at <= ${param_count}")
                params.append(filters['date_to'])
        
        where_clause = " AND ".join(where_clauses)
        
        async with self.pg_pool.acquire() as conn:
            rows = await conn.fetch(f"""
                SELECT p.*, r.nom as restaurant_nom, r.zone as restaurant_zone
                FROM mapaq_predictions p
                LEFT JOIN mapaq_restaurants r ON p.restaurant_id = r.id
                WHERE {where_clause}
                ORDER BY p.created_at DESC
                LIMIT ${param_count + 1} OFFSET ${param_count + 2};
            """, *params, limit, offset)
            
            return [dict(row) for row in rows]
    
    async def get_dashboard_stats(self, user_id: str, filters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Récupère les statistiques pour le dashboard"""
        
        if not self.is_initialized:
            await self.initialize()
        
        async with self.pg_pool.acquire() as conn:
            # Statistiques générales
            stats = await conn.fetchrow("""
                SELECT 
                    COUNT(DISTINCT r.id) as total_restaurants,
                    COUNT(p.id) as total_predictions,
                    COUNT(CASE WHEN p.created_at >= CURRENT_DATE THEN 1 END) as predictions_today,
                    AVG(p.score_risque) as avg_risk_score
                FROM mapaq_restaurants r
                LEFT JOIN mapaq_predictions p ON r.id = p.restaurant_id
                WHERE r.user_id = $1 OR p.user_id = $1;
            """, user_id)
            
            # Répartition des risques
            risk_distribution = await conn.fetch("""
                SELECT categorie_risque, COUNT(*) as count
                FROM mapaq_predictions
                WHERE user_id = $1
                GROUP BY categorie_risque;
            """, user_id)
            
            # Zones critiques
            zones_critiques = await conn.fetch("""
                SELECT 
                    r.zone,
                    COUNT(*) as count,
                    AVG(p.score_risque) as avg_risk
                FROM mapaq_restaurants r
                JOIN mapaq_predictions p ON r.id = p.restaurant_id
                WHERE p.user_id = $1
                GROUP BY r.zone
                HAVING AVG(p.score_risque) > 0.6
                ORDER BY avg_risk DESC
                LIMIT 10;
            """, user_id)
            
            # Tendances mensuelles
            monthly_trends = await conn.fetch("""
                SELECT 
                    DATE_TRUNC('month', created_at) as month,
                    COUNT(*) as count,
                    AVG(score_risque) as avg_risk
                FROM mapaq_predictions
                WHERE user_id = $1 AND created_at >= CURRENT_DATE - INTERVAL '6 months'
                GROUP BY DATE_TRUNC('month', created_at)
                ORDER BY month;
            """, user_id)
            
            return {
                'summary': dict(stats) if stats else {},
                'risk_distribution': {row['categorie_risque']: row['count'] for row in risk_distribution},
                'zones_critiques': [dict(row) for row in zones_critiques],
                'monthly_trends': [dict(row) for row in monthly_trends]
            }
    
    async def save_geocoding_result(self, address: str, latitude: float, longitude: float,
                                  service: str = "default", confidence: float = 1.0) -> str:
        """Sauvegarde un résultat de géocodage en cache"""
        
        if not self.is_initialized:
            await self.initialize()
        
        import hashlib
        address_hash = hashlib.md5(address.encode()).hexdigest()
        location_wkt = f"POINT({longitude} {latitude})"
        
        async with self.pg_pool.acquire() as conn:
            # Upsert du géocodage
            geocoding_id = await conn.fetchval("""
                INSERT INTO mapaq_geocoding_cache (
                    address_hash, original_address, latitude, longitude, location,
                    geocoding_service, confidence_score
                ) VALUES ($1, $2, $3, $4, ST_GeomFromText($5, 4326), $6, $7)
                ON CONFLICT (address_hash) DO UPDATE SET
                    last_used_at = CURRENT_TIMESTAMP,
                    use_count = mapaq_geocoding_cache.use_count + 1
                RETURNING id;
            """, address_hash, address, latitude, longitude, location_wkt, service, confidence)
            
            return str(geocoding_id)
    
    async def get_cached_geocoding(self, address: str) -> Optional[Dict[str, Any]]:
        """Récupère un géocodage depuis le cache"""
        
        if not self.is_initialized:
            await self.initialize()
        
        import hashlib
        address_hash = hashlib.md5(address.encode()).hexdigest()
        
        async with self.pg_pool.acquire() as conn:
            row = await conn.fetchrow("""
                SELECT latitude, longitude, confidence_score, geocoding_service
                FROM mapaq_geocoding_cache
                WHERE address_hash = $1;
            """, address_hash)
            
            if row:
                # Mettre à jour les statistiques d'utilisation
                await conn.execute("""
                    UPDATE mapaq_geocoding_cache 
                    SET last_used_at = CURRENT_TIMESTAMP, use_count = use_count + 1
                    WHERE address_hash = $1;
                """, address_hash)
                
                return dict(row)
            return None
    
    async def cleanup_old_geocoding_cache(self, days: int = 90) -> int:
        """Nettoie les anciens géocodages non utilisés"""
        
        if not self.is_initialized:
            await self.initialize()
        
        async with self.pg_pool.acquire() as conn:
            deleted_count = await conn.fetchval("""
                DELETE FROM mapaq_geocoding_cache
                WHERE last_used_at < CURRENT_DATE - INTERVAL '%s days'
                AND use_count < 5;
            """, days)
            
            logger.info(f"Nettoyage cache géocodage: {deleted_count} entrées supprimées")
            return deleted_count or 0
    
    async def get_restaurants_in_radius(self, latitude: float, longitude: float, 
                                      radius_km: float = 1.0, limit: int = 50) -> List[Dict[str, Any]]:
        """Récupère les restaurants dans un rayon donné"""
        
        if not self.is_initialized:
            await self.initialize()
        
        async with self.pg_pool.acquire() as conn:
            rows = await conn.fetch("""
                SELECT r.*, 
                       ST_Distance(r.location, ST_GeomFromText($1, 4326)) * 111.32 as distance_km,
                       p.score_risque, p.categorie_risque
                FROM mapaq_restaurants r
                LEFT JOIN LATERAL (
                    SELECT score_risque, categorie_risque 
                    FROM mapaq_predictions 
                    WHERE restaurant_id = r.id 
                    ORDER BY created_at DESC 
                    LIMIT 1
                ) p ON true
                WHERE ST_DWithin(r.location, ST_GeomFromText($1, 4326), $2 / 111.32)
                ORDER BY distance_km
                LIMIT $3;
            """, f"POINT({longitude} {latitude})", radius_km, limit)
            
            return [dict(row) for row in rows]
    
    async def close(self):
        """Ferme les connexions PostgreSQL"""
        if self.pg_pool:
            await self.pg_pool.close()
            logger.info("Connexions PostgreSQL MAPAQ fermées")

# Instance globale
mapaq_postgres_adapter = MapaqPostgresAdapter()
