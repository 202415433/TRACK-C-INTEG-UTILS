-- ===========================================
-- INTEGRATION-HUB - Schéma de Base de Données Unifié
-- Intégration Track A (FACE) + Track B (MAPAQ) + Track C (Integration)
-- ===========================================

-- Extensions PostgreSQL
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ===========================================
-- TABLES COMMUNES
-- ===========================================

-- Table des utilisateurs et sessions
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT true,
    is_admin BOOLEAN DEFAULT false,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Table des sessions
CREATE TABLE user_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    token_hash VARCHAR(255) NOT NULL,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ===========================================
-- TRACK A - FACE (Financial Analysis)
-- ===========================================

-- Migration des données SQLite Track A vers PostgreSQL

-- Table des thèmes de restaurants
CREATE TABLE face_themes (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    base_cost_multiplier DECIMAL(5,2) DEFAULT 1.0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Table des facteurs de coût
CREATE TABLE face_cost_factors (
    id SERIAL PRIMARY KEY,
    factor_name VARCHAR(100) NOT NULL,
    factor_type VARCHAR(50) NOT NULL, -- 'equipment', 'training', 'operational'
    base_value DECIMAL(10,2) NOT NULL,
    multiplier_small DECIMAL(5,2) DEFAULT 1.0,
    multiplier_medium DECIMAL(5,2) DEFAULT 1.2,
    multiplier_large DECIMAL(5,2) DEFAULT 1.5,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Table des simulations financières
CREATE TABLE face_simulations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id),
    simulation_name VARCHAR(255),
    theme VARCHAR(100) NOT NULL,
    revenue_size VARCHAR(50) NOT NULL,
    kitchen_size VARCHAR(50) NOT NULL,
    retraining_need BOOLEAN DEFAULT false,
    equipment_condition VARCHAR(50) DEFAULT 'good',
    location_type VARCHAR(50) DEFAULT 'standard',
    
    -- Résultats calculés
    total_cost DECIMAL(12,2) NOT NULL,
    equipment_cost DECIMAL(12,2) NOT NULL,
    training_cost DECIMAL(12,2) NOT NULL,
    operational_cost DECIMAL(12,2) NOT NULL,
    
    -- Métadonnées
    calculation_version VARCHAR(20) DEFAULT '1.0',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Table des détails de calcul (breakdown)
CREATE TABLE face_simulation_details (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    simulation_id UUID REFERENCES face_simulations(id) ON DELETE CASCADE,
    cost_category VARCHAR(100) NOT NULL,
    cost_item VARCHAR(100) NOT NULL,
    base_cost DECIMAL(10,2) NOT NULL,
    multiplier DECIMAL(5,2) NOT NULL,
    final_cost DECIMAL(10,2) NOT NULL,
    notes TEXT
);

-- ===========================================
-- TRACK B - MAPAQ (Risk Prediction)
-- ===========================================

-- Table des restaurants
CREATE TABLE mapaq_restaurants (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    address TEXT NOT NULL,
    city VARCHAR(100) NOT NULL,
    postal_code VARCHAR(20),
    latitude DECIMAL(10,8),
    longitude DECIMAL(11,8),
    cuisine_type VARCHAR(100),
    establishment_type VARCHAR(100) NOT NULL,
    capacity INTEGER,
    opening_year INTEGER,
    
    -- Statut actuel
    current_risk_score DECIMAL(5,4), -- 0.0000 à 1.0000
    current_risk_category VARCHAR(20), -- 'Low', 'Medium', 'High'
    last_prediction_date TIMESTAMP WITH TIME ZONE,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Index géospatial pour les restaurants
CREATE INDEX idx_mapaq_restaurants_location ON mapaq_restaurants USING btree (latitude, longitude);
CREATE INDEX idx_mapaq_restaurants_city ON mapaq_restaurants (city);
CREATE INDEX idx_mapaq_restaurants_risk ON mapaq_restaurants (current_risk_category);

-- Table des inspections historiques
CREATE TABLE mapaq_inspections (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    restaurant_id UUID REFERENCES mapaq_restaurants(id) ON DELETE CASCADE,
    inspection_date DATE NOT NULL,
    inspector_id VARCHAR(50),
    inspection_type VARCHAR(100),
    overall_score DECIMAL(5,2),
    violations_count INTEGER DEFAULT 0,
    follow_up_required BOOLEAN DEFAULT false,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Table des violations d'inspection
CREATE TABLE mapaq_violations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    inspection_id UUID REFERENCES mapaq_inspections(id) ON DELETE CASCADE,
    violation_code VARCHAR(50) NOT NULL,
    violation_description TEXT NOT NULL,
    severity VARCHAR(20) NOT NULL, -- 'Minor', 'Major', 'Critical'
    corrected_on_site BOOLEAN DEFAULT false,
    fine_amount DECIMAL(8,2) DEFAULT 0
);

-- Table des prédictions de risque
CREATE TABLE mapaq_predictions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    restaurant_id UUID REFERENCES mapaq_restaurants(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id),
    
    -- Paramètres de prédiction
    prediction_horizon_days INTEGER NOT NULL,
    model_version VARCHAR(20) NOT NULL,
    
    -- Résultats
    risk_score DECIMAL(5,4) NOT NULL, -- 0.0000 à 1.0000
    risk_category VARCHAR(20) NOT NULL,
    confidence DECIMAL(5,4) NOT NULL,
    probability_violation DECIMAL(5,4) NOT NULL,
    
    -- Facteurs de risque (JSON)
    risk_factors JSONB,
    recommendations JSONB,
    model_explanations JSONB,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ===========================================
-- TRACK C - INTEGRATION
-- ===========================================

-- Table des workflows d'intégration
CREATE TABLE integration_workflows (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id),
    workflow_name VARCHAR(255),
    workflow_type VARCHAR(100) NOT NULL, -- 'face_only', 'mapaq_only', 'combined'
    
    -- Références aux résultats
    face_simulation_id UUID REFERENCES face_simulations(id),
    mapaq_prediction_id UUID REFERENCES mapaq_predictions(id),
    
    -- Résultats combinés
    combined_insights JSONB,
    overall_risk_assessment VARCHAR(50),
    financial_risk_correlation DECIMAL(5,4),
    
    -- Statut
    status VARCHAR(50) DEFAULT 'completed', -- 'processing', 'completed', 'failed'
    execution_time_ms INTEGER,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Table des tâches batch
CREATE TABLE integration_batch_tasks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id),
    task_type VARCHAR(100) NOT NULL,
    parameters JSONB NOT NULL,
    
    -- Statut et progression
    status VARCHAR(50) DEFAULT 'pending', -- 'pending', 'processing', 'completed', 'failed'
    progress_percent INTEGER DEFAULT 0,
    items_total INTEGER DEFAULT 0,
    items_processed INTEGER DEFAULT 0,
    
    -- Résultats
    results JSONB,
    error_message TEXT,
    
    -- Timing
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ===========================================
-- TABLES DE MONITORING ET LOGS
-- ===========================================

-- Table des métriques système
CREATE TABLE system_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    metric_type VARCHAR(100) NOT NULL,
    metric_name VARCHAR(100) NOT NULL,
    metric_value DECIMAL(15,6) NOT NULL,
    unit VARCHAR(20),
    tags JSONB,
    recorded_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Index pour les métriques (performance)
CREATE INDEX idx_system_metrics_type_time ON system_metrics (metric_type, recorded_at);
CREATE INDEX idx_system_metrics_name_time ON system_metrics (metric_name, recorded_at);

-- Table des logs d'audit
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id),
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(100) NOT NULL,
    resource_id VARCHAR(255),
    details JSONB,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ===========================================
-- DONNÉES DE RÉFÉRENCE
-- ===========================================

-- Insertion des thèmes de base pour FACE
INSERT INTO face_themes (name, description, base_cost_multiplier) VALUES
('fast_food', 'Restauration rapide', 0.8),
('casual_dining', 'Restaurant décontracté', 1.0),
('fine_dining', 'Restaurant gastronomique', 1.5),
('cafe_bistro', 'Café/Bistro', 0.9),
('food_truck', 'Camion de nourriture', 0.6);

-- Insertion des facteurs de coût de base
INSERT INTO face_cost_factors (factor_name, factor_type, base_value, multiplier_small, multiplier_medium, multiplier_large) VALUES
('Kitchen Equipment', 'equipment', 15000.00, 0.8, 1.0, 1.4),
('POS System', 'equipment', 3000.00, 1.0, 1.0, 1.2),
('Staff Training', 'training', 2000.00, 0.8, 1.0, 1.3),
('Food Safety Certification', 'training', 500.00, 1.0, 1.0, 1.0),
('Monthly Utilities', 'operational', 1500.00, 0.7, 1.0, 1.5),
('Insurance', 'operational', 800.00, 0.9, 1.0, 1.2);

-- Création d'un utilisateur admin par défaut
INSERT INTO users (username, email, password_hash, is_admin) VALUES
('admin', 'admin@integration-hub.local', crypt('admin123', gen_salt('bf')), true);

-- ===========================================
-- VUES ET FONCTIONS UTILITAIRES
-- ===========================================

-- Vue combinée pour les analyses complètes
CREATE VIEW combined_analysis AS
SELECT 
    w.id as workflow_id,
    w.workflow_name,
    w.created_at,
    r.name as restaurant_name,
    r.city,
    r.cuisine_type,
    fs.total_cost,
    mp.risk_score,
    mp.risk_category,
    w.overall_risk_assessment,
    w.financial_risk_correlation
FROM integration_workflows w
LEFT JOIN face_simulations fs ON w.face_simulation_id = fs.id
LEFT JOIN mapaq_predictions mp ON w.mapaq_prediction_id = mp.id
LEFT JOIN mapaq_restaurants r ON mp.restaurant_id = r.id;

-- Fonction pour nettoyer les anciennes métriques
CREATE OR REPLACE FUNCTION cleanup_old_metrics(days_to_keep INTEGER DEFAULT 30)
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER;
BEGIN
    DELETE FROM system_metrics 
    WHERE recorded_at < CURRENT_TIMESTAMP - INTERVAL '1 day' * days_to_keep;
    
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;

-- ===========================================
-- INDEXES POUR PERFORMANCE
-- ===========================================

-- Indexes pour les simulations FACE
CREATE INDEX idx_face_simulations_user ON face_simulations (user_id);
CREATE INDEX idx_face_simulations_created ON face_simulations (created_at);
CREATE INDEX idx_face_simulations_theme ON face_simulations (theme);

-- Indexes pour les prédictions MAPAQ
CREATE INDEX idx_mapaq_predictions_restaurant ON mapaq_predictions (restaurant_id);
CREATE INDEX idx_mapaq_predictions_created ON mapaq_predictions (created_at);
CREATE INDEX idx_mapaq_predictions_risk ON mapaq_predictions (risk_category);

-- Indexes pour l'intégration
CREATE INDEX idx_integration_workflows_user ON integration_workflows (user_id);
CREATE INDEX idx_integration_workflows_type ON integration_workflows (workflow_type);
CREATE INDEX idx_integration_workflows_created ON integration_workflows (created_at);
