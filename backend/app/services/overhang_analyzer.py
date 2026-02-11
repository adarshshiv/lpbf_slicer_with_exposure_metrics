import numpy as np
import trimesh
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)


class OverhangAnalyzer:
    """Analyze overhang surfaces in a mesh for LPBF printing"""
    
    def __init__(self, overhang_angle: float = 45.0):
        """
        Initialize overhang analyzer
        
        Args:
            overhang_angle: Critical overhang angle in degrees from vertical
                           (default 45°, typical for LPBF without supports)
        """
        self.overhang_angle = overhang_angle
        
    def analyze_overhangs(self, mesh: trimesh.Trimesh) -> Dict:
        """
        Analyze mesh for overhang surfaces
        
        An overhang face is one whose normal vector points downward at an angle
        greater than the critical angle from vertical. For LPBF, faces angled
        more than 45° from vertical typically need support structures.
        
        Args:
            mesh: The mesh to analyze
            
        Returns:
            Dictionary with overhang analysis results
        """
        # Get face normals (normalized)
        face_normals = mesh.face_normals
        
        # Vertical unit vector (pointing up in Z)
        vertical = np.array([0, 0, 1])
        
        # Calculate angle between each face normal and vertical
        # Dot product gives cos(angle)
        cos_angles = np.dot(face_normals, vertical)
        
        # Convert to angles in degrees
        angles = np.degrees(np.arccos(np.clip(cos_angles, -1, 1)))
        
        # Overhang faces are those with angle > (90 - overhang_angle)
        # If a face points downward (angle > 90°), it's definitely an overhang
        # If 90° - overhang_angle < angle < 90°, it's also an overhang
        # For 45°: angles between 45° and 135° from vertical are overhangs
        critical_angle = 90.0 + self.overhang_angle
        
        # Find overhang faces (angle from vertical > 90 - overhang_angle)
        # OR angle > 90 + overhang_angle
        # This means faces pointing downward at more than 45° from horizontal
        overhang_threshold_low = 90.0 - self.overhang_angle
        overhang_threshold_high = 90.0 + self.overhang_angle
        
        # CORRECTED: Only downward-sloping surfaces between 90° and 135° need supports
        # - Faces at 0-90° point upward/sideways → no support needed
        # - Faces at 90-135° slope downward → NEED supports
        # - Faces at 135-180° are horizontal bottoms → supported by bed/previous layers
        is_overhang = (angles > 90.0) & (angles < overhang_threshold_high)
        
        # Get face areas
        face_areas = mesh.area_faces
        
        # Calculate overhang area
        overhang_area = np.sum(face_areas[is_overhang])
        
        # Count overhang faces
        overhang_count = np.sum(is_overhang)
        
        # Categorize by severity
        severe_overhangs = angles > critical_angle  # > 135° (very severe)
        severe_overhang_area = np.sum(face_areas[severe_overhangs])
        severe_count = np.sum(severe_overhangs)
        
        # Calculate percentage
        total_area = mesh.area
        overhang_percentage = (overhang_area / total_area * 100) if total_area > 0 else 0
        
        logger.info(f"Overhang analysis: {overhang_count} faces, {overhang_area:.2f} mm² "
                   f"({overhang_percentage:.1f}% of total surface)")
        
        return {
            'overhang_area': float(overhang_area),
            'overhang_percentage': float(overhang_percentage),
            'overhang_face_count': int(overhang_count),
            'severe_overhang_area': float(severe_overhang_area),
            'severe_overhang_count': int(severe_count),
            'overhang_angle_threshold': float(self.overhang_angle),
            'total_surface_area': float(total_area),
            'requires_supports': bool(overhang_area > 1.0)  # Convert to Python bool
        }
    
    def get_overhang_faces(self, mesh: trimesh.Trimesh) -> np.ndarray:
        """
        Get boolean array indicating which faces are overhangs
        
        Args:
            mesh: The mesh to analyze
            
        Returns:
            Boolean array where True indicates overhang face
        """
        face_normals = mesh.face_normals
        vertical = np.array([0, 0, 1])
        cos_angles = np.dot(face_normals, vertical)
        angles = np.degrees(np.arccos(np.clip(cos_angles, -1, 1)))
        
        overhang_threshold = 90.0 - self.overhang_angle
        return angles > overhang_threshold
