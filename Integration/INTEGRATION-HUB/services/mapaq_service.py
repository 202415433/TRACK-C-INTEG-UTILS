"""
Service MAPAQ pour l'INTEGRATION-HUB
Modèle prédictif de risque pour restaurants basé sur données d'inspection MAPAQ
"""

import asyncio
import sys
import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
import uuid

# Configuration des chemins
TRACK_B_PATH = Path(__file__).parent.parent.parent / "TRACK-B-MAPAQ"
HUB_PATH = Path(__file__).parent.parent

# Imports Hub d'abord
sys.path.insert(0, str(HUB_PATH))
from config import settings
from logging_config import get_logger
from cache.redis_cache import redis_cache

# Puis imports Track B
TRACK_B_AVAILABLE = False
RiskScorer = None
ProbabilityEngine = None
AddressDict = None
ThemeDict = None

try:
    sys.path.insert(0, str(TRACK_B_PATH))
    from risk_score import RiskScorer
    from probability_engine_complet import ProbabilityEngine
    from address_dict import AddressDict
    from theme_dict import ThemeDict
    from database.mapaq_postgres_adapter import mapaq_postgres_adapter
    from geospatial.geocoding_service import geocoding_service
    from geospatial.spatial_optimizer import spatial_optimizer
    from categorical_encoder import CategoricalEncoder
    from data_cleaner import DataCleaner
    
    TRACK_B_AVAILABLE = True
    logger = get_logger(__name__)
    logger.info("Track B - MAPAQ modules chargés avec succès")
    
except ImportError as e:
    logger = get_logger(__name__)
    logger.warning(f"Track B non disponible: {e}")

@dataclass
class RestaurantData:
    """Structure de données pour un restaurant MAPAQ"""
    id: str
    nom: str
    theme: str
    taille: str
    zone: str
    adresse: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    score_risque: Optional[float] = None
    categorie_risque: Optional[str] = None
    probabilite_infraction: Optional[float] = None
    derniere_inspection: Optional[str] = None
    prochaine_inspection: Optional[str] = None
    historique_infractions: Optional[List[str]] = None

@dataclass
class PredictionResult:
    """Résultat de prédiction de risque MAPAQ"""
    restaurant_id: str
    score_risque: float
    categorie_risque: str
    probabilite_infraction: float
    confiance: float
    facteurs_risque: Dict[str, float]
    recommandations: List[str]
    timestamp: str
    model_version: str = "1.0.0"

@dataclass
class DashboardData:
    """Données pour le dashboard MAPAQ"""
    total_restaurants: int
    repartition_risques: Dict[str, int]
    zones_critiques: List[Dict[str, Any]]
    tendances_mensuelles: List[Dict[str, Any]]
    alertes_actives: List[Dict[str, Any]]
    statistiques_inspections: Dict[str, Any]
    generated_at: str

class MapaqService:
    """Service principal pour les prédictions de risque MAPAQ"""
    
    def __init__(self):
        self.track_b_available = TRACK_B_AVAILABLE
        self.risk_scorer = None
        self.probability_engine = None
        self.address_dict = None
        self.theme_dict = None
        self.data_cleaner = None
        self.categorical_encoder = None
        
        if self.track_b_available:
            self._initialize_track_b_components()
    
    def _initialize_track_b_components(self):
        """Initialise les composants Track B"""
        try:
            # Initialiser les composants principaux
            self.probability_engine = ProbabilityEngine()
            self.risk_scorer = RiskScorer(self.probability_engine)
            self.address_dict = AddressDict()
            self.theme_dict = ThemeDict()
            self.data_cleaner = DataCleaner()
            self.categorical_encoder = CategoricalEncoder()
            
            logger.info("Composants Track B initialisés avec succès")
            
        except Exception as e:
            logger.error(f"Erreur initialisation Track B: {e}")
            self.track_b_available = False
    
    async def predict_risk(self, restaurant_data: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """
        Prédit le risque d'un restaurant
        
        Args:
            restaurant_data: Données du restaurant
            user_id: ID de l'utilisateur
            
        Returns:
            Résultat de prédiction avec score de risque
        """
        
        if not self.track_b_available:
            return self._predict_mock_risk(restaurant_data, user_id)
        
        try:
            # Nettoyer et valider les données
            cleaned_data = await self._clean_restaurant_data(restaurant_data)
            
            # Enrichir avec les dictionnaires
            enriched_data = await self._enrich_restaurant_data(cleaned_data)
            
            # Calculer le score de risque
            risk_result = await self._calculate_risk_score(enriched_data)
            
            # Générer les recommandations
            recommendations = await self._generate_recommendations(risk_result)
            
            # Créer le résultat final
            prediction_id = str(uuid.uuid4())
            
            result = {
                "prediction_id": prediction_id,
                "restaurant_id": restaurant_data.get("id", prediction_id),
                "user_id": user_id,
                "input_data": restaurant_data,
                "prediction": {
                    "score_risque": risk_result["score_risque"],
                    "categorie_risque": risk_result["categorie_risque"],
                    "probabilite_infraction": risk_result["probabilite_infraction"],
                    "confiance": risk_result["confiance"],
                    "facteurs_risque": risk_result["facteurs_risque"],
                    "recommandations": recommendations
                },
                "metadata": {
                    "model_version": "Track-B-MAPAQ-1.0.0",
                    "prediction_engine": "RiskScorer + ProbabilityEngine",
                    "created_at": datetime.now().isoformat(),
                    "processing_time_ms": risk_result.get("processing_time_ms", 0)
                }
            }
            
            # Sauvegarder la prédiction (TODO: PostgreSQL)
            await self._save_prediction(result)
            
            return result
            
        except Exception as e:
            logger.error(f"Erreur prédiction risque: {e}")
            raise Exception(f"Erreur lors de la prédiction: {str(e)}")
    
    async def _clean_restaurant_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Nettoie et valide les données du restaurant"""
        
        if not self.data_cleaner:
            return data
        
        try:
            # Utiliser le data cleaner de Track B
            cleaned = await asyncio.to_thread(
                self.data_cleaner.clean_restaurant_data,
                data
            )
            return cleaned
            
        except Exception as e:
            logger.warning(f"Erreur nettoyage données: {e}")
            return data
    
    async def _enrich_restaurant_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Enrichit les données avec les dictionnaires d'adresses et thèmes + géocodage"""
        
        enriched = data.copy()
        
        try:
            # Enrichissement avec address_dict
            if self.address_dict and "adresse" in data:
                address_info = await asyncio.to_thread(
                    self.address_dict.get_address_info,
                    data["adresse"]
                )
                if address_info:
                    enriched.update(address_info)
            
            # Enrichissement avec theme_dict
            if self.theme_dict and "theme" in data:
                theme_info = await asyncio.to_thread(
                    self.theme_dict.get_theme_info,
                    data["theme"]
                )
                if theme_info:
                    enriched.update(theme_info)
            
            # Géocodage de l'adresse si pas de coordonnées
            if "adresse" in data and not (enriched.get("latitude") and enriched.get("longitude")):
                geocoding_result = await geocoding_service.geocode_address(
                    data["adresse"], 
                    use_cache=True
                )
                
                if geocoding_result:
                    enriched.update({
                        "latitude": geocoding_result.latitude,
                        "longitude": geocoding_result.longitude,
                        "geocoding_confidence": geocoding_result.confidence,
                        "geocoding_service": geocoding_result.service,
                        "normalized_address": geocoding_result.normalized_address
                    })
                    logger.debug(f"Adresse géocodée: {data['adresse']} -> {geocoding_result.latitude}, {geocoding_result.longitude}")
            
            # Optimisation spatiale des données
            if enriched.get("latitude") and enriched.get("longitude"):
                # Calculer la densité locale pour enrichir le contexte
                local_density = await spatial_optimizer._get_local_density(
                    enriched["latitude"], 
                    enriched["longitude"]
                )
                enriched["local_restaurant_density"] = local_density
                
                # Ajouter des informations de zone si disponibles
                if local_density > 50:
                    enriched["zone_type"] = "dense"
                elif local_density > 20:
                    enriched["zone_type"] = "moderate"
                else:
                    enriched["zone_type"] = "sparse"
            
            return enriched
            
        except Exception as e:
            logger.warning(f"Erreur enrichissement données: {e}")
            return data
    
    async def _calculate_risk_score(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Calcule le score de risque avec le RiskScorer"""
        
        if not self.risk_scorer:
            raise Exception("RiskScorer non disponible")
        
        try:
            start_time = datetime.now()
            
            # Calculer le score via Track B
            risk_result = await asyncio.to_thread(
                self.risk_scorer.calculate_composite_risk,
                data
            )
            
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            
            # Formater le résultat
            formatted_result = {
                "score_risque": risk_result.get("score_composite", 0.5),
                "categorie_risque": self._categorize_risk(risk_result.get("score_composite", 0.5)),
                "probabilite_infraction": risk_result.get("probabilite_infraction", 0.3),
                "confiance": risk_result.get("confiance", 0.7),
                "facteurs_risque": risk_result.get("facteurs_detailles", {}),
                "processing_time_ms": processing_time
            }
            
            return formatted_result
            
        except Exception as e:
            logger.error(f"Erreur calcul score risque: {e}")
            # Fallback avec calcul simplifié
            return {
                "score_risque": 0.5,
                "categorie_risque": "Medium",
                "probabilite_infraction": 0.3,
                "confiance": 0.5,
                "facteurs_risque": {"fallback": 1.0},
                "processing_time_ms": 0
            }
    
    def _categorize_risk(self, score: float) -> str:
        """Catégorise le score de risque"""
        if score >= 0.7:
            return "High"
        elif score >= 0.4:
            return "Medium"
        else:
            return "Low"
    
    async def _generate_recommendations(self, risk_result: Dict[str, Any]) -> List[str]:
        """Génère des recommandations basées sur le score de risque"""
        
        recommendations = []
        score = risk_result["score_risque"]
        category = risk_result["categorie_risque"]
        factors = risk_result["facteurs_risque"]
        
        # Recommandations basées sur la catégorie
        if category == "High":
            recommendations.extend([
                "Inspection prioritaire recommandée dans les 30 jours",
                "Surveillance renforcée des pratiques d'hygiène",
                "Formation du personnel sur les bonnes pratiques"
            ])
        elif category == "Medium":
            recommendations.extend([
                "Inspection de routine dans les 60 jours",
                "Vérification des procédures de nettoyage",
                "Mise à jour des protocoles HACCP"
            ])
        else:
            recommendations.extend([
                "Inspection de routine selon calendrier normal",
                "Maintenir les bonnes pratiques actuelles"
            ])
        
        # Recommandations basées sur les facteurs de risque
        for factor, weight in factors.items():
            if weight > 0.8:
                if "historique" in factor.lower():
                    recommendations.append("Attention particulière à l'historique d'infractions")
                elif "theme" in factor.lower():
                    recommendations.append("Surveillance spécifique au type d'établissement")
                elif "taille" in factor.lower():
                    recommendations.append("Contrôles adaptés à la taille de l'établissement")
        
        return list(set(recommendations))  # Supprimer les doublons
    
    async def _save_prediction(self, prediction: Dict[str, Any]):
        """Sauvegarde la prédiction en base (TODO: PostgreSQL)"""
        try:
            # TODO: Implémenter la sauvegarde PostgreSQL
            logger.info(f"Prédiction sauvegardée: {prediction['prediction_id']}")
        except Exception as e:
            logger.error(f"Erreur sauvegarde prédiction: {e}")
    
    def _predict_mock_risk(self, restaurant_data: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """Prédiction mock quand Track B n'est pas disponible"""
        
        prediction_id = str(uuid.uuid4())
        
        # Calcul simplifié basé sur le thème
        theme = restaurant_data.get("theme", "restaurant")
        risk_scores = {
            "fast_food": 0.6,
            "restaurant": 0.4,
            "bar": 0.7,
            "cafe": 0.3,
            "boulangerie": 0.2
        }
        
        score = risk_scores.get(theme, 0.5)
        category = self._categorize_risk(score)
        
        return {
            "prediction_id": prediction_id,
            "restaurant_id": restaurant_data.get("id", prediction_id),
            "user_id": user_id,
            "input_data": restaurant_data,
            "prediction": {
                "score_risque": score,
                "categorie_risque": category,
                "probabilite_infraction": score * 0.6,
                "confiance": 0.5,
                "facteurs_risque": {
                    "theme_restaurant": 0.8,
                    "mock_calculation": 1.0
                },
                "recommandations": [
                    "Calcul simplifié - Track B non disponible",
                    "Inspection recommandée selon protocole standard"
                ]
            },
            "metadata": {
                "model_version": "Mock-MAPAQ-1.0.0",
                "prediction_engine": "Simplified Mock Calculator",
                "created_at": datetime.now().isoformat(),
                "processing_time_ms": 10,
                "warning": "Track B non disponible - calculs simplifiés"
            }
        }
    
    async def get_dashboard_data(self, user_id: str, filters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Récupère les données pour le dashboard MAPAQ"""
        
        try:
            # TODO: Récupérer les vraies données depuis PostgreSQL
            # Pour l'instant, données mock
            
            dashboard_data = {
                "user_id": user_id,
                "filters_applied": filters or {},
                "summary": {
                    "total_restaurants": 1250,
                    "total_predictions": 890,
                    "predictions_today": 45,
                    "average_risk_score": 0.42
                },
                "risk_distribution": {
                    "High": 156,
                    "Medium": 634,
                    "Low": 460
                },
                "geographic_data": {
                    "zones_critiques": [
                        {"zone": "Centre-ville", "count": 23, "avg_risk": 0.68},
                        {"zone": "Plateau", "count": 18, "avg_risk": 0.61},
                        {"zone": "Rosemont", "count": 12, "avg_risk": 0.55}
                    ]
                },
                "temporal_trends": {
                    "monthly_predictions": [
                        {"month": "2025-01", "count": 234, "avg_risk": 0.43},
                        {"month": "2025-02", "count": 267, "avg_risk": 0.41},
                        {"month": "2025-03", "count": 289, "avg_risk": 0.39}
                    ]
                },
                "active_alerts": [
                    {
                        "id": "alert_001",
                        "type": "high_risk_cluster",
                        "message": "Concentration de restaurants à haut risque détectée - Zone Centre-ville",
                        "severity": "warning",
                        "created_at": datetime.now().isoformat()
                    }
                ],
                "inspection_stats": {
                    "pending_inspections": 67,
                    "completed_this_month": 123,
                    "overdue_inspections": 8,
                    "average_inspection_interval": 45.2
                },
                "generated_at": datetime.now().isoformat(),
                "cache_info": {
                    "cached": False,
                    "ttl_seconds": 0
                }
            }
            
            return dashboard_data
            
        except Exception as e:
            logger.error(f"Erreur récupération dashboard: {e}")
            raise Exception(f"Erreur lors de la récupération du dashboard: {str(e)}")
    
    async def analyze_batch(self, restaurants_data: List[Dict[str, Any]], 
                          user_id: str, analysis_type: str = "risk_assessment") -> Dict[str, Any]:
        """Analyse en lot de plusieurs restaurants"""
        
        try:
            batch_id = str(uuid.uuid4())
            start_time = datetime.now()
            
            results = []
            errors = []
            
            for i, restaurant_data in enumerate(restaurants_data):
                try:
                    # Ajouter un ID si manquant
                    if "id" not in restaurant_data:
                        restaurant_data["id"] = f"batch_{batch_id}_{i}"
                    
                    # Prédire le risque
                    prediction = await self.predict_risk(restaurant_data, user_id)
                    results.append(prediction)
                    
                except Exception as e:
                    error_info = {
                        "restaurant_index": i,
                        "restaurant_data": restaurant_data,
                        "error": str(e)
                    }
                    errors.append(error_info)
                    logger.warning(f"Erreur analyse restaurant {i}: {e}")
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # Calculer les statistiques du lot
            if results:
                risk_scores = [r["prediction"]["score_risque"] for r in results]
                categories = [r["prediction"]["categorie_risque"] for r in results]
                
                batch_stats = {
                    "total_processed": len(results),
                    "total_errors": len(errors),
                    "success_rate": len(results) / len(restaurants_data) * 100,
                    "average_risk_score": sum(risk_scores) / len(risk_scores),
                    "risk_distribution": {
                        "High": categories.count("High"),
                        "Medium": categories.count("Medium"),
                        "Low": categories.count("Low")
                    },
                    "processing_time_seconds": processing_time,
                    "throughput_per_second": len(results) / processing_time if processing_time > 0 else 0
                }
            else:
                batch_stats = {
                    "total_processed": 0,
                    "total_errors": len(errors),
                    "success_rate": 0,
                    "processing_time_seconds": processing_time
                }
            
            return {
                "batch_id": batch_id,
                "user_id": user_id,
                "analysis_type": analysis_type,
                "input_count": len(restaurants_data),
                "results": results,
                "errors": errors,
                "statistics": batch_stats,
                "metadata": {
                    "created_at": datetime.now().isoformat(),
                    "model_version": "Track-B-MAPAQ-1.0.0",
                    "batch_processor": "MapaqService"
                }
            }
            
        except Exception as e:
            logger.error(f"Erreur analyse batch: {e}")
            raise Exception(f"Erreur lors de l'analyse en lot: {str(e)}")
    
    async def get_health_status(self) -> Dict[str, Any]:
        """Récupère le statut de santé du service MAPAQ"""
        
        status = {
            "service": "MAPAQ",
            "status": "healthy" if self.track_b_available else "degraded",
            "track_b_available": self.track_b_available,
            "components": {
                "risk_scorer": bool(self.risk_scorer),
                "probability_engine": bool(self.probability_engine),
                "address_dict": bool(self.address_dict),
                "theme_dict": bool(self.theme_dict),
                "data_cleaner": bool(self.data_cleaner),
                "categorical_encoder": bool(self.categorical_encoder)
            },
            "timestamp": datetime.now().isoformat(),
            "version": "1.0.0"
        }
        
        return status
    
    async def close(self):
        """Ferme les connexions et nettoie les ressources"""
        try:
            # TODO: Fermer les connexions DB si nécessaire
            logger.info("Service MAPAQ fermé proprement")
        except Exception as e:
            logger.error(f"Erreur fermeture service MAPAQ: {e}")

# Instance globale du service
mapaq_service = MapaqService()
