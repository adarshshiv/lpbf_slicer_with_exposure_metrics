from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pathlib import Path
import logging

from app.routes import upload, slice, orientation, export

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="LPBF STL Slicer",
    description="Web application for slicing STL files for LPBF metal 3D printing",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(upload.router, prefix="/api", tags=["Upload"])
app.include_router(slice.router, prefix="/api", tags=["Slice"])
app.include_router(orientation.router, tags=["Orientation"])
app.include_router(export.router, prefix="/api", tags=["Export"])

# Mount static files
app.mount("/masks", StaticFiles(directory="static/masks"), name="masks")
app.mount("/static/uploads", StaticFiles(directory="static/uploads"), name="static_uploads")

# Serve frontend
frontend_dir = Path(__file__).parent.parent.parent / "frontend"

@app.get("/")
async def serve_frontend():
    """Serve the main frontend page"""
    return FileResponse(str(frontend_dir / "index.html"))

# Mount frontend static files
if frontend_dir.exists():
    app.mount("/css", StaticFiles(directory=str(frontend_dir / "css")), name="css")
    app.mount("/js", StaticFiles(directory=str(frontend_dir / "js")), name="js")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "LPBF STL Slicer"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
