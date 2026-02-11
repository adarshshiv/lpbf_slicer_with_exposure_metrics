from fastapi import APIRouter, HTTPException
from pathlib import Path
from app.services.stl_processor import STLProcessor
from app.services.slicer import Slicer
from app.services.mask_generator import MaskGenerator
from app.services.analytics import Analytics as AnalyticsService
from app.services.overhang_analyzer import OverhangAnalyzer
from app.services.session_manager import session_manager
from app.models import SliceRequest, SliceResponse, LayerData, Analytics
import trimesh
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

UPLOAD_DIR = Path("static/uploads")
MASK_DIR = Path("static/masks")
MASK_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/slice", response_model=SliceResponse)
async def slice_model(request: SliceRequest):
    """
    Slice the uploaded model into layers
    
    Generates CAD masks and returns analytics
    """
    try:
        # Validate session
        session_dir = UPLOAD_DIR / request.session_id
        if not session_dir.exists():
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Load processed mesh
        mesh_path = session_dir / "processed.stl"
        if not mesh_path.exists():
            raise HTTPException(status_code=404, detail="Processed mesh not found")
        
        mesh = trimesh.load(str(mesh_path))
        
        # Create slicer
        logger.info(f"Starting slicing with layer thickness: {request.layer_thickness}mm")
        slicer = Slicer(mesh)
        
        # Slice the model
        layers = slicer.slice(request.layer_thickness)
        
        if not layers:
            raise HTTPException(status_code=400, detail="Failed to slice model - no layers generated")
        
        # Create mask generator
        mask_gen = MaskGenerator()
        
        # Create session mask directory
        session_mask_dir = MASK_DIR / request.session_id
        session_mask_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate masks for each layer
        layer_data_list = []
        for layer in layers:
            layer_num = layer['layer_number']
            mask_filename = f"layer_{layer_num:05d}.png"
            mask_path = session_mask_dir / mask_filename
            
            # Generate mask
            mask_gen.generate_mask(
                polygons=layer['polygons'],
                output_path=str(mask_path)
            )
            
            # Create layer data
            layer_data = LayerData(
                layer_number=layer_num,
                z_height=layer['z_height'],
                exposure_area=layer['exposure_area'],
                contour_count=layer['contour_count'],
                mask_path=f"/masks/{request.session_id}/{mask_filename}"
            )
            layer_data_list.append(layer_data)
        
        # Get mesh analytics
        processor = STLProcessor()
        processor.mesh = mesh
        mesh_analytics = processor.get_analytics()
        
        # Analyze overhangs
        overhang_analyzer = OverhangAnalyzer(overhang_angle=45.0)
        overhang_data = overhang_analyzer.analyze_overhangs(mesh)
        
        # Compute build analytics
        analytics_data = AnalyticsService.compute_build_analytics(
            mesh_volume=mesh_analytics['volume'],
            mesh_surface_area=mesh_analytics['surface_area'],
            bounding_box=mesh_analytics['bounding_box'],
            layers=layers
        )
        
        # Add overhang data
        analytics_data['overhang_area'] = overhang_data['overhang_area']
        analytics_data['overhang_percentage'] = overhang_data['overhang_percentage']
        analytics_data['requires_supports'] = overhang_data['requires_supports']
        
        analytics = Analytics(**analytics_data)
        
        # Store slice data in session for export endpoints
        session = session_manager.get_session(request.session_id)
        if session:
            session['slice_data'] = {
                'total_layers': len(layers),
                'layer_thickness': request.layer_thickness,
                'build_height': analytics_data['build_height'],
                'layers': [{
                    'layer_number': ld.layer_number,
                    'z_height': ld.z_height,
                    'exposure_area': ld.exposure_area,
                    'contour_count': ld.contour_count
                } for ld in layer_data_list],
                'analytics': {
                    'max_exposure_area': analytics_data['max_exposure_area'],
                    'min_exposure_area': analytics_data['min_exposure_area'],
                    'avg_exposure_area': analytics_data['avg_exposure_area'],
                    'exposure_statistics': analytics_data['exposure_statistics']
                }
            }
        
        logger.info(f"Successfully sliced into {len(layers)} layers")
        
        return SliceResponse(
            session_id=request.session_id,
            success=True,
            message=f"Successfully sliced into {len(layers)} layers",
            analytics=analytics,
            layers=layer_data_list
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Slicing failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Slicing failed: {str(e)}")


@router.get("/layers/{session_id}")
async def get_layers(session_id: str):
    """Get all layers for a session"""
    session_mask_dir = MASK_DIR / session_id
    if not session_mask_dir.exists():
        raise HTTPException(status_code=404, detail="No layers found for session")
    
    mask_files = sorted(session_mask_dir.glob("layer_*.png"))
    
    return {
        "session_id": session_id,
        "layer_count": len(mask_files),
        "layers": [f"/masks/{session_id}/{f.name}" for f in mask_files]
    }
