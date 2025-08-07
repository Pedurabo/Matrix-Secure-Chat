/**
 * 🌟 ADVANCED 3D VISUALIZATION ENGINE
 * Phase 6: Next-Generation UI Interface Development
 * WebGL-Powered 3D Dashboard Components
 */

class Advanced3DEngine {
    constructor() {
        this.scene = null;
        this.camera = null;
        this.renderer = null;
        this.controls = null;
        this.animationFrameId = null;
        this.isInitialized = false;
        
        // 3D Objects registry
        this.objects = new Map();
        this.particleSystems = new Map();
        this.animations = new Map();
        
        // Performance monitoring
        this.performance = {
            fps: 0,
            frameCount: 0,
            lastTime: 0,
            renderTime: 0
        };
        
        this.init();
    }
    
    async init() {
        console.log('🌟 Initializing Advanced 3D Engine...');
        
        try {
            // Load Three.js dynamically if not available
            if (typeof THREE === 'undefined') {
                await this.loadThreeJS();
            }
            
            this.setupRenderer();
            this.setupScene();
            this.setupCamera();
            this.setupLights();
            this.setupControls();
            this.startRenderLoop();
            
            this.isInitialized = true;
            console.log('✅ Advanced 3D Engine initialized successfully');
            
            // Initialize default visualizations
            this.initializeDefaultComponents();
            
        } catch (error) {
            console.error('❌ Failed to initialize 3D Engine:', error);
            this.fallbackToCanvas2D();
        }
    }
    
    async loadThreeJS() {
        return new Promise((resolve, reject) => {
            const script = document.createElement('script');
            script.src = 'https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js';
            script.onload = () => {
                console.log('📦 Three.js loaded successfully');
                resolve();
            };
            script.onerror = () => reject(new Error('Failed to load Three.js'));
            document.head.appendChild(script);
        });
    }
    
    setupRenderer() {
        // Create WebGL renderer with advanced settings
        this.renderer = new THREE.WebGLRenderer({
            antialias: true,
            alpha: true,
            precision: 'highp',
            powerPreference: 'high-performance'
        });
        
        this.renderer.setSize(window.innerWidth, window.innerHeight);
        this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        this.renderer.shadowMap.enabled = true;
        this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
        this.renderer.outputEncoding = THREE.sRGBEncoding;
        this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
        this.renderer.toneMappingExposure = 1.2;
        
        // Add renderer to DOM
        const container = document.getElementById('advanced-3d-container') || 
                          this.createContainer();
        container.appendChild(this.renderer.domElement);
    }
    
    createContainer() {
        const container = document.createElement('div');
        container.id = 'advanced-3d-container';
        container.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100vw;
            height: 100vh;
            pointer-events: none;
            z-index: -1;
            opacity: 0.8;
        `;
        document.body.appendChild(container);
        return container;
    }
    
    setupScene() {
        this.scene = new THREE.Scene();
        this.scene.background = null; // Transparent background
        this.scene.fog = new THREE.FogExp2(0x000000, 0.001);
    }
    
    setupCamera() {
        this.camera = new THREE.PerspectiveCamera(
            75, 
            window.innerWidth / window.innerHeight, 
            0.1, 
            10000
        );
        this.camera.position.set(0, 0, 100);
    }
    
    setupLights() {
        // Ambient light
        const ambientLight = new THREE.AmbientLight(0x404040, 0.6);
        this.scene.add(ambientLight);
        
        // Directional light
        const directionalLight = new THREE.DirectionalLight(0x00ff00, 1);
        directionalLight.position.set(50, 50, 50);
        directionalLight.castShadow = true;
        directionalLight.shadow.mapSize.width = 2048;
        directionalLight.shadow.mapSize.height = 2048;
        this.scene.add(directionalLight);
        
        // Point lights for effects
        const pointLight1 = new THREE.PointLight(0x00ffff, 1, 100);
        pointLight1.position.set(10, 10, 10);
        this.scene.add(pointLight1);
        
        const pointLight2 = new THREE.PointLight(0xff00ff, 1, 100);
        pointLight2.position.set(-10, -10, 10);
        this.scene.add(pointLight2);
    }
    
    setupControls() {
        // Mouse/touch controls (if OrbitControls available)
        if (typeof THREE.OrbitControls !== 'undefined') {
            this.controls = new THREE.OrbitControls(this.camera, this.renderer.domElement);
            this.controls.enableDamping = true;
            this.controls.dampingFactor = 0.05;
            this.controls.maxDistance = 500;
            this.controls.minDistance = 10;
        }
    }
    
    startRenderLoop() {
        const render = (currentTime) => {
            this.animationFrameId = requestAnimationFrame(render);
            
            // Update performance metrics
            this.updatePerformanceMetrics(currentTime);
            
            // Update controls
            if (this.controls) {
                this.controls.update();
            }
            
            // Update animations
            this.updateAnimations(currentTime);
            
            // Update particle systems
            this.updateParticleSystems(currentTime);
            
            // Render scene
            const renderStart = performance.now();
            this.renderer.render(this.scene, this.camera);
            this.performance.renderTime = performance.now() - renderStart;
        };
        
        render(0);
    }
    
    updatePerformanceMetrics(currentTime) {
        this.performance.frameCount++;
        
        if (currentTime - this.performance.lastTime >= 1000) {
            this.performance.fps = this.performance.frameCount;
            this.performance.frameCount = 0;
            this.performance.lastTime = currentTime;
            
            // Emit performance event
            this.emitPerformanceUpdate();
        }
    }
    
    emitPerformanceUpdate() {
        const event = new CustomEvent('3d-performance-update', {
            detail: this.performance
        });
        window.dispatchEvent(event);
    }
    
    // ✨ 3D COMPONENT CREATION METHODS
    
    createQuantumCircuit(options = {}) {
        const group = new THREE.Group();
        
        // Create quantum wires
        const wireGeometry = new THREE.CylinderGeometry(0.1, 0.1, 20);
        const wireMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x00ff00,
            emissive: 0x002200 
        });
        
        for (let i = 0; i < 4; i++) {
            const wire = new THREE.Mesh(wireGeometry, wireMaterial);
            wire.rotation.z = Math.PI / 2;
            wire.position.y = i * 3 - 4.5;
            group.add(wire);
        }
        
        // Create quantum gates
        this.addQuantumGates(group);
        
        // Add to scene
        this.scene.add(group);
        this.objects.set('quantum-circuit', group);
        
        return group;
    }
    
    addQuantumGates(group) {
        const gateGeometry = new THREE.BoxGeometry(2, 2, 0.5);
        const gateMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x00ffff,
            transparent: true,
            opacity: 0.8 
        });
        
        // Hadamard gate
        const hGate = new THREE.Mesh(gateGeometry, gateMaterial);
        hGate.position.set(-5, 1.5, 0);
        group.add(hGate);
        
        // Pauli-X gate
        const xGate = new THREE.Mesh(gateGeometry, gateMaterial.clone());
        xGate.material.color.setHex(0xff00ff);
        xGate.position.set(0, -1.5, 0);
        group.add(xGate);
        
        // CNOT gate
        const cnotGeometry = new THREE.SphereGeometry(0.5);
        const cnotMaterial = new THREE.MeshPhongMaterial({ color: 0xffff00 });
        
        const control = new THREE.Mesh(cnotGeometry, cnotMaterial);
        control.position.set(5, 1.5, 0);
        group.add(control);
        
        const target = new THREE.Mesh(cnotGeometry, cnotMaterial);
        target.position.set(5, -1.5, 0);
        group.add(target);
        
        // Connection line
        const lineGeometry = new THREE.CylinderGeometry(0.05, 0.05, 3);
        const lineMaterial = new THREE.MeshPhongMaterial({ color: 0xffff00 });
        const connection = new THREE.Mesh(lineGeometry, lineMaterial);
        connection.position.set(5, 0, 0);
        group.add(connection);
    }
    
    createThreatMap(options = {}) {
        const group = new THREE.Group();
        
        // Create globe
        const globeGeometry = new THREE.SphereGeometry(15, 32, 16);
        const globeMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x004400,
            transparent: true,
            opacity: 0.3,
            wireframe: true 
        });
        
        const globe = new THREE.Mesh(globeGeometry, globeMaterial);
        group.add(globe);
        
        // Add threat indicators
        this.addThreatIndicators(group);
        
        // Add rotation animation
        this.animations.set('threat-map-rotation', {
            object: group,
            update: (time) => {
                group.rotation.y = time * 0.0005;
            }
        });
        
        this.scene.add(group);
        this.objects.set('threat-map', group);
        
        return group;
    }
    
    addThreatIndicators(group) {
        const threatGeometry = new THREE.SphereGeometry(0.5);
        const threatMaterials = [
            new THREE.MeshPhongMaterial({ color: 0xff0000, emissive: 0x440000 }), // High
            new THREE.MeshPhongMaterial({ color: 0xffaa00, emissive: 0x442200 }), // Medium
            new THREE.MeshPhongMaterial({ color: 0x00ff00, emissive: 0x004400 })  // Low
        ];
        
        // Generate random threat positions
        for (let i = 0; i < 20; i++) {
            const phi = Math.acos(-1 + (2 * i) / 20);
            const theta = Math.sqrt(20 * Math.PI) * phi;
            
            const x = 16 * Math.cos(theta) * Math.sin(phi);
            const y = 16 * Math.sin(theta) * Math.sin(phi);
            const z = 16 * Math.cos(phi);
            
            const severity = Math.floor(Math.random() * 3);
            const threat = new THREE.Mesh(threatGeometry, threatMaterials[severity]);
            threat.position.set(x, y, z);
            
            // Add pulsing animation
            this.animations.set(`threat-${i}`, {
                object: threat,
                update: (time) => {
                    const scale = 1 + 0.3 * Math.sin(time * 0.005 + i);
                    threat.scale.setScalar(scale);
                }
            });
            
            group.add(threat);
        }
    }
    
    createDataFlow(options = {}) {
        const particleCount = options.count || 1000;
        
        // Create particle system
        const geometry = new THREE.BufferGeometry();
        const positions = new Float32Array(particleCount * 3);
        const colors = new Float32Array(particleCount * 3);
        const velocities = new Float32Array(particleCount * 3);
        
        for (let i = 0; i < particleCount * 3; i += 3) {
            // Random positions
            positions[i] = (Math.random() - 0.5) * 100;
            positions[i + 1] = (Math.random() - 0.5) * 100;
            positions[i + 2] = (Math.random() - 0.5) * 100;
            
            // Matrix green colors
            colors[i] = 0;     // R
            colors[i + 1] = 1; // G
            colors[i + 2] = Math.random() * 0.5; // B
            
            // Random velocities
            velocities[i] = (Math.random() - 0.5) * 0.5;
            velocities[i + 1] = (Math.random() - 0.5) * 0.5;
            velocities[i + 2] = (Math.random() - 0.5) * 0.5;
        }
        
        geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
        geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));
        geometry.setAttribute('velocity', new THREE.BufferAttribute(velocities, 3));
        
        const material = new THREE.PointsMaterial({
            size: 2,
            vertexColors: true,
            transparent: true,
            opacity: 0.8,
            blending: THREE.AdditiveBlending
        });
        
        const particles = new THREE.Points(geometry, material);
        this.scene.add(particles);
        
        // Add to particle systems for animation
        this.particleSystems.set('data-flow', {
            object: particles,
            geometry: geometry,
            velocities: velocities
        });
        
        return particles;
    }
    
    createNeuralNetwork(options = {}) {
        const group = new THREE.Group();
        
        // Create nodes
        const nodeGeometry = new THREE.SphereGeometry(1);
        const nodeMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x00ffff,
            emissive: 0x002244 
        });
        
        const layers = [5, 8, 6, 3]; // Network topology
        const layerSpacing = 15;
        const nodeSpacing = 4;
        
        const nodes = [];
        
        layers.forEach((nodeCount, layerIndex) => {
            const layerNodes = [];
            
            for (let i = 0; i < nodeCount; i++) {
                const node = new THREE.Mesh(nodeGeometry, nodeMaterial.clone());
                
                const x = layerIndex * layerSpacing - (layers.length * layerSpacing) / 2;
                const y = i * nodeSpacing - (nodeCount * nodeSpacing) / 2;
                const z = 0;
                
                node.position.set(x, y, z);
                
                // Add pulsing animation
                this.animations.set(`node-${layerIndex}-${i}`, {
                    object: node,
                    update: (time) => {
                        const intensity = 0.5 + 0.5 * Math.sin(time * 0.003 + layerIndex + i);
                        node.material.emissive.setRGB(0, intensity * 0.5, intensity);
                    }
                });
                
                group.add(node);
                layerNodes.push(node);
            }
            
            nodes.push(layerNodes);
        });
        
        // Create connections
        this.createNeuralConnections(group, nodes);
        
        this.scene.add(group);
        this.objects.set('neural-network', group);
        
        return group;
    }
    
    createNeuralConnections(group, nodes) {
        const lineMaterial = new THREE.LineBasicMaterial({ 
            color: 0x00ff00,
            transparent: true,
            opacity: 0.3 
        });
        
        for (let i = 0; i < nodes.length - 1; i++) {
            const currentLayer = nodes[i];
            const nextLayer = nodes[i + 1];
            
            currentLayer.forEach(currentNode => {
                nextLayer.forEach(nextNode => {
                    const geometry = new THREE.BufferGeometry().setFromPoints([
                        currentNode.position,
                        nextNode.position
                    ]);
                    
                    const line = new THREE.Line(geometry, lineMaterial);
                    group.add(line);
                });
            });
        }
    }
    
    // 🎮 ANIMATION SYSTEM
    
    updateAnimations(currentTime) {
        this.animations.forEach((animation, key) => {
            try {
                animation.update(currentTime);
            } catch (error) {
                console.error(`Animation error for ${key}:`, error);
                this.animations.delete(key);
            }
        });
    }
    
    updateParticleSystems(currentTime) {
        this.particleSystems.forEach((system, key) => {
            try {
                this.updateParticleSystem(system, currentTime);
            } catch (error) {
                console.error(`Particle system error for ${key}:`, error);
                this.particleSystems.delete(key);
            }
        });
    }
    
    updateParticleSystem(system, currentTime) {
        const positions = system.geometry.attributes.position.array;
        const velocities = system.velocities;
        
        for (let i = 0; i < positions.length; i += 3) {
            // Update positions based on velocities
            positions[i] += velocities[i];
            positions[i + 1] += velocities[i + 1];
            positions[i + 2] += velocities[i + 2];
            
            // Wrap around bounds
            if (Math.abs(positions[i]) > 50) velocities[i] *= -1;
            if (Math.abs(positions[i + 1]) > 50) velocities[i + 1] *= -1;
            if (Math.abs(positions[i + 2]) > 50) velocities[i + 2] *= -1;
        }
        
        system.geometry.attributes.position.needsUpdate = true;
    }
    
    // 🎛️ CONTROL METHODS
    
    enableInteractivity() {
        if (this.renderer) {
            this.renderer.domElement.style.pointerEvents = 'auto';
        }
    }
    
    disableInteractivity() {
        if (this.renderer) {
            this.renderer.domElement.style.pointerEvents = 'none';
        }
    }
    
    setOpacity(opacity) {
        if (this.renderer) {
            this.renderer.domElement.style.opacity = opacity;
        }
    }
    
    resize() {
        if (!this.isInitialized) return;
        
        const width = window.innerWidth;
        const height = window.innerHeight;
        
        this.camera.aspect = width / height;
        this.camera.updateProjectionMatrix();
        this.renderer.setSize(width, height);
    }
    
    // 🧹 CLEANUP
    
    dispose() {
        if (this.animationFrameId) {
            cancelAnimationFrame(this.animationFrameId);
        }
        
        // Dispose of Three.js objects
        this.objects.forEach(object => {
            this.scene.remove(object);
            this.disposeObject(object);
        });
        
        this.particleSystems.forEach(system => {
            this.scene.remove(system.object);
            this.disposeObject(system.object);
        });
        
        if (this.renderer) {
            this.renderer.dispose();
        }
        
        console.log('🧹 Advanced 3D Engine disposed');
    }
    
    disposeObject(object) {
        if (object.geometry) object.geometry.dispose();
        if (object.material) {
            if (Array.isArray(object.material)) {
                object.material.forEach(mat => mat.dispose());
            } else {
                object.material.dispose();
            }
        }
    }
    
    // 🔄 FALLBACK TO 2D CANVAS
    
    fallbackToCanvas2D() {
        console.log('🔄 Falling back to 2D Canvas rendering...');
        
        const canvas = document.createElement('canvas');
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
        canvas.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100vw;
            height: 100vh;
            pointer-events: none;
            z-index: -1;
            opacity: 0.8;
        `;
        
        const container = document.getElementById('advanced-3d-container') || 
                          this.createContainer();
        container.appendChild(canvas);
        
        // Simple 2D effects
        this.render2DEffects(canvas);
    }
    
    render2DEffects(canvas) {
        const ctx = canvas.getContext('2d');
        const particles = [];
        
        // Initialize particles
        for (let i = 0; i < 50; i++) {
            particles.push({
                x: Math.random() * canvas.width,
                y: Math.random() * canvas.height,
                vx: (Math.random() - 0.5) * 2,
                vy: (Math.random() - 0.5) * 2,
                size: Math.random() * 3 + 1
            });
        }
        
        const animate = () => {
            ctx.fillStyle = 'rgba(0, 0, 0, 0.1)';
            ctx.fillRect(0, 0, canvas.width, canvas.height);
            
            ctx.fillStyle = '#00ff00';
            particles.forEach(particle => {
                particle.x += particle.vx;
                particle.y += particle.vy;
                
                if (particle.x < 0 || particle.x > canvas.width) particle.vx *= -1;
                if (particle.y < 0 || particle.y > canvas.height) particle.vy *= -1;
                
                ctx.beginPath();
                ctx.arc(particle.x, particle.y, particle.size, 0, Math.PI * 2);
                ctx.fill();
            });
            
            requestAnimationFrame(animate);
        };
        
        animate();
    }
    
    // 📊 PUBLIC API
    
    getPerformanceMetrics() {
        return { ...this.performance };
    }
    
    getObjectCount() {
        return this.objects.size + this.particleSystems.size;
    }
    
    toggleObject(name, visible) {
        const object = this.objects.get(name);
        if (object) {
            object.visible = visible;
        }
    }
    
    initializeDefaultComponents() {
        // Create default 3D components
        this.createDataFlow({ count: 500 });
        
        // Add window resize handler
        window.addEventListener('resize', () => this.resize());
        
        // Add performance monitoring
        window.addEventListener('3d-performance-update', (event) => {
            console.log(`🎮 3D Engine Performance: ${event.detail.fps} FPS, ${event.detail.renderTime.toFixed(2)}ms render time`);
        });
    }
}

// Initialize the 3D engine
window.advanced3DEngine = new Advanced3DEngine();

// Export for module systems
if (typeof module !== 'undefined' && module.exports) {
    module.exports = Advanced3DEngine;
} 