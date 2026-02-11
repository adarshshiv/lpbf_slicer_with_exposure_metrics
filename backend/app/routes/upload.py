from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import uuid
import shutil
from app.services.stl_processor import STLProcessor
from app.services.overhang_analyzer import OverhangAnalyzer
from app.services.session_manager import session_manager
from app.models import UploadResponse

router = APIRouter()

# Storage paths
UPLOAD_DIR = Path("static/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/upload", response_model=UploadResponse)
async def upload_stl(file: UploadFile = File(...)):
    """
    Upload and process an STL file
    
    Returns session ID and model information
    """
    # Validate file type
    if not file.filename.lower().endswith('.stl'):
        raise HTTPException(status_code=400, detail="Only STL files are supported")
    
    try:
        # Generate session ID
        session_id = str(uuid.uuid4())
        
        # Create session directory
        session_dir = UPLOAD_DIR / session_id
        session_dir.mkdir(parents=True, exist_ok=True)
        
        # Save uploaded file
        file_path = session_dir / "model.stl"
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Process STL
        processor = STLProcessor()
        model_info = processor.load_stl(str(file_path))
        
        # Center on bed
        positioning = processor.center_on_bed()
        
        # Check if it fits
        fit_check = processor.check_bed_fit()
        
        # Save processed mesh
        processed_mesh = processor.get_mesh()
        processed_path = session_dir / "processed.stl"
        processed_mesh.export(str(processed_path))
        
        # Analyze overhangs
        analyzer = OverhangAnalyzer(overhang_angle=45.0)
        overhang_data = analyzer.analyze_overhangs(processor.mesh)
        
        # Save STL to root uploads dir for 3D viewer (with session_id.stl filename)
        viewer_stl_path = UPLOAD_DIR / f"{session_id}.stl"
        processed_mesh.export(str(viewer_stl_path))
        
        # Store processor in session manager for orientation changes
        session_manager.create_session(session_id, processor, overhang_data)
        
        # Combine info
        model_info['positioning'] = positioning
        model_info['fit_check'] = fit_check
        model_info['session_dir'] = str(session_dir)
        
        return UploadResponse(
            session_id=session_id,
            success=True,
            message="STL file uploaded and processed successfully",
            model_info=model_info
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process STL: {str(e)}")
