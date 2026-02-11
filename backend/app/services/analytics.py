from typing import Dict, List
import numpy as np


class Analytics:
    """Calculate and aggregate analytics for the build"""
    
    @staticmethod
    def compute_build_analytics(
        mesh_volume: float,
        mesh_surface_area: float,
        bounding_box: dict,
        layers: List[Dict]
    ) -> dict:
        """
        Compute comprehensive analytics for the build
        
        Args:
            mesh_volume: Total volume from mesh (mm³)
            mesh_surface_area: Total surface area from mesh (mm²)
            bounding_box: Bounding box dimensions
            layers: List of layer data dictionaries
            
        Returns:
            Analytics dictionary
        """
        if not layers:
            return {}
        
        # Extract exposure areas
        exposure_areas = [layer['exposure_area'] for layer in layers]
        
        # Calculate statistics
        total_layers = len(layers)
        build_height = layers[-1]['z_height'] - layers[0]['z_height']
        max_exposure = max(exposure_areas)
        min_exposure = min(exposure_areas)
        avg_exposure = np.mean(exposure_areas)
        
        # Find layer with max exposure
        max_layer_idx = exposure_areas.index(max_exposure)
        
        return {
            'total_volume': float(mesh_volume),
            'total_surface_area': float(mesh_surface_area),
            'bounding_box': bounding_box,
            'total_layers': total_layers,
            'build_height': float(build_height),
            'max_exposure_area': float(max_exposure),
            'min_exposure_area': float(min_exposure),
            'avg_exposure_area': float(avg_exposure),
            'max_exposure_layer': max_layer_idx,
            'exposure_statistics': {
                'median': float(np.median(exposure_areas)),
                'std_dev': float(np.std(exposure_areas)),
                'total_exposure': float(np.sum(exposure_areas))
            }
        }
    
    @staticmethod
    def get_exposure_progression(layers: List[Dict]) -> List[Dict]:
        """
        Get exposure area progression data for charting
        
        Args:
            layers: List of layer dictionaries
            
        Returns:
            List of data points for exposure chart
        """
        return [
            {
                'layer': layer['layer_number'],
                'z_height': float(layer['z_height']),
                'exposure_area': float(layer['exposure_area']),
                'contours': layer.get('contour_count', 0)
            }
            for layer in layers
        ]
