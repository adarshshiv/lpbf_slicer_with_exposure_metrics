import trimesh
import numpy as np
from pathlib import Path


class STLProcessor:
    """Process and prepare STL files for slicing"""
    
    BED_SIZE_X = 400.0  # mm
    BED_SIZE_Y = 400.0  # mm
    BED_SIZE_Z = 400.0  # mm
    
    def __init__(self):
        self.mesh = None
        self.original_bounds = None
        
    def load_stl(self, file_path: str) -> dict:
        """
        Load and validate STL file
        
        Returns:
            dict: Model information including bounds, volume, etc.
        """
        try:
            self.mesh = trimesh.load(file_path)
            
            # Ensure it's a valid mesh
            if not isinstance(self.mesh, trimesh.Trimesh):
                raise ValueError("Invalid STL file - not a valid mesh")
            
            # Check if mesh is watertight
            is_watertight = self.mesh.is_watertight
            
            # Store original bounds
            self.original_bounds = self.mesh.bounds
            
            # Get model info
            model_info = {
                'vertices': len(self.mesh.vertices),
                'faces': len(self.mesh.faces),
                'volume': float(self.mesh.volume),
                'surface_area': float(self.mesh.area),
                'is_watertight': bool(is_watertight),  # Convert to Python bool
                'bounds': {
                    'min': self.original_bounds[0].tolist(),
                    'max': self.original_bounds[1].tolist()
                },
                'dimensions': {
                    'x': float(self.original_bounds[1][0] - self.original_bounds[0][0]),
                    'y': float(self.original_bounds[1][1] - self.original_bounds[0][1]),
                    'z': float(self.original_bounds[1][2] - self.original_bounds[0][2])
                }
            }
            
            return model_info
            
        except Exception as e:
            raise ValueError(f"Failed to load STL file: {str(e)}")
    
    def center_on_bed(self):
        """
        Center the model on the build platform (400x400mm bed)
        and position at Z=0
        """
        if self.mesh is None:
            raise ValueError("No mesh loaded")
        
        # Get current bounds
        bounds = self.mesh.bounds
        z_min = bounds[0][2]  # Current bottom of model
        z_max = bounds[1][2]  # Current top of model
        z_height = z_max - z_min  # Model height
        
        # Calculate current center
        current_center = (bounds[0] + bounds[1]) / 2
        
        # Calculate target center position
        # - X, Y: Center of bed (200, 200)
        # - Z: Half the model height (so bottom is at 0)
        target_center = np.array([
            self.BED_SIZE_X / 2,  # 200mm (center of 400mm bed)
            self.BED_SIZE_Y / 2,  # 200mm (center of 400mm bed)
            z_height / 2          # Half height (so bottom at Z=0)
        ])
        
        # Apply translation
        translation = target_center - current_center
        self.mesh.apply_translation(translation)
        
        # Verify positioning
        new_bounds = self.mesh.bounds
        
        return {
            'translation': translation.tolist(),
            'new_bounds': {
                'min': new_bounds[0].tolist(),
                'max': new_bounds[1].tolist()
            }
        }
    
    def check_bed_fit(self) -> dict:
        """
        Check if model fits within the build volume
        
        Returns:
            dict: Fit status and overflow information
        """
        if self.mesh is None:
            raise ValueError("No mesh loaded")
        
        bounds = self.mesh.bounds
        dims = bounds[1] - bounds[0]
        
        fits_x = dims[0] <= self.BED_SIZE_X
        fits_y = dims[1] <= self.BED_SIZE_Y
        fits_z = dims[2] <= self.BED_SIZE_Z
        
        return {
            'fits': bool(fits_x and fits_y and fits_z),  # Convert to Python bool
            'dimensions': {
                'x': float(dims[0]),
                'y': float(dims[1]),
                'z': float(dims[2])
            },
            'bed_size': {
                'x': self.BED_SIZE_X,
                'y': self.BED_SIZE_Y,
                'z': self.BED_SIZE_Z
            },
            'overflow': {
                'x': max(0, float(dims[0] - self.BED_SIZE_X)),
                'y': max(0, float(dims[1] - self.BED_SIZE_Y)),
                'z': max(0, float(dims[2] - self.BED_SIZE_Z))
            }
        }
    
    def get_mesh(self) -> trimesh.Trimesh:
        """Return the processed mesh"""
        return self.mesh
    
    def get_analytics(self) -> dict:
        """Get basic analytics about the mesh"""
        if self.mesh is None:
            raise ValueError("No mesh loaded")
        
        bounds = self.mesh.bounds
        
        return {
            'volume': float(self.mesh.volume),
            'surface_area': float(self.mesh.area),
            'bounding_box': {
                'x': float(bounds[1][0] - bounds[0][0]),
                'y': float(bounds[1][1] - bounds[0][1]),
                'z': float(bounds[1][2] - bounds[0][2])
            },
            'bounds': {
                'min': bounds[0].tolist(),
                'max': bounds[1].tolist()
            }
        }
