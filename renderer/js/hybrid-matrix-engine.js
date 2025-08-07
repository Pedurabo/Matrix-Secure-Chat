/**
 * ===================================================================
 * SECURE CHAT AI - HYBRID MATRIX ENGINE
 * Three.js (3D UI) + PixiJS (2D Raining Code) Integration
 * GPU-accelerated rendering with optimal performance
 * ===================================================================
 */

import * as THREE from 'three';
import * as PIXI from 'pixi.js';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';

class HybridMatrixEngine {
    constructor(container) {
        this.container = container;
        
        // Three.js components (3D UI)
        this.threeScene = null;
        this.threeCamera = null;
        this.threeRenderer = null;
        this.composer = null;
        
        // PixiJS components (2D Effects)
        this.pixiApp = null;
        this.pixiContainer = null;
        this.codeRainSystem = null;
        
        // Matrix elements
        this.hologramPanels = [];
        this.neuralNetwork = null;
        this.dataStreams = [];
        
        // Animation
        this.time = 0;
        this.animationId = null;
        
        // Configuration
        this.config = {
            pixi: {
                antialias: true,
                transparent: true,
                resolution: window.devicePixelRatio || 1,
                autoDensity: true,
                backgroundColor: 0x000000,
                backgroundAlpha: 0
            },
            codeRain: {
                columns: 120,
                speed: { min: 0.5, max: 3.0 },
                chars: '01アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲンABCDEFGHIJKLMNOPQRSTUVWXYZ',
                colors: {
                    head: 0xFFFFFF,
                    body: 0x00FF41,
                    tail: 0x008F11,
                    background: 0x003300
                },
                trailLength: 20,
                spawnRate: 0.98,
                glitchChance: 0.005
            },
            three: {
                camera: {
                    fov: 75,
                    near: 0.1,
                    far: 1000,
                    position: { x: 0, y: 0, z: 5 }
                },
                effects: {
                    bloom: {
                        strength: 1.2,
                        radius: 0.4,
                        threshold: 0.85
                    }
                }
            }
        };
        
        this.init();
    }

    async init() {
        await this.createPixiApp();
        this.createThreeScene();
        this.createRainingCodeSystem();
        this.create3DElements();
        this.setupLayering();
        this.setupEventListeners();
        this.animate();
        
        console.log('🎮 Hybrid Matrix Engine initialized - PixiJS + Three.js');
    }

    async createPixiApp() {
        // Create PixiJS application for 2D effects
        this.pixiApp = new PIXI.Application({
            width: this.container.clientWidth,
            height: this.container.clientHeight,
            ...this.config.pixi
        });
        
        // Add PixiJS canvas as background layer
        this.pixiApp.view.style.position = 'absolute';
        this.pixiApp.view.style.top = '0';
        this.pixiApp.view.style.left = '0';
        this.pixiApp.view.style.zIndex = '1';
        this.container.appendChild(this.pixiApp.view);
        
        this.pixiContainer = new PIXI.Container();
        this.pixiApp.stage.addChild(this.pixiContainer);
    }

    createThreeScene() {
        // Create Three.js scene for 3D UI elements
        this.threeScene = new THREE.Scene();
        this.threeScene.background = null; // Transparent to show PixiJS behind
        
        // Camera
        const aspect = this.container.clientWidth / this.container.clientHeight;
        this.threeCamera = new THREE.PerspectiveCamera(
            this.config.three.camera.fov,
            aspect,
            this.config.three.camera.near,
            this.config.three.camera.far
        );
        this.threeCamera.position.set(
            this.config.three.camera.position.x,
            this.config.three.camera.position.y,
            this.config.three.camera.position.z
        );
        
        // Renderer
        this.threeRenderer = new THREE.WebGLRenderer({
            antialias: true,
            alpha: true,
            powerPreference: 'high-performance'
        });
        this.threeRenderer.setSize(this.container.clientWidth, this.container.clientHeight);
        this.threeRenderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        this.threeRenderer.shadowMap.enabled = true;
        this.threeRenderer.shadowMap.type = THREE.PCFSoftShadowMap;
        
        // Position Three.js canvas on top of PixiJS
        this.threeRenderer.domElement.style.position = 'absolute';
        this.threeRenderer.domElement.style.top = '0';
        this.threeRenderer.domElement.style.left = '0';
        this.threeRenderer.domElement.style.zIndex = '2';
        this.threeRenderer.domElement.style.pointerEvents = 'none';
        this.container.appendChild(this.threeRenderer.domElement);
        
        // Lights
        this.createLights();
        
        // Post-processing
        this.createPostProcessing();
    }

    createLights() {
        const ambientLight = new THREE.AmbientLight(0x004400, 0.2);
        this.threeScene.add(ambientLight);

        const directionalLight = new THREE.DirectionalLight(0x00ff41, 0.8);
        directionalLight.position.set(0, 10, 5);
        this.threeScene.add(directionalLight);
    }

    createPostProcessing() {
        this.composer = new EffectComposer(this.threeRenderer);
        
        const renderPass = new RenderPass(this.threeScene, this.threeCamera);
        this.composer.addPass(renderPass);
        
        const bloomPass = new UnrealBloomPass(
            new THREE.Vector2(this.container.clientWidth, this.container.clientHeight),
            this.config.three.effects.bloom.strength,
            this.config.three.effects.bloom.radius,
            this.config.three.effects.bloom.threshold
        );
        this.composer.addPass(bloomPass);
    }

    createRainingCodeSystem() {
        this.codeRainSystem = new CodeRainSystem(this.pixiApp, this.config.codeRain);
        this.pixiContainer.addChild(this.codeRainSystem.container);
    }

    create3DElements() {
        this.createHologramPanels();
        this.createNeuralNetwork();
        this.createDataStreams();
    }

    createHologramPanels() {
        // Main chat panel
        const chatPanelGeometry = new THREE.PlaneGeometry(6, 4);
        const chatPanelMaterial = new THREE.MeshPhongMaterial({
            color: 0x00ff41,
            transparent: true,
            opacity: 0.08,
            side: THREE.DoubleSide
        });
        
        const chatPanel = new THREE.Mesh(chatPanelGeometry, chatPanelMaterial);
        chatPanel.position.set(0, 0, -3);
        chatPanel.name = 'chatPanel';
        this.threeScene.add(chatPanel);
        
        // Hologram frame
        const frameGeometry = new THREE.EdgesGeometry(chatPanelGeometry);
        const frameMaterial = new THREE.LineBasicMaterial({
            color: 0x00ff41,
            linewidth: 2,
            transparent: true,
            opacity: 0.6
        });
        const frame = new THREE.LineSegments(frameGeometry, frameMaterial);
        frame.position.copy(chatPanel.position);
        this.threeScene.add(frame);
        
        this.hologramPanels.push({ panel: chatPanel, frame: frame, type: 'main' });
        
        // Side panels for metrics
        this.createSidePanels();
    }

    createSidePanels() {
        const panelConfigs = [
            { position: [-8, 2, -2], color: 0x0088ff, label: 'System' },
            { position: [-8, 0, -2], color: 0xff8800, label: 'AI' },
            { position: [-8, -2, -2], color: 0x8800ff, label: 'Security' },
            { position: [8, 2, -2], color: 0x00ff88, label: 'Network' },
            { position: [8, 0, -2], color: 0xff0088, label: 'Performance' },
            { position: [8, -2, -2], color: 0x88ff00, label: 'Users' }
        ];
        
        panelConfigs.forEach((config, index) => {
            const geometry = new THREE.PlaneGeometry(2, 1.5);
            const material = new THREE.MeshPhongMaterial({
                color: config.color,
                transparent: true,
                opacity: 0.1,
                side: THREE.DoubleSide
            });
            
            const panel = new THREE.Mesh(geometry, material);
            panel.position.set(...config.position);
            panel.rotation.y = config.position[0] > 0 ? -Math.PI * 0.2 : Math.PI * 0.2;
            
            const frame = new THREE.LineSegments(
                new THREE.EdgesGeometry(geometry),
                new THREE.LineBasicMaterial({ 
                    color: config.color,
                    transparent: true,
                    opacity: 0.8 
                })
            );
            frame.position.copy(panel.position);
            frame.rotation.copy(panel.rotation);
            
            this.threeScene.add(panel);
            this.threeScene.add(frame);
            
            this.hologramPanels.push({ 
                panel, 
                frame, 
                type: 'metric',
                label: config.label,
                baseColor: config.color 
            });
        });
    }

    createNeuralNetwork() {
        const nodes = [];
        const connections = [];
        
        // Create network nodes
        for (let i = 0; i < 30; i++) {
            const nodeGeometry = new THREE.SphereGeometry(0.03, 6, 6);
            const nodeMaterial = new THREE.MeshPhongMaterial({
                color: 0x00ff41,
                emissive: 0x002200,
                transparent: true,
                opacity: 0.8
            });
            
            const node = new THREE.Mesh(nodeGeometry, nodeMaterial);
            node.position.set(
                (Math.random() - 0.5) * 10,
                (Math.random() - 0.5) * 6,
                (Math.random() - 0.5) * 4 - 4
            );
            
            nodes.push(node);
            this.threeScene.add(node);
        }
        
        // Create connections
        for (let i = 0; i < nodes.length; i++) {
            for (let j = i + 1; j < nodes.length; j++) {
                if (Math.random() < 0.25) {
                    const geometry = new THREE.BufferGeometry().setFromPoints([
                        nodes[i].position,
                        nodes[j].position
                    ]);
                    
                    const material = new THREE.LineBasicMaterial({
                        color: 0x004400,
                        transparent: true,
                        opacity: 0.2
                    });
                    
                    const line = new THREE.Line(geometry, material);
                    connections.push(line);
                    this.threeScene.add(line);
                }
            }
        }
        
        this.neuralNetwork = { nodes, connections };
    }

    createDataStreams() {
        for (let i = 0; i < 8; i++) {
            const points = [];
            const numPoints = 15;
            
            for (let j = 0; j < numPoints; j++) {
                points.push(new THREE.Vector3(
                    Math.sin(j * 0.4 + i) * 3,
                    j * 0.3 - 3,
                    Math.cos(j * 0.4 + i) * 3 - 6
                ));
            }
            
            const geometry = new THREE.BufferGeometry().setFromPoints(points);
            const material = new THREE.LineBasicMaterial({
                color: 0x0088ff,
                transparent: true,
                opacity: 0.4
            });
            
            const dataStream = new THREE.Line(geometry, material);
            
            this.dataStreams.push({
                stream: dataStream,
                speed: Math.random() * 0.01 + 0.005,
                phase: Math.random() * Math.PI * 2
            });
            
            this.threeScene.add(dataStream);
        }
    }

    setupLayering() {
        // Ensure proper layering
        this.pixiApp.view.style.zIndex = '1'; // Background layer
        this.threeRenderer.domElement.style.zIndex = '2'; // 3D UI layer
        
        // Make Three.js canvas interactive for UI elements
        this.threeRenderer.domElement.style.pointerEvents = 'auto';
    }

    animate() {
        this.animationId = requestAnimationFrame(() => this.animate());
        
        this.time += 0.016;
        
        // Update PixiJS raining code
        this.codeRainSystem.update(this.time);
        
        // Update Three.js elements
        this.updateHologramPanels();
        this.updateNeuralNetwork();
        this.updateDataStreams();
        this.updateCamera();
        
        // Render
        this.composer.render();
    }

    updateHologramPanels() {
        this.hologramPanels.forEach((panel, index) => {
            if (panel.type === 'main') {
                // Main panel gentle floating
                panel.panel.position.y = Math.sin(this.time * 0.3) * 0.1;
                panel.frame.position.y = panel.panel.position.y;
            } else if (panel.type === 'metric') {
                // Metric panels pulse
                const pulse = Math.sin(this.time * 2 + index) * 0.1;
                panel.panel.rotation.x = pulse * 0.1;
                panel.frame.rotation.x = panel.panel.rotation.x;
                
                // Opacity variation
                const opacity = 0.1 + Math.sin(this.time + index) * 0.05;
                panel.panel.material.opacity = Math.max(0.05, opacity);
            }
        });
    }

    updateNeuralNetwork() {
        if (!this.neuralNetwork) return;
        
        this.neuralNetwork.nodes.forEach((node, index) => {
            const pulse = Math.sin(this.time * 3 + index) * 0.3 + 1;
            node.scale.setScalar(pulse);
            
            // Random activation
            if (Math.random() < 0.01) {
                node.material.emissive.setHex(0x00ff41);
                setTimeout(() => {
                    node.material.emissive.setHex(0x002200);
                }, 150);
            }
        });
        
        this.neuralNetwork.connections.forEach((connection, index) => {
            const opacity = Math.sin(this.time * 2 + index) * 0.15 + 0.2;
            connection.material.opacity = Math.max(0.05, opacity);
        });
    }

    updateDataStreams() {
        this.dataStreams.forEach(stream => {
            stream.stream.rotation.y += stream.speed;
            
            const positions = stream.stream.geometry.attributes.position.array;
            for (let i = 0; i < positions.length; i += 3) {
                positions[i + 1] += stream.speed * 20;
                if (positions[i + 1] > 3) {
                    positions[i + 1] = -6;
                }
            }
            stream.stream.geometry.attributes.position.needsUpdate = true;
        });
    }

    updateCamera() {
        // Subtle camera movement
        this.threeCamera.position.x = Math.sin(this.time * 0.1) * 0.3;
        this.threeCamera.position.y = Math.cos(this.time * 0.08) * 0.2;
        this.threeCamera.lookAt(0, 0, -3);
    }

    setupEventListeners() {
        window.addEventListener('resize', () => this.onWindowResize());
        
        // Mouse parallax effect
        document.addEventListener('mousemove', (event) => {
            const mouseX = (event.clientX / window.innerWidth) * 2 - 1;
            const mouseY = -(event.clientY / window.innerHeight) * 2 + 1;
            
            // Apply to camera
            this.threeCamera.position.x += (mouseX * 0.3 - this.threeCamera.position.x) * 0.02;
            this.threeCamera.position.y += (mouseY * 0.2 - this.threeCamera.position.y) * 0.02;
            
            // Apply to code rain
            this.codeRainSystem.setWindEffect(mouseX * 0.1, mouseY * 0.05);
        });
    }

    onWindowResize() {
        const width = this.container.clientWidth;
        const height = this.container.clientHeight;
        
        // Resize PixiJS
        this.pixiApp.renderer.resize(width, height);
        this.codeRainSystem.resize(width, height);
        
        // Resize Three.js
        this.threeCamera.aspect = width / height;
        this.threeCamera.updateProjectionMatrix();
        this.threeRenderer.setSize(width, height);
        this.composer.setSize(width, height);
    }

    // Public API methods
    addChatMessage(message, isUser = false) {
        // Trigger effects in both systems
        this.codeRainSystem.addMessageEffect(message, isUser);
        
        // 3D text effect (simplified)
        if (this.hologramPanels.length > 0) {
            const mainPanel = this.hologramPanels.find(p => p.type === 'main');
            if (mainPanel) {
                const originalOpacity = mainPanel.frame.material.opacity;
                mainPanel.frame.material.opacity = 1.0;
                setTimeout(() => {
                    mainPanel.frame.material.opacity = originalOpacity;
                }, 300);
            }
        }
    }

    setAIThinking(thinking) {
        this.codeRainSystem.setIntensity(thinking ? 1.5 : 1.0);
        
        if (this.neuralNetwork) {
            this.neuralNetwork.nodes.forEach(node => {
                node.material.emissive.setHex(thinking ? 0x00ff41 : 0x002200);
            });
        }
    }

    updateMetrics(metrics) {
        // Update metric panels
        this.hologramPanels.forEach((panel, index) => {
            if (panel.type === 'metric') {
                const metricKeys = Object.keys(metrics);
                const metricIndex = index - 1; // Subtract 1 for main panel
                if (metricKeys[metricIndex]) {
                    const value = metrics[metricKeys[metricIndex]] || 0;
                    const intensity = Math.min(value / 100, 1);
                    panel.panel.material.opacity = 0.1 + intensity * 0.4;
                    panel.frame.material.opacity = 0.8 + intensity * 0.2;
                }
            }
        });
        
        // Update code rain based on metrics
        const avgMetric = Object.values(metrics).reduce((a, b) => a + b, 0) / Object.values(metrics).length;
        this.codeRainSystem.setMetricIntensity(avgMetric / 100);
    }

    destroy() {
        if (this.animationId) {
            cancelAnimationFrame(this.animationId);
        }
        
        // Destroy PixiJS
        this.pixiApp.destroy(true, true);
        
        // Destroy Three.js
        this.threeScene.traverse((object) => {
            if (object.geometry) object.geometry.dispose();
            if (object.material) {
                if (Array.isArray(object.material)) {
                    object.material.forEach(material => material.dispose());
                } else {
                    object.material.dispose();
                }
            }
        });
        
        this.threeRenderer.dispose();
        this.composer.dispose();
        
        console.log('🎮 Hybrid Matrix Engine destroyed');
    }
}

// High-performance code rain system using PixiJS
class CodeRainSystem {
    constructor(app, config) {
        this.app = app;
        this.config = config;
        this.container = new PIXI.Container();
        this.columns = [];
        this.particles = new PIXI.ParticleContainer(10000, {
            scale: true,
            position: true,
            rotation: false,
            uvs: false,
            alpha: true
        });
        
        this.windX = 0;
        this.windY = 0;
        this.intensity = 1.0;
        this.metricIntensity = 1.0;
        
        this.container.addChild(this.particles);
        this.init();
    }

    init() {
        this.createCharTextures();
        this.createColumns();
    }

    createCharTextures() {
        this.charTextures = {};
        const chars = this.config.chars.split('');
        
        chars.forEach(char => {
            const canvas = document.createElement('canvas');
            canvas.width = 32;
            canvas.height = 32;
            const ctx = canvas.getContext('2d');
            
            ctx.fillStyle = '#00ff41';
            ctx.font = 'bold 24px monospace';
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.fillText(char, 16, 16);
            
            this.charTextures[char] = PIXI.Texture.from(canvas);
        });
    }

    createColumns() {
        const columnWidth = this.app.screen.width / this.config.columns;
        
        for (let i = 0; i < this.config.columns; i++) {
            const column = {
                x: i * columnWidth,
                drops: [],
                nextDrop: Math.random() * 100
            };
            
            this.columns.push(column);
        }
    }

    update(time) {
        this.updateColumns(time);
        this.updateParticles(time);
    }

    updateColumns(time) {
        this.columns.forEach((column, columnIndex) => {
            // Spawn new drops
            if (Math.random() > this.config.spawnRate * this.intensity) {
                if (column.drops.length < this.config.trailLength) {
                    this.spawnDrop(column, columnIndex);
                }
            }
            
            // Update existing drops
            column.drops.forEach((drop, dropIndex) => {
                drop.y += drop.speed * this.intensity * this.metricIntensity;
                drop.age++;
                
                // Wind effect
                drop.x += this.windX;
                
                // Update sprite
                if (drop.sprite) {
                    drop.sprite.x = drop.x;
                    drop.sprite.y = drop.y;
                    
                    // Fade tail
                    const fadeRatio = dropIndex / column.drops.length;
                    drop.sprite.alpha = (1 - fadeRatio) * 0.8;
                    
                    // Head character is brighter
                    if (dropIndex === 0) {
                        drop.sprite.tint = this.config.colors.head;
                        drop.sprite.alpha = 1.0;
                    } else {
                        drop.sprite.tint = this.config.colors.body;
                    }
                }
                
                // Remove if off screen
                if (drop.y > this.app.screen.height + 50) {
                    if (drop.sprite) {
                        this.particles.removeChild(drop.sprite);
                    }
                    column.drops.splice(dropIndex, 1);
                }
            });
        });
    }

    spawnDrop(column, columnIndex) {
        const chars = this.config.chars.split('');
        const char = chars[Math.floor(Math.random() * chars.length)];
        const texture = this.charTextures[char];
        
        if (texture) {
            const sprite = new PIXI.Sprite(texture);
            sprite.x = column.x + Math.random() * 10 - 5;
            sprite.y = -20;
            sprite.scale.set(0.5 + Math.random() * 0.5);
            
            const drop = {
                sprite: sprite,
                x: sprite.x,
                y: sprite.y,
                speed: this.config.speed.min + Math.random() * (this.config.speed.max - this.config.speed.min),
                char: char,
                age: 0
            };
            
            this.particles.addChild(sprite);
            column.drops.unshift(drop); // Add to front (head of trail)
        }
    }

    updateParticles(time) {
        // Glitch effect
        if (Math.random() < this.config.glitchChance) {
            this.applyGlitchEffect();
        }
    }

    applyGlitchEffect() {
        // Random column gets glitch effect
        const randomColumn = this.columns[Math.floor(Math.random() * this.columns.length)];
        
        randomColumn.drops.forEach(drop => {
            if (drop.sprite && Math.random() < 0.3) {
                drop.sprite.x += (Math.random() - 0.5) * 20;
                drop.sprite.tint = Math.random() > 0.5 ? 0xff0000 : 0x0000ff;
                
                setTimeout(() => {
                    drop.sprite.tint = this.config.colors.body;
                }, 100);
            }
        });
    }

    setWindEffect(x, y) {
        this.windX = x;
        this.windY = y;
    }

    setIntensity(intensity) {
        this.intensity = intensity;
    }

    setMetricIntensity(intensity) {
        this.metricIntensity = Math.max(0.1, intensity);
    }

    addMessageEffect(message, isUser) {
        // Create burst effect
        const burstColumns = Math.min(10, this.columns.length);
        const startColumn = Math.floor(Math.random() * (this.columns.length - burstColumns));
        
        for (let i = 0; i < burstColumns; i++) {
            const column = this.columns[startColumn + i];
            for (let j = 0; j < 5; j++) {
                setTimeout(() => {
                    this.spawnDrop(column, startColumn + i);
                }, j * 50);
            }
        }
    }

    resize(width, height) {
        // Recalculate column positions
        const columnWidth = width / this.config.columns;
        this.columns.forEach((column, index) => {
            column.x = index * columnWidth;
        });
    }
}

export default HybridMatrixEngine; 