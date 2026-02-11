from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.session_manager import session_manager
from app.services.overhang_analyzer import OverhangAnalyzer
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


class OrientationRequest(BaseModel):
    session_id: str
    rotation_x: float
    rotation_y: float
    rotation_z: float


@router.post("/api/preview-orientation")
async def preview_orientation(request: OrientationRequest):
    """
    Quick preview of overhang with given rotation
    Returns approximate overhang % without permanently modifying the mesh
    """
    try:
        # Get session data
        session = session_manager.get_session(request.session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        processor = session['processor']
        
        # Create temporary rotated mesh (don't save)
        temp_mesh = processor.mesh.copy()
        
        # Apply rotation
        import numpy as np
        import trimesh.transformations as tf
        
        rotation_matrix = tf.rotation_matrix(
            np.radians(request.rotation_x), [1, 0, 0]
        ) @ tf.rotation_matrix(
            np.radians(request.rotation_y), [0, 1, 0]
        ) @ tf.rotation_matrix(
            np.radians(request.rotation_z), [0, 0, 1]
        )
        
        temp_mesh.apply_transform(rotation_matrix)
        
        # Analyze overhang on rotated mesh
        analyzer = OverhangAnalyzer(overhang_angle=45.0)
        overhang_data = analyzer.analyze_overhangs(temp_mesh)
        
        return {
            'overhang_percentage': overhang_data['overhang_percentage'],
            'requires_supports': overhang_data['requires_supports'],
            'estimated_support_area': overhang_data['overhang_area']
        }
        
    except Exception as e:
        logger.error(f"Orientation preview error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/api/apply-orientation")
async def apply_orientation(request: OrientationRequest):
    """
    Apply rotation and update the stored mesh permanently
    Returns updated model info and analytics
    """
    try:
        # Get session data
        session = session_manager.get_session(request.session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        processor = session['processor']
        
        # Apply rotation to mesh
        import numpy as np
        import trimesh
        
        # Build combined rotation matrix
        rotation_matrix = trimesh.transformations.rotation_matrix(
            np.radians(request.rotation_x), [1, 0, 0]
        ) @ trimesh.transformations.rotation_matrix(
            np.radians(request.rotation_y), [0, 1, 0]
        ) @ trimesh.transformations.rotation_matrix(
            np.radians(request.rotation_z), [0, 0, 1]
        )
        
        # Apply transformation
        processor.mesh.apply_transform(rotation_matrix)
        
        # Re-center on bed after rotation
        processor.center_on_bed()
        
        # Recalculate model info
        is_watertight = processor.mesh.is_watertight
        model_info = {
            'vertices': len(processor.mesh.vertices),
            'faces': len(processor.mesh.faces),  
            'volume': float(processor.mesh.volume),
            'surface_area': float(processor.mesh.area),
            'is_watertight': bool(is_watertight),
            'bounds': {
                'min': processor.original_bounds[0].tolist(),
                'max': processor.original_bounds[1].tolist()
            },
            'dimensions': {
                'x': float(processor.original_bounds[1][0] - processor.original_bounds[0][0]),
                'y': float(processor.original_bounds[1][1] - processor.original_bounds[0][1]),
                'z': float(processor.original_bounds[1][2] - processor.original_bounds[0][2])
            },
            'fit_check': processor.check_bed_fit()
        }
        
        # Recompute overhang analysis
        analyzer = OverhangAnalyzer(overhang_angle=45.0)
        overhang_data = analyzer.analyze_overhangs(processor.mesh)
        
        # Store updated overhang data in session
        session['overhang'] = overhang_data
        
        logger.info(f"Applied rotation: X={request.rotation_x}°, Y={request.rotation_y}°, Z={request.rotation_z}°")
        logger.info(f"New overhang: {overhang_data['overhang_percentage']:.1f}%")
        
        return {
            'model_info': model_info,
            'analytics': {
                'overhang_area': overhang_data['overhang_area'],
                'overhang_percentage': overhang_data['overhang_percentage'],
                'requires_supports': overhang_data['requires_supports']
            }
        }
        
    except Exception as e:
        logger.error(f"Apply orientation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
