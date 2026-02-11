// Main application logic
const appState = {
    sessionId: null,
    sliceData: null,
    currentLayer: 0,
    viewer3d: null,
    currentPosition: { x: 200, y: 200 },
    currentRotation: { x: 0, y: 0, z: 0 },
    rotationDebounceTimer: null
};

// Constants
const API_BASE = '';

// DOM Elements
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const browseBtn = document.getElementById('browseBtn');
const fileInfo = document.getElementById('fileInfo');
const fileName = document.getElementById('fileName');
const fileSize = document.getElementById('fileSize');
const controlPanel = document.getElementById('controlPanel');
const modelInfo = document.getElementById('modelInfo');
const sliceBtn = document.getElementById('sliceBtn');
const layerThickness = document.getElementById('layerThickness');
const loadingOverlay = document.getElementById('loadingOverlay');
const loadingText = document.getElementById('loadingText');
const analyticsSection = document.getElementById('analyticsSection');
const viewerSection = document.getElementById('viewerSection');
const chartSection = document.getElementById('chartSection');
const layerCanvas = document.getElementById('layerCanvas');
const layerSlider = document.getElementById('layerSlider');
const prevLayerBtn = document.getElementById('prevLayerBtn');
const nextLayerBtn = document.getElementById('nextLayerBtn');
const downloadMaskBtn = document.getElementById('downloadMaskBtn');
const exportJsonBtn = document.getElementById('exportJsonBtn');
const exportCsvBtn = document.getElementById('exportCsvBtn');
const downloadAllMasksBtn = document.getElementById('downloadAllMasksBtn');

// Orientation controls
const orientationSection = document.getElementById('orientationSection');
const rotateXSlider = document.getElementById('rotateX');
const rotateYSlider = document.getElementById('rotateY');
const rotateZSlider = document.getElementById('rotateZ');
const rotateXValue = document.getElementById('rotateXValue');
const rotateYValue = document.getElementById('rotateYValue');
const rotateZValue = document.getElementById('rotateZValue');
const resetViewBtn = document.getElementById('resetViewBtn');
const toggleGridBtn = document.getElementById('toggleGridBtn');
const resetOrientationBtn = document.getElementById('resetOrientationBtn');
const applyOrientationBtn = document.getElementById('applyOrientationBtn');
const positionXSlider = document.getElementById('positionX');
const positionYSlider = document.getElementById('positionY');
const positionXValue = document.getElementById('positionXValue');
const positionYValue = document.getElementById('positionYValue');
const previewOverhang = document.getElementById('previewOverhang');
const previewSupports = document.getElementById('previewSupports');
const previewSupportArea = document.getElementById('previewSupportArea');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
});

function setupEventListeners() {
    // Upload interactions
    uploadArea.addEventListener('click', () => fileInput.click());
    browseBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        fileInput.click();
    });

    fileInput.addEventListener('change', handleFileSelect);

    // Drag and drop
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('drag-over');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('drag-over');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('drag-over');

        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFile(files[0]);
        }
    });

    // Slice button
    sliceBtn.addEventListener('click', handleSlice);

    // Layer navigation
    layerSlider.addEventListener('input', (e) => {
        showLayer(parseInt(e.target.value));
    });

    prevLayerBtn.addEventListener('click', () => {
        if (appState.currentLayer > 0) {
            showLayer(appState.currentLayer - 1);
        }
    });

    nextLayerBtn.addEventListener('click', () => {
        if (appState.currentLayer < appState.sliceData.layers.length - 1) {
            showLayer(appState.currentLayer + 1);
        }
    });

    downloadMaskBtn.addEventListener('click', downloadCurrentMask);

    // Export buttons
    exportJsonBtn.addEventListener('click', exportAnalyticsJson);
    exportCsvBtn.addEventListener('click', exportLayersCsv);
    downloadAllMasksBtn.addEventListener('click', downloadAllMasks);

    // Orientation controls
    rotateXSlider.addEventListener('input', (e) => handleRotationChange());
    rotateYSlider.addEventListener('input', (e) => handleRotationChange());
    rotateZSlider.addEventListener('input', (e) => handleRotationChange());

    resetViewBtn.addEventListener('click', () => {
        if (appState.viewer3d) {
            appState.viewer3d.resetCamera();
        }
    });

    toggleGridBtn.addEventListener('click', () => {
        if (appState.viewer3d) {
            appState.viewer3d.toggleGrid();
        }
    });

    resetOrientationBtn.addEventListener('click', resetOrientation);
    applyOrientationBtn.addEventListener('click', applyOrientation);

    // Position controls
    positionXSlider.addEventListener('input', handlePositionChange);
    positionYSlider.addEventListener('input', handlePositionChange);
}


function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        handleFile(file);
    }
}

async function handleFile(file) {
    if (!file.name.toLowerCase().endsWith('.stl')) {
        alert('Please select an STL file');
        return;
    }

    // Show file info
    fileName.textContent = file.name;
    fileSize.textContent = formatFileSize(file.size);
    fileInfo.style.display = 'block';

    // Upload file
    showLoading('Uploading and processing STL file...');

    try {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch(`${API_BASE}/api/upload`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            throw new Error('Upload failed');
        }

        const data = await response.json();

        appState.sessionId = data.session_id;
        appState.modelInfo = data.model_info;

        displayModelInfo(data.model_info);
        controlPanel.style.display = 'block';
        modelInfo.style.display = 'block';

        // Initialize 3D viewer and load model
        await init3DViewer(data.session_id);

        hideLoading();

    } catch (error) {
        console.error('Upload error:', error);
        alert('Failed to upload file: ' + error.message);
        hideLoading();
    }
}

function displayModelInfo(info) {
    const dims = info.dimensions;
    document.getElementById('modelDimensions').textContent =
        `${dims.x.toFixed(2)} × ${dims.y.toFixed(2)} × ${dims.z.toFixed(2)} mm`;

    document.getElementById('modelVolume').textContent =
        `${info.volume.toFixed(2)} mm³`;

    document.getElementById('modelSurfaceArea').textContent =
        `${info.surface_area.toFixed(2)} mm²`;

    const fits = info.fit_check.fits;
    const fitEl = document.getElementById('modelFit');
    fitEl.textContent = fits ? '✓ Yes' : '✗ No';
    fitEl.style.color = fits ? 'var(--success)' : 'var(--error)';

    // Mesh resolution info
    const faces = info.faces;
    document.getElementById('meshResolution').textContent = `${faces.toLocaleString()} triangles`;

    // Mesh quality assessment
    const meshQualityEl = document.getElementById('meshQuality');
    let quality, stars, color;

    if (faces < 1000) {
        quality = 'Coarse';
        stars = '⭐';
        color = 'var(--error)';
    } else if (faces < 5000) {
        quality = 'Low';
        stars = '⭐⭐';
        color = 'var(--warning)';
    } else if (faces < 20000) {
        quality = 'Medium';
        stars = '⭐⭐⭐';
        color = 'var(--cyan)';
    } else if (faces < 100000) {
        quality = 'Fine';
        stars = '⭐⭐⭐⭐';
        color = 'var(--success)';
    } else {
        quality = 'Very Fine';
        stars = '⭐⭐⭐⭐⭐';
        color = 'var(--success)';
    }

    meshQualityEl.textContent = `${quality} ${stars}`;
    meshQualityEl.style.color = color;

    // Watertight status
    const watertightEl = document.getElementById('modelWatertight');
    watertightEl.textContent = info.is_watertight ? '✓ Yes' : '✗ No (volume may be inaccurate)';
    watertightEl.style.color = info.is_watertight ? 'var(--success)' : 'var(--warning)';
}

async function handleSlice() {
    if (!appState.sessionId) {
        alert('Please upload a file first');
        return;
    }

    const thickness = parseFloat(layerThickness.value);
    if (thickness <= 0 || thickness > 0.5) {
        alert('Please enter a valid layer thickness (0.01 - 0.5 mm)');
        return;
    }

    showLoading('Slicing model and generating CAD masks...');

    try {
        const response = await fetch(`${API_BASE}/api/slice`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                session_id: appState.sessionId,
                layer_thickness: thickness
            })
        });

        if (!response.ok) {
            throw new Error('Slicing failed');
        }

        const data = await response.json();

        appState.sliceData = data;

        displayAnalytics(data.analytics);
        setupLayerViewer(data.layers);
        createExposureChart(data.layers);

        analyticsSection.style.display = 'block';
        viewerSection.style.display = 'block';
        chartSection.style.display = 'block';

        hideLoading();

        // Scroll to results
        analyticsSection.scrollIntoView({ behavior: 'smooth' });

    } catch (error) {
        console.error('Slicing error:', error);
        alert('Failed to slice model: ' + error.message);
        hideLoading();
    }
}

function displayAnalytics(analytics) {
    document.getElementById('totalLayers').textContent = analytics.total_layers;
    document.getElementById('buildHeight').textContent = `${analytics.build_height.toFixed(2)} mm`;
    document.getElementById('maxExposure').textContent = `${analytics.max_exposure_area.toFixed(2)} mm²`;
    document.getElementById('avgExposure').textContent = `${analytics.avg_exposure_area.toFixed(2)} mm²`;

    // Display overhang analysis
    if (analytics.overhang_area !== null && analytics.overhang_area !== undefined) {
        const overhangCard = document.getElementById('overhangCard');
        const overhangAreaEl = document.getElementById('overhangArea');

        overhangAreaEl.textContent = `${analytics.overhang_area.toFixed(2)} mm² (${analytics.overhang_percentage.toFixed(1)}%)`;

        // Color code based on severity
        if (analytics.overhang_percentage > 30) {
            overhangCard.style.borderColor = 'var(--error)';
        } else if (analytics.overhang_percentage > 10) {
            overhangCard.style.borderColor = 'var(--warning)';
        } else {
            overhangCard.style.borderColor = 'var(--success)';
        }

        // Show support requirement
        if (analytics.requires_supports) {
            const supportCard = document.getElementById('supportCard');
            supportCard.style.display = 'flex';
            document.getElementById('supportNeeded').textContent = 'Required';
            document.getElementById('supportNeeded').style.color = 'var(--warning)';
        }
    }
}

function setupLayerViewer(layers) {
    layerSlider.max = layers.length - 1;
    layerSlider.value = 0;

    appState.currentLayer = 0;
    showLayer(0);
}

function showLayer(layerIndex) {
    appState.currentLayer = layerIndex;
    layerSlider.value = layerIndex;

    const layer = appState.sliceData.layers[layerIndex];

    // Update info
    document.getElementById('currentLayerInfo').textContent =
        `Layer ${layerIndex + 1} / ${appState.sliceData.layers.length}`;

    document.getElementById('layerZHeight').textContent = layer.z_height.toFixed(3);
    document.getElementById('layerExposure').textContent = layer.exposure_area.toFixed(2);

    // Load and display mask image
    const img = new Image();
    img.onload = () => {
        layerCanvas.width = img.width;
        layerCanvas.height = img.height;
        const ctx = layerCanvas.getContext('2d');
        ctx.clearRect(0, 0, img.width, img.height);
        ctx.drawImage(img, 0, 0);
    };
    img.src = layer.mask_path + '?t=' + Date.now(); // Cache buster
}

function downloadCurrentMask() {
    const layer = appState.sliceData.layers[appState.currentLayer];
    const link = document.createElement('a');
    link.href = layer.mask_path;
    link.download = `layer_${appState.currentLayer + 1}.png`;
    link.click();
}

function exportAnalyticsJson() {
    if (!appState.sessionId) {
        alert('Please slice a model first');
        return;
    }

    const link = document.createElement('a');
    link.href = `${API_BASE}/api/export-analytics/${appState.sessionId}`;
    link.download = `${appState.sessionId}_analytics.json`;
    link.click();
}

function exportLayersCsv() {
    if (!appState.sessionId) {
        alert('Please slice a model first');
        return;
    }

    const link = document.createElement('a');
    link.href = `${API_BASE}/api/export-layers-csv/${appState.sessionId}`;
    link.download = `${appState.sessionId}_layers.csv`;
    link.click();
}

function downloadAllMasks() {
    if (!appState.sessionId) {
        alert('Please slice a model first');
        return;
    }

    const link = document.createElement('a');
    link.href = `${API_BASE}/api/download-masks/${appState.sessionId}`;
    link.download = `${appState.sessionId}_masks.zip`;
    link.click();
}

function createExposureChart(layers) {
    const ctx = document.getElementById('exposureChart').getContext('2d');

    // Destroy existing chart
    if (appState.chart) {
        appState.chart.destroy();
    }

    const data = {
        labels: layers.map((l, i) => i + 1),
        datasets: [{
            label: 'Exposure Area (mm²)',
            data: layers.map(l => l.exposure_area),
            borderColor: '#00ffff',
            backgroundColor: 'rgba(0, 255, 255, 0.2)',
            borderWidth: 2,
            fill: true,
            tension: 0.4
        }]
    };

    appState.chart = new Chart(ctx, {
        type: 'line',
        data: data,
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    labels: {
                        color: '#ffffff'
                    }
                },
                tooltip: {
                    callbacks: {
                        label: (context) => {
                            return `Exposure: ${context.parsed.y.toFixed(2)} mm²`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'Layer Number',
                        color: '#b0b0c0'
                    },
                    ticks: {
                        color: '#b0b0c0'
                    },
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: 'Exposure Area (mm²)',
                        color: '#b0b0c0'
                    },
                    ticks: {
                        color: '#b0b0c0'
                    },
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    }
                }
            }
        }
    });
}

function showLoading(message = 'Processing...') {
    loadingText.textContent = message;
    loadingOverlay.style.display = 'flex';
}

function hideLoading() {
    loadingOverlay.style.display = 'none';
}

function formatFileSize(bytes) {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(2) + ' MB';
}

// =========== 3D Orientation Functions ===========

async function init3DViewer(sessionId) {
    try {
        console.log('[3D Viewer] Initializing with session:', sessionId);

        // Show orientation section FIRST so container has dimensions
        orientationSection.style.display = 'block';
        console.log('[3D Viewer] Orientation section made visible');

        // Small delay to ensure DOM has updated
        await new Promise(resolve => setTimeout(resolve, 100));

        // NOW initialize Three.js viewer (container will have proper dimensions)
        appState.viewer3d = new ModelViewer3D('viewer3dContainer');
        console.log('[3D Viewer] Viewer instance created');

        // Load STL from uploads
        const stlUrl = `${API_BASE}/static/uploads/${sessionId}.stl`;
        console.log('[3D Viewer] Loading STL from:', stlUrl);
        await appState.viewer3d.loadSTL(stlUrl);
        console.log('[3D Viewer] STL loaded successfully');

        // Get initial overhang preview
        await updateOrientationPreview();
        console.log('[3D Viewer] Initial preview complete');

    } catch (error) {
        console.error('[3D Viewer] Failed to initialize:', error);
        alert('Could not load 3D model viewer. You can still proceed with slicing.');
    }
}

function handleRotationChange() {
    // Update degree displays
    const x = parseInt(rotateXSlider.value);
    const y = parseInt(rotateYSlider.value);
    const z = parseInt(rotateZSlider.value);

    rotateXValue.textContent = `${x}°`;
    rotateYValue.textContent = `${y}°`;
    rotateZValue.textContent = `${z}°`;

    // Update 3D view immediately
    if (appState.viewer3d) {
        appState.viewer3d.setRotation(x, y, z);
    }

    // Store current rotation
    appState.currentRotation = { x, y, z };

    // Debounced preview update (wait 500ms after user stops moving slider)
    if (appState.rotationDebounceTimer) {
        clearTimeout(appState.rotationDebounceTimer);
    }

    appState.rotationDebounceTimer = setTimeout(() => {
        updateOrientationPreview();
    }, 500);
}

async function updateOrientationPreview() {
    if (!appState.sessionId) return;

    try {
        const response = await fetch(`${API_BASE}/api/preview-orientation`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                session_id: appState.sessionId,
                rotation_x: appState.currentRotation.x,
                rotation_y: appState.currentRotation.y,
                rotation_z: appState.currentRotation.z
            })
        });

        if (!response.ok) {
            throw new Error('Preview failed');
        }

        const data = await response.json();

        // Update preview display
        previewOverhang.textContent = `${data.overhang_percentage.toFixed(1)}%`;
        previewOverhang.style.color = data.overhang_percentage > 30 ? 'var(--error)' :
            data.overhang_percentage > 10 ? 'var(--warning)' :
                'var(--success)';

        previewSupports.textContent = data.requires_supports ? 'Yes' : 'No';
        previewSupports.style.color = data.requires_supports ? 'var(--warning)' : 'var(--success)';

        previewSupportArea.textContent = `${data.estimated_support_area.toFixed(2)} mm²`;

    } catch (error) {
        console.error('Preview error:', error);
        // Silently fail for preview - not critical
    }
}

function resetOrientation() {
    // Reset sliders
    rotateXSlider.value = 0;
    rotateYSlider.value = 0;
    rotateZSlider.value = 0;

    // Reset displays
    rotateXValue.textContent = '0°';
    rotateYValue.textContent = '0°';
    rotateZValue.textContent = '0°';

    // Reset 3D view
    if (appState.viewer3d) {
        appState.viewer3d.resetRotation();
    }

    // Reset state
    appState.currentRotation = { x: 0, y: 0, z: 0 };

    // Update preview
    updateOrientationPreview();
}

function handlePositionChange() {
    // Update position values
    const x = parseFloat(positionXSlider.value);
    const y = parseFloat(positionYSlider.value);

    // Update display
    positionXValue.textContent = `${x} mm`;
    positionYValue.textContent = `${y} mm`;

    // Update state
    appState.currentPosition = { x, y };

    // Update 3D view immediately
    if (appState.viewer3d) {
        appState.viewer3d.setPosition(x, y);
    }
}

async function applyOrientation() {
    if (!appState.sessionId) return;

    const { x, y, z } = appState.currentRotation;

    // Check if there's actually a rotation to apply
    if (x === 0 && y === 0 && z === 0) {
        alert('No rotation to apply. Adjust the sliders first.');
        return;
    }

    showLoading('Applying rotation and updating analytics...');

    try {
        const response = await fetch(`${API_BASE}/api/apply-orientation`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                session_id: appState.sessionId,
                rotation_x: x,
                rotation_y: y,
                rotation_z: z
            })
        });

        if (!response.ok) {
            throw new Error('Failed to apply rotation');
        }

        const data = await response.json();

        // Update model info with rotated mesh data
        appState.modelInfo = data.model_info;
        displayModelInfo(data.model_info);

        // Update analytics if they exist
        if (appState.sliceData && data.analytics) {
            displayAnalytics(data.analytics);
        }

        hideLoading();

        alert('Rotation applied successfully! The model has been updated.');

        // Reset rotation sliders to 0 since rotation is now "baked in"
        resetOrientation();

    } catch (error) {
        console.error('Apply rotation error:', error);
        alert('Failed to apply rotation: ' + error.message);
        hideLoading();
    }
}
