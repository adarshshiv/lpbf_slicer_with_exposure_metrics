// 3D Model Viewer using Three.js
class ModelViewer3D {
    constructor(containerId) {
        this.container = document.getElementById(containerId);
        this.scene = null;
        this.camera = null;
        this.renderer = null;
        this.controls = null;
        this.model = null;
        this.buildPlatform = null;
        this.grid = null;
        this.lights = [];
        this.rotationX = 0;
        this.rotationY = 0;
        this.rotationZ = 0;
        this.originalGeometry = null;

        this.init();
    }

    init() {
        console.log('[Viewer3D] Initializing viewer...');

        // Create scene
        this.scene = new THREE.Scene();
        this.scene.background = new THREE.Color(0x0a0a0f);
        console.log('[Viewer3D] Scene created');

        // Create camera
        const aspect = this.container.clientWidth / this.container.clientHeight;
        this.camera = new THREE.PerspectiveCamera(45, aspect, 1, 10000);
        this.camera.position.set(300, 300, 300);
        this.camera.lookAt(0, 0, 0);
        console.log('[Viewer3D] Camera created at', this.camera.position);

        // Create renderer
        this.renderer = new THREE.WebGLRenderer({
            canvas: document.getElementById('viewer3d'),
            antialias: true
        });
        this.renderer.setSize(this.container.clientWidth, this.container.clientHeight);
        this.renderer.setPixelRatio(window.devicePixelRatio);
        console.log('[Viewer3D] Renderer created, size:', this.container.clientWidth, 'x', this.container.clientHeight);

        // Add orbit controls
        this.controls = new THREE.OrbitControls(this.camera, this.renderer.domElement);
        this.controls.enableDamping = true;
        this.controls.dampingFactor = 0.05;
        this.controls.screenSpacePanning = false;
        this.controls.minDistance = 100;
        this.controls.maxDistance = 1000;
        console.log('[Viewer3D] Controls initialized');

        // Add lights
        const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
        this.scene.add(ambientLight);
        this.lights.push(ambientLight);

        const directionalLight1 = new THREE.DirectionalLight(0x00ffff, 0.8);
        directionalLight1.position.set(200, 200, 200);
        this.scene.add(directionalLight1);
        this.lights.push(directionalLight1);

        const directionalLight2 = new THREE.DirectionalLight(0xff00ff, 0.5);
        directionalLight2.position.set(-200, -200, 200);
        this.scene.add(directionalLight2);
        this.lights.push(directionalLight2);
        console.log('[Viewer3D] Lights added');

        // Add build platform (400x400x400mm)
        this.createBuildPlatform();

        // Add grid
        this.createGrid();

        // Handle window resize
        window.addEventListener('resize', () => this.onWindowResize());

        // Start animation loop
        this.animate();
        console.log('[Viewer3D] Animation started');
    }

    createBuildPlatform() {
        const platformSize = 400; // 400x400x400mm

        // Platform base (semi-transparent)
        const platformGeometry = new THREE.BoxGeometry(platformSize, 1, platformSize);
        const platformMaterial = new THREE.MeshBasicMaterial({
            color: 0x00ffff,
            transparent: true,
            opacity: 0.2
        });
        this.buildPlatform = new THREE.Mesh(platformGeometry, platformMaterial);
        this.buildPlatform.position.y = 0;
        this.scene.add(this.buildPlatform);

        // Platform edges
        const edgesGeometry = new THREE.EdgesGeometry(platformGeometry);
        const edgesMaterial = new THREE.LineBasicMaterial({ color: 0x00ffff, linewidth: 2 });
        const edges = new THREE.LineSegments(edgesGeometry, edgesMaterial);
        this.buildPlatform.add(edges);

        // Build volume box (wireframe)
        const volumeGeometry = new THREE.BoxGeometry(platformSize, platformSize, platformSize);
        const volumeMaterial = new THREE.MeshBasicMaterial({
            color: 0x00ffff,
            wireframe: true,
            transparent: true,
            opacity: 0.1
        });
        const volumeBox = new THREE.Mesh(volumeGeometry, volumeMaterial);
        volumeBox.position.y = platformSize / 2;
        this.scene.add(volumeBox);
    }

    createGrid() {
        this.grid = new THREE.GridHelper(400, 20, 0x00ffff, 0x444444);
        this.grid.position.y = 0.5;
        this.scene.add(this.grid);
    }

    toggleGrid() {
        this.grid.visible = !this.grid.visible;
    }

    async loadSTL(url) {
        return new Promise((resolve, reject) => {
            console.log('[Viewer3D] Starting STL load from:', url);
            const loader = new THREE.STLLoader();

            loader.load(
                url,
                (geometry) => {
                    console.log('[Viewer3D] STL geometry loaded');
                    console.log('[Viewer3D] Vertices:', geometry.attributes.position.count);

                    // IMPORTANT: STL files use Z-up, but Three.js uses Y-up
                    // Rotate geometry -90° around X to convert Z-up to Y-up
                    // This matches how the backend processes it for slicing
                    geometry.rotateX(-Math.PI / 2);
                    console.log('[Viewer3D] Applied axis correction (Z-up → Y-up)');

                    // Store original geometry for rotation resets
                    this.originalGeometry = geometry.clone();

                    // Remove existing model if any
                    if (this.model) {
                        this.scene.remove(this.model);
                        console.log('[Viewer3D] Removed previous model');
                    }

                    // Create material with overhang coloring capability
                    const material = new THREE.MeshPhongMaterial({
                        color: 0x00ff88,
                        specular: 0x111111,
                        shininess: 200,
                        side: THREE.DoubleSide
                    });

                    // Create mesh
                    this.model = new THREE.Mesh(geometry, material);

                    // Center the model horizontally (X,Z) but rest on bed (Y=0)
                    geometry.computeBoundingBox();
                    const box = geometry.boundingBox;
                    const center = new THREE.Vector3();
                    box.getCenter(center);

                    console.log('[Viewer3D] Model bounding box:', box);
                    console.log('[Viewer3D] Model center:', center);

                    // Offset to center X and Z, but place bottom at Y=0
                    this.model.position.set(
                        -center.x,  // Center in X
                        -box.min.y,  // Bottom at Y=0 (bed level)
                        -center.z   // Center in Z
                    );

                    console.log('[Viewer3D] Model positioned at:', this.model.position);

                    // Add to scene
                    this.scene.add(this.model);
                    console.log('[Viewer3D] Model added to scene');

                    // Adjust camera to fit model
                    this.fitCameraToModel();

                    resolve();
                },
                (progress) => {
                    const percent = (progress.loaded / progress.total * 100).toFixed(1);
                    console.log('[Viewer3D] Loading: ' + percent + '%');
                },
                (error) => {
                    console.error('[Viewer3D] Error loading STL:', error);
                    reject(error);
                }
            );
        });
    }

    fitCameraToModel() {
        if (!this.model) return;

        const box = new THREE.Box3().setFromObject(this.model);
        const size = box.getSize(new THREE.Vector3());
        const maxDim = Math.max(size.x, size.y, size.z);
        const fov = this.camera.fov * (Math.PI / 180);
        let cameraZ = Math.abs(maxDim / 2 / Math.tan(fov / 2));
        cameraZ *= 1.5; // Add some margin

        this.camera.position.set(cameraZ, cameraZ, cameraZ);
        this.camera.lookAt(0, 0, 0);
        this.controls.update();
    }

    resetCamera() {
        if (!this.model) return;
        this.fitCameraToModel();
    }

    setRotation(x, y, z) {
        if (!this.model || !this.originalGeometry) return;

        // Store rotation values
        this.rotationX = x * (Math.PI / 180); // Convert to radians
        this.rotationY = y * (Math.PI / 180);
        this.rotationZ = z * (Math.PI / 180);

        // Apply rotation to model
        this.model.rotation.set(this.rotationX, this.rotationY, this.rotationZ);
    }

    setPosition(x, y) {
        if (!this.model) return;

        // Convert bed coordinates (0-400) to scene coordinates (centered at 0)
        // Bed center is at (200, 200), scene center is at (0, 0)
        const sceneX = x - 200;
        const sceneZ = y - 200;  // Y in bed coords = Z in 3D scene

        // Maintain current Y position (height above bed)
        const currentY = this.model.position.y;

        // Update position
        this.model.position.set(sceneX, currentY, sceneZ);
    }

    getRotationDegrees() {
        return {
            x: this.rotationX * (180 / Math.PI),
            y: this.rotationY * (180 / Math.PI),
            z: this.rotationZ * (180 / Math.PI)
        };
    }

    resetRotation() {
        this.setRotation(0, 0, 0);
    }

    colorizeOverhangs(overhangData) {
        // TODO: Implement overhang face coloring based on angle
        // This would require face-level geometry manipulation
        // For now, we'll handle this in the backend preview
    }

    onWindowResize() {
        const width = this.container.clientWidth;
        const height = this.container.clientHeight;

        this.camera.aspect = width / height;
        this.camera.updateProjectionMatrix();
        this.renderer.setSize(width, height);
    }

    animate() {
        requestAnimationFrame(() => this.animate());

        this.controls.update();
        this.renderer.render(this.scene, this.camera);
    }

    dispose() {
        if (this.renderer) {
            this.renderer.dispose();
        }
        if (this.model) {
            this.model.geometry.dispose();
            this.model.material.dispose();
        }
        window.removeEventListener('resize', this.onWindowResize);
    }
}

// Export for use in app.js
window.ModelViewer3D = ModelViewer3D;
