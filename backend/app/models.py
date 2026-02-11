from pydantic import BaseModel, Field
from typing import List, Optional


class SliceRequest(BaseModel):
    """Request model for slicing operation"""
    session_id: str
    layer_thickness: float = Field(..., gt=0, description="Layer thickness in mm")
    

class LayerData(BaseModel):
    """Data for a single layer"""
    layer_number: int
    z_height: float  # mm
    exposure_area: float  # mm²
    contour_count: int
    mask_path: str


class Analytics(BaseModel):
    """Build analytics data"""
    total_volume: float  # mm³
    total_surface_area: float  # mm²
    bounding_box: dict  # {x, y, z} dimensions
    total_layers: int
    build_height: float  # mm
    max_exposure_area: float  # mm²
    min_exposure_area: float  # mm²
    avg_exposure_area: float  # mm²
    overhang_area: Optional[float] = None  # mm²
    overhang_percentage: Optional[float] = None  # %
    requires_supports: Optional[bool] = None


class SliceResponse(BaseModel):
    """Response model for slicing operation"""
    session_id: str
    success: bool
    message: str
    analytics: Optional[Analytics] = None
    layers: Optional[List[LayerData]] = None


class UploadResponse(BaseModel):
    """Response model for file upload"""
    session_id: str
    success: bool
    message: str
    model_info: Optional[dict] = None
