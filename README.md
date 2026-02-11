# LPBF STL Slicer

Advanced web application for slicing STL files for LPBF (Laser Powder Bed Fusion) metal 3D printing with comprehensive build analysis.

![LPBF Slicer](https://img.shields.io/badge/LPBF-Slicer-cyan)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green)

## ✨ Features

### Core Functionality
- 📁 **STL File Upload** - Drag & drop or browse
- 🔪 **Variable Layer Slicing** - Customizable layer thickness (20-50 microns typical)
- 🎯 **Auto-Centering** - Models automatically centered on 400×400×400mm build platform
- 📊 **Build Analytics** - Volume, surface area, layer count, build height
- 🖼️ **CAD Mask Generation** - Black/white PNG masks for each layer (1024×1024px)

### Advanced Analysis
- ⚠️ **Overhang Detection** - Identifies surfaces >45° from vertical requiring support structures
- 📈 **Exposure Area Tracking** - Per-layer and progression charting
- 🔍 **Mesh Quality Assessment** - Star-rated quality indicator (⭐ to ⭐⭐⭐⭐⭐)
- ✅ **Watertight Verification** - Ensures accurate volume calculations

### Visualization
- 🎨 **Interactive Layer Viewer** - Navigate through individual layers
- 📉 **Exposure Chart** - Visualize exposure area progression with Chart.js
- 🎨 **Premium Dark UI** - Modern glassmorphism design with cyan/magenta gradients

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/adarshshiv/lpbf_slicer_with_exposure_metrics
cd lpbf-slicer

# Install dependencies
cd backend
pip install -r requirements.txt

# Run the application
python run.py
```

### Access
Open your browser to: **http://localhost:8000**

## 📁 Project Structure

```
lpbf-slicer/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── models.py            # Pydantic data models
│   │   ├── routes/              # API endpoints
│   │   │   ├── upload.py        # File upload handler
│   │   │   └── slice.py         # Slicing endpoint
│   │   └── services/            # Business logic
│   │       ├── stl_processor.py    # STL file processing
│   │       ├── slicer.py           # Slicing engine
│   │       ├── mask_generator.py   # PNG mask generation
│   │       ├── overhang_analyzer.py # Overhang detection
│   │       └── analytics.py        # Metrics calculation
│   ├── static/                  # Generated files (uploads/masks)
│   ├── requirements.txt         # Python dependencies
│   └── run.py                   # Development server
├── frontend/
│   ├── index.html               # Main UI
│   ├── css/style.css            # Styling
│   └── js/app.js                # Application logic
├── DEPLOYMENT.md                # Deployment guide
└── README.md                    # This file
```

## 🎯 How It Works

### 1. Upload & Process
```python
# STL file is loaded and analyzed
- Vertices & faces counted (mesh resolution)
- Volume calculated via divergence theorem
- Surface area from triangle summation
- Model centered on build platform
- Bed fit check (400×400×400mm)
```

### 2. Overhang Analysis
```python
# Each face normal is compared to vertical
- Face normal · vertical_vector = cos(angle)
- Faces with angle >45° from vertical = overhangs
- Total overhang area calculated
- Support structure requirement determined
```

### 3. Slicing
```python
# Mesh intersection at each Z-height
- Plane intersects mesh at specified thickness
- 2D cross-section extracted (preserving bed coordinates)
- Shapely polygons created for each layer
- Exposure area calculated (shoelace formula)
```

### 4. Mask Generation
```python
# Black/white PNGs for each layer
- Bed coordinates → pixel coordinates
- 1024×1024px resolution
- White = material, Black = empty
- Saved as layer_XXX.png
```

## 📊 Mesh Quality Rating

| Triangles | Quality | Stars | Use Case |
|-----------|---------|-------|----------|
| <1,000 | Coarse | ⭐ | Simple geometry only |
| 1,000-5,000 | Low | ⭐⭐ | Basic parts |
| 5,000-20,000 | Medium | ⭐⭐⭐ | Most parts |
| 20,000-100,000 | Fine | ⭐⭐⭐⭐ | Curved surfaces |
| >100,000 | Very Fine | ⭐⭐⭐⭐⭐ | High precision |

## 🛠️ Technologies

### Backend
- **FastAPI** - Modern Python web framework
- **trimesh** - 3D mesh processing
- **shapely** - 2D geometry operations
- **Pillow** - Image generation
- **numpy** - Numerical computations

### Frontend
- **Vanilla JavaScript** - No framework overhead
- **Chart.js** - Data visualization
- **HTML5 Canvas** - Layer rendering
- **CSS3** - Modern styling with glassmorphism

## 📦 Deployment

See [DEPLOYMENT.md](./DEPLOYMENT.md) for detailed deployment instructions including:
- Local sharing
- Render.com (recommended)
- Railway.app
- Docker
- Package for distribution

## 🎓 For LPBF Manufacturing

This tool is specifically designed for:
- **Pre-build analysis** - Assess support requirements before printing
- **Process planning** - Optimize layer thickness
- **Quality control** - Verify geometry before committing to expensive builds
- **Mask generation** - Export layer-by-layer exposure patterns

### Typical Workflow
1. Export STL from CAD with fine tessellation
2. Upload to slicer
3. Check mesh quality (aim for ⭐⭐⭐⭐)
4. Verify watertight status
5. Analyze overhang areas
6. Slice with appropriate thickness (0.02-0.05mm)
7. Download CAD masks for integration

## 🔬 Calculation Methods

- **Volume**: Divergence theorem `V = (1/6) * Σ(vi · (vj × vk))`
- **Surface Area**: Triangle summation `A = Σ(0.5 * ||(B-A) × (C-A)||)`
- **Overhang Area**: Vector angle analysis `angle(normal, vertical) > 45°`
- **Exposure Area**: Shoelace formula for 2D polygons

## 📝 License

MIT License - feel free to use for academic or commercial purposes.

## 👥 Contributing

Contributions welcome! Areas for enhancement:
- Three.js 3D visualization
- Support structure auto-generation
- Multi-material slicing
- Thermal simulation integration

## 🙏 Acknowledgments

Built with modern best practices for additive manufacturing and computational geometry.

---

**Made with ⚡ for LPBF metal 3D printing**
