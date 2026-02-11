import numpy as np
import trimesh
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from typing import List, Tuple, Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Slicer:
    """Slice a 3D mesh into 2D layers at specified heights"""
    
    def __init__(self, mesh: trimesh.Trimesh):
        self.mesh = mesh
        self.layers = []
        
    def slice(self, layer_thickness: float) -> List[Dict]:
        """
        Slice the mesh into layers of specified thickness
        
        Args:
            layer_thickness: Thickness of each layer in mm
            
        Returns:
            List of layer dictionaries containing geometry and metadata
        """
        # Get mesh bounds
        bounds = self.mesh.bounds
        z_min = bounds[0][2]
        z_max = bounds[1][2]
        
        # Generate z-heights for slicing planes
        z_heights = np.arange(z_min, z_max + layer_thickness, layer_thickness)
        
        logger.info(f"Slicing from Z={z_min:.3f} to Z={z_max:.3f} with {len(z_heights)} layers")
        
        self.layers = []
        
        for i, z in enumerate(z_heights):
            layer_data = self._slice_at_height(z, i)
            if layer_data:
                self.layers.append(layer_data)
        
        logger.info(f"Successfully sliced into {len(self.layers)} layers")
        return self.layers
    
    def _slice_at_height(self, z_height: float, layer_number: int) -> Dict:
        """
        Create a cross-section at a specific Z height
        
        Args:
            z_height: Z coordinate for the slicing plane
            layer_number: Index of this layer
            
        Returns:
            Dictionary with layer data or None if no intersection
        """
        # Define the slicing plane (normal pointing up in Z)
        plane_origin = [0, 0, z_height]
        plane_normal = [0, 0, 1]
        
        try:
            # Get the intersection of mesh with plane
            slice_2d = self.mesh.section(
                plane_origin=plane_origin,
                plane_normal=plane_normal
            )
            
            if slice_2d is None:
                return None
            
            # IMPORTANT: trimesh.section() returns a Path3D with 3D coordinates
            # We need to extract the X,Y coordinates BEFORE to_planar() 
            # because to_planar() converts to a local 2D coordinate system
            
            # Get the 3D vertices from the section
            vertices_3d = slice_2d.vertices
            
            if vertices_3d is None or len(vertices_3d) == 0:
                return None
            
            # Extract X,Y coordinates  (preserve bed-centered coordinates)
            vertices_2d = vertices_3d[:, :2]  # Take only X and Y columns
            
            # Now convert to planar to get the topology/entities
            path_2d_local, transform = slice_2d.to_planar()
            
            if path_2d_local is None or len(path_2d_local.vertices) == 0:
                return None
            
            # Extract polygons using the ORIGINAL 3D coordinates (X,Y only)
            # Pass both the topology and the correctly positioned vertices
            polygons = self._extract_polygons_with_coords(path_2d_local, vertices_2d)
            
            if not polygons:
                return None
            
            # Calculate total exposure area
            total_area = sum(poly.area for poly in polygons)
            
            # Store polygon coordinates for later rendering
            polygon_coords = []
            for poly in polygons:
                if isinstance(poly, Polygon):
                    coords = list(poly.exterior.coords)
                    polygon_coords.append(coords)
            
            return {
                'layer_number': layer_number,
                'z_height': float(z_height),
                'polygons': polygons,
                'polygon_coords': polygon_coords,
                'exposure_area': float(total_area),
                'contour_count': len(polygons)
            }
            
        except Exception as e:
            logger.warning(f"Failed to slice at Z={z_height:.3f}: {str(e)}")
            return None
    
    def _extract_polygons_with_coords(self, path_2d, vertices_2d: np.ndarray) -> List[Polygon]:
        """
        Extract shapely polygons using provided 2D coordinates
        
        This preserves the original bed-centered coordinate system
        instead of using the local coordinates from to_planar()
        
        Args:
            path_2d: trimesh.path.Path2D object (for topology only)
            vertices_2d: numpy array of (x, y) coordinates in bed space
            
        Returns:
            List of shapely Polygon objects with correct bed coordinates
        """
        polygons = []
        
        try:
            # Get discrete paths from entities
            for entity in path_2d.entities:
                # Get the point indices for this entity
                if hasattr(entity, 'points'):
                    point_indices = entity.points
                    
                    # Get the actual coordinates using our preserved 2D vertices
                    points = vertices_2d[point_indices]
                    
                    # Create polygon if we have enough points
                    if len(points) >= 3:
                        try:
                            poly = Polygon(points)
                            if poly.is_valid and poly.area > 1e-6:  # Filter tiny polygons
                                polygons.append(poly)
                        except Exception as e:
                            logger.debug(f"Invalid polygon: {str(e)}")
                            continue
            
            # If we didn't get polygons from entities, try vertices directly
            if not polygons and len(vertices_2d) >= 3:
                try:
                    poly = Polygon(vertices_2d)
                    if poly.is_valid and poly.area > 1e-6:
                        polygons.append(poly)
                except:
                    pass
            
        except Exception as e:
            logger.warning(f"Error extracting polygons with coords: {str(e)}")
        
        return polygons
    
    def _extract_polygons(self, path_2d) -> List[Polygon]:
        """
        Extract shapely polygons from a trimesh Path2D object
        
        Args:
            path_2d: trimesh.path.Path2D object
            
        Returns:
            List of shapely Polygon objects
        """
        polygons = []
        
        try:
            # Get discrete paths
            for entity in path_2d.entities:
                # Get the points for this entity
                if hasattr(entity, 'points'):
                    points = path_2d.vertices[entity.points]
                    
                    # Create polygon if we have enough points
                    if len(points) >= 3:
                        try:
                            poly = Polygon(points)
                            if poly.is_valid and poly.area > 1e-6:  # Filter tiny polygons
                                polygons.append(poly)
                        except Exception as e:
                            logger.debug(f"Invalid polygon: {str(e)}")
                            continue
            
            # If we didn't get polygons from entities, try vertices directly
            if not polygons and hasattr(path_2d, 'vertices'):
                vertices = path_2d.vertices
                if len(vertices) >= 3:
                    try:
                        poly = Polygon(vertices)
                        if poly.is_valid and poly.area > 1e-6:
                            polygons.append(poly)
                    except:
                        pass
            
        except Exception as e:
            logger.warning(f"Error extracting polygons: {str(e)}")
        
        return polygons
    
    def get_layers(self) -> List[Dict]:
        """Return the sliced layers"""
        return self.layers
    
    def get_analytics(self) -> Dict:
        """
        Calculate analytics across all layers
        
        Returns:
            Dictionary with analytics data
        """
        if not self.layers:
            return {}
        
        exposure_areas = [layer['exposure_area'] for layer in self.layers]
        
        return {
            'total_layers': len(self.layers),
            'build_height': float(self.layers[-1]['z_height'] - self.layers[0]['z_height']),
            'max_exposure_area': float(max(exposure_areas)),
            'min_exposure_area': float(min(exposure_areas)),
            'avg_exposure_area': float(np.mean(exposure_areas)),
            'exposure_progression': [
                {
                    'layer': layer['layer_number'],
                    'z_height': layer['z_height'],
                    'area': layer['exposure_area']
                }
                for layer in self.layers
            ]
        }
