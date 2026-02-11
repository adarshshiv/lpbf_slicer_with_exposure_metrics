from fastapi import APIRouter, HTTPException
from fastapi.responses import Response, StreamingResponse, FileResponse
import csv
import io
import json
import zipfile
from pathlib import Path
from typing import Dict
import logging

from app.services.session_manager import session_manager

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/export-analytics/{session_id}")
async def export_analytics(session_id: str):
    """
    Export all analytics data as JSON
    
    Returns comprehensive analytics including:
    - Model information (volume, surface area, dimensions, etc.)
    - Overhang analysis
    - Build statistics
    - Per-layer data
    """
    session = session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    processor = session.get('processor')
    slice_data = session.get('slice_data')
    overhang_data = session.get('overhang', {})
    
    if not processor or not slice_data:
        raise HTTPException(status_code=404, detail="No slicing data available")
    
    # Compile comprehensive analytics
    analytics_export = {
        "model": {
            "session_id": session_id,
            "vertices": processor.mesh.vertices.shape[0],
            "faces": processor.mesh.faces.shape[0],
            "volume_mm3": float(processor.mesh.volume),
            "surface_area_mm2": float(processor.mesh.area),
            "is_watertight": bool(processor.mesh.is_watertight),
            "bounding_box": {
                "min": processor.mesh.bounds[0].tolist(),
                "max": processor.mesh.bounds[1].tolist()
            },
            "dimensions_mm": {
                "x": float(processor.mesh.bounds[1][0] - processor.mesh.bounds[0][0]),
                "y": float(processor.mesh.bounds[1][1] - processor.mesh.bounds[0][1]),
                "z": float(processor.mesh.bounds[1][2] - processor.mesh.bounds[0][2])
            }
        },
        "overhang": {
            "percentage": overhang_data.get('overhang_percentage', 0.0),
            "area_mm2": overhang_data.get('overhang_area', 0.0),
            "face_count": overhang_data.get('overhang_face_count', 0),
            "severe_area_mm2": overhang_data.get('severe_overhang_area', 0.0),
            "severe_count": overhang_data.get('severe_overhang_count', 0),
            "angle_threshold_deg": overhang_data.get('overhang_angle_threshold', 45.0),
            "requires_supports": overhang_data.get('requires_supports', False),
            "estimated_support_area_mm2": overhang_data.get('estimated_support_area', 0.0)
        },
        "build": {
            "total_layers": slice_data['total_layers'],
            "layer_thickness_mm": slice_data['layer_thickness'],
            "build_height_mm": slice_data['build_height'],
            "max_exposure_area_mm2": slice_data['analytics']['max_exposure_area'],
            "min_exposure_area_mm2": slice_data['analytics']['min_exposure_area'],
            "avg_exposure_area_mm2": slice_data['analytics']['avg_exposure_area'],
            "exposure_statistics": slice_data['analytics']['exposure_statistics']
        },
        "layers": [
            {
                "layer_number": layer['layer_number'],
                "z_height_mm": layer['z_height'],
                "exposure_area_mm2": layer['exposure_area'],
                "contour_count": layer.get('contour_count', 0)
            }
            for layer in slice_data['layers']
        ]
    }
    
    # Return pretty-printed JSON
    json_str = json.dumps(analytics_export, indent=2)
    return Response(
        content=json_str,
        media_type="application/json",
        headers={
            "Content-Disposition": f"attachment; filename={session_id}_analytics.json"
        }
    )


@router.get("/export-layers-csv/{session_id}")
async def export_layers_csv(session_id: str):
    """
    Export per-layer data as CSV
    """
    session = session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    slice_data = session.get('slice_data')
    if not slice_data:
        raise HTTPException(status_code=404, detail="No slicing data available")
    
    # Create CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['Layer', 'Z_Height_mm', 'Exposure_Area_mm2', 'Contours'])
    
    # Write data
    for layer in slice_data['layers']:
        writer.writerow([
            layer['layer_number'],
            f"{layer['z_height']:.3f}",
            f"{layer['exposure_area']:.2f}",
            layer.get('contour_count', 0)
        ])
    
    # Prepare response
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename={session_id}_layers.csv"
        }
    )


@router.get("/download-masks/{session_id}")
async def download_masks(session_id: str):
    """
    Download all layer masks as a ZIP file
    """
    session = session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    slice_data = session.get('slice_data')
    if not slice_data:
        raise HTTPException(status_code=404, detail="No slicing data available")
    
    # Path to mask files (they're stored in static/masks/)
    masks_dir = Path(f"static/masks/{session_id}")
    if not masks_dir.exists():
        raise HTTPException(status_code=404, detail="Mask files not found")
    
    # Create ZIP in memory
    zip_buffer = io.BytesIO()
    
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        # Add all PNG files
        for png_file in sorted(masks_dir.glob("*.png")):
            zip_file.write(png_file, arcname=png_file.name)
    
    zip_buffer.seek(0)
    zip_content = zip_buffer.getvalue()
    
    return Response(
        content=zip_content,
        media_type="application/zip",
        headers={
            "Content-Disposition": f"attachment; filename={session_id}_masks.zip",
            "Content-Length": str(len(zip_content))
        }
    )
