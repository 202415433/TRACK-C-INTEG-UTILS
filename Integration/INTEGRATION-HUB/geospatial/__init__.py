"""
Package geospatial pour Track B - MAPAQ
Services de géocodage et optimisations spatiales
"""

from .geocoding_service import geocoding_service, GeocodingResult
from .spatial_optimizer import spatial_optimizer

__all__ = ['geocoding_service', 'GeocodingResult', 'spatial_optimizer']
