/**
 * ===================================================================
 * SECURE CHAT AI - MATRIX 3D ENGINE
 * Three.js-based immersive UI with GPU-accelerated rendering
 * Matrix-style environment with raining code effects
 * ===================================================================
 */

import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { FilmPass } from 'three/examples/jsm/postprocessing/FilmPass.js';
import { ShaderPass } from 'three/examples/jsm/postprocessing/ShaderPass.js';
import { FXAAShader } from 'three/examples/jsm/shaders/FXAAShader.js';

class Matrix3DEngine {
    constructor(container) {
        this.container = container;
        this.scene = null;
        this.camera = null;
        this.renderer = null;
        this.composer = null;
        
        // Matrix elements
        this.rainingCode = [];
        this.hologramPanels = [];
        this.neuralNetwork = null;
        this.dataStreams = [];
        
        // Animation parameters
        this.time = 0;
        this.animationId = null;
        
        // Configuration
        this.config = {
            codeRain: {
                columns: 80,
                speed: 0.05,
                density: 0.95,
                chars: '01アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲンABCDEFGHIJKLMNOPQRSTUVWXYZ',
                colors: {
                    primary: '#00ff41',
                    secondary: '#008f11',
                    highlight: '#ffffff'
                }
            },
            camera: {
                fov: 75,
                near: 0.1,
                far: 1000,
                position: { x: 0, y: 0, z: 5 }
            },
            effects: {
                bloom: {
                    strength: 1.5,
                    radius: 0.4,
                    threshold: 0.85
                },
                film: {
                    intensity: 0.35,
                    grayscale: false
                }
            }
        };
        
        this.init();
    }

    init() {
        this.createScene();
        this.createCamera();
        this.createRenderer();
        this.createLights();
        this.createMatrixEnvironment();
        this.createPostProcessing();
        this.setupEventListeners();
        this.animate();
        
        console.log('🎬 Matrix 3D Engine initialized with GPU acceleration');
    }

    createScene() {
        this.scene = new THREE.Scene();
        this.scene.background = new THREE.Color(0x000000);
        this.scene.fog = new THREE.Fog(0x000000, 10, 50);
    }

    createCamera() {
        const aspect = this.container.clientWidth / this.container.clientHeight;
        this.camera = new THREE.PerspectiveCamera(
            this.config.camera.fov,
            aspect,
            this.config.camera.near,
            this.config.camera.far
        );
        
        this.camera.position.set(
            this.config.camera.position.x,
            this.config.camera.position.y,
            this.config.camera.position.z
        );
    }

    createRenderer() {
        this.renderer = new THREE.WebGLRenderer({
            antialias: true,
            alpha: true,
            powerPreference: 'high-performance'
        });
        
        this.renderer.setSize(this.container.clientWidth, this.container.clientHeight);
        this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        this.renderer.shadowMap.enabled = true;
        this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
        this.renderer.outputEncoding = THREE.sRGBEncoding;
        this.renderer.toneMapping = THREE.ReinhardToneMapping;
        this.renderer.toneMappingExposure = 1.2;
        
        this.container.appendChild(this.renderer.domElement);
    }

    createLights() {
        // Ambient light for overall illumination
        const ambientLight = new THREE.AmbientLight(0x004400, 0.3);
        this.scene.add(ambientLight);

        // Directional light for matrix effect
        const directionalLight = new THREE.DirectionalLight(0x00ff41, 1);
        directionalLight.position.set(0, 10, 5);
        directionalLight.castShadow = true;
        directionalLight.shadow.mapSize.width = 2048;
        directionalLight.shadow.mapSize.height = 2048;
        this.scene.add(directionalLight);

        // Point lights for dramatic effect
        const pointLight1 = new THREE.PointLight(0x00ff41, 0.8, 20);
        pointLight1.position.set(-5, 5, 2);
        this.scene.add(pointLight1);

        const pointLight2 = new THREE.PointLight(0x0088ff, 0.6, 15);
        pointLight2.position.set(5, -3, 1);
        this.scene.add(pointLight2);
    }

    createMatrixEnvironment() {
        this.createRainingCode();
        this.createHologramPanels();
        this.createNeuralNetwork();
        this.createDataStreams();
        this.createMatrixGrid();
    }

    createRainingCode() {
        const geometry = new THREE.PlaneGeometry(0.1, 0.2);
        
        for (let i = 0; i < this.config.codeRain.columns; i++) {
            const column = [];
            const x = (i - this.config.codeRain.columns / 2) * 0.2;
            
            for (let j = 0; j < 50; j++) {
                // Create character texture
                const canvas = document.createElement('canvas');
                canvas.width = 64;
                canvas.height = 64;
                const ctx = canvas.getContext('2d');
                
                const char = this.getRandomChar();
                const opacity = Math.random() * 0.8 + 0.2;
                const isHighlight = Math.random() < 0.1;
                
                ctx.fillStyle = isHighlight ? 
                    this.config.codeRain.colors.highlight : 
                    this.config.codeRain.colors.primary;
                ctx.font = 'bold 48px monospace';
                ctx.textAlign = 'center';
                ctx.fillText(char, 32, 48);
                
                const texture = new THREE.CanvasTexture(canvas);
                const material = new THREE.MeshBasicMaterial({
                    map: texture,
                    transparent: true,
                    opacity: opacity,
                    blending: THREE.AdditiveBlending
                });
                
                const mesh = new THREE.Mesh(geometry, material);
                mesh.position.set(x, (j - 25) * 0.3, Math.random() * 2 - 1);
                
                column.push({
                    mesh: mesh,
                    char: char,
                    speed: Math.random() * 0.02 + 0.01,
                    opacity: opacity,
                    isHighlight: isHighlight
                });
                
                this.scene.add(mesh);
            }
            
            this.rainingCode.push(column);
        }
    }

    createHologramPanels() {
        // Chat panel hologram
        const chatPanelGeometry = new THREE.PlaneGeometry(4, 3);
        const chatPanelMaterial = new THREE.MeshPhongMaterial({
            color: 0x00ff41,
            transparent: true,
            opacity: 0.1,
            side: THREE.DoubleSide,
            wireframe: false
        });
        
        const chatPanel = new THREE.Mesh(chatPanelGeometry, chatPanelMaterial);
        chatPanel.position.set(0, 0, -2);
        chatPanel.name = 'chatPanel';
        this.scene.add(chatPanel);
        
        // Create hologram frame
        const frameGeometry = new THREE.EdgesGeometry(chatPanelGeometry);
        const frameMaterial = new THREE.LineBasicMaterial({
            color: 0x00ff41,
            linewidth: 2
        });
        const frame = new THREE.LineSegments(frameGeometry, frameMaterial);
        frame.position.copy(chatPanel.position);
        this.scene.add(frame);
        
        this.hologramPanels.push({ panel: chatPanel, frame: frame });
        
        // Status panels
        for (let i = 0; i < 3; i++) {
            const statusGeometry = new THREE.PlaneGeometry(1.5, 1);
            const statusMaterial = new THREE.MeshPhongMaterial({
                color: new THREE.Color().setHSL(i * 0.3, 0.8, 0.5),
                transparent: true,
                opacity: 0.15,
                side: THREE.DoubleSide
            });
            
            const statusPanel = new THREE.Mesh(statusGeometry, statusMaterial);
            statusPanel.position.set(-6 + i * 3, 2, -1);
            statusPanel.rotation.y = Math.PI * 0.1;
            
            const statusFrame = new THREE.LineSegments(
                new THREE.EdgesGeometry(statusGeometry),
                new THREE.LineBasicMaterial({ color: 0x0088ff })
            );
            statusFrame.position.copy(statusPanel.position);
            statusFrame.rotation.copy(statusPanel.rotation);
            
            this.scene.add(statusPanel);
            this.scene.add(statusFrame);
            
            this.hologramPanels.push({ 
                panel: statusPanel, 
                frame: statusFrame, 
                type: 'status',
                index: i 
            });
        }
    }

    createNeuralNetwork() {
        const nodes = [];
        const connections = [];
        
        // Create neural network nodes
        for (let i = 0; i < 20; i++) {
            const nodeGeometry = new THREE.SphereGeometry(0.05, 8, 8);
            const nodeMaterial = new THREE.MeshPhongMaterial({
                color: 0x00ff41,
                emissive: 0x004400,
                transparent: true,
                opacity: 0.8
            });
            
            const node = new THREE.Mesh(nodeGeometry, nodeMaterial);
            node.position.set(
                (Math.random() - 0.5) * 8,
                (Math.random() - 0.5) * 6,
                (Math.random() - 0.5) * 4 - 3
            );
            
            nodes.push(node);
            this.scene.add(node);
        }
        
        // Create connections between nodes
        for (let i = 0; i < nodes.length; i++) {
            for (let j = i + 1; j < nodes.length; j++) {
                if (Math.random() < 0.3) { // 30% chance of connection
                    const geometry = new THREE.BufferGeometry().setFromPoints([
                        nodes[i].position,
                        nodes[j].position
                    ]);
                    
                    const material = new THREE.LineBasicMaterial({
                        color: 0x004400,
                        transparent: true,
                        opacity: 0.3
                    });
                    
                    const line = new THREE.Line(geometry, material);
                    connections.push(line);
                    this.scene.add(line);
                }
            }
        }
        
        this.neuralNetwork = { nodes, connections };
    }

    createDataStreams() {
        for (let i = 0; i < 10; i++) {
            const points = [];
            const numPoints = 20;
            
            for (let j = 0; j < numPoints; j++) {
                points.push(new THREE.Vector3(
                    Math.sin(j * 0.3) * 2,
                    j * 0.2 - 2,
                    Math.cos(j * 0.3) * 2 - 5
                ));
            }
            
            const geometry = new THREE.BufferGeometry().setFromPoints(points);
            const material = new THREE.LineBasicMaterial({
                color: 0x0088ff,
                transparent: true,
                opacity: 0.6
            });
            
            const dataStream = new THREE.Line(geometry, material);
            dataStream.rotation.y = i * Math.PI * 0.2;
            
            this.dataStreams.push({
                stream: dataStream,
                speed: Math.random() * 0.02 + 0.01,
                phase: Math.random() * Math.PI * 2
            });
            
            this.scene.add(dataStream);
        }
    }

    createMatrixGrid() {
        const gridSize = 20;
        const divisions = 40;
        
        const grid = new THREE.GridHelper(gridSize, divisions, 0x004400, 0x002200);
        grid.position.y = -3;
        grid.material.transparent = true;
        grid.material.opacity = 0.3;
        
        this.scene.add(grid);
    }

    createPostProcessing() {
        this.composer = new EffectComposer(this.renderer);
        
        // Render pass
        const renderPass = new RenderPass(this.scene, this.camera);
        this.composer.addPass(renderPass);
        
        // Bloom pass
        const bloomPass = new UnrealBloomPass(
            new THREE.Vector2(this.container.clientWidth, this.container.clientHeight),
            this.config.effects.bloom.strength,
            this.config.effects.bloom.radius,
            this.config.effects.bloom.threshold
        );
        this.composer.addPass(bloomPass);
        
        // Film grain pass
        const filmPass = new FilmPass(
            this.config.effects.film.intensity,
            this.config.effects.film.grayscale
        );
        this.composer.addPass(filmPass);
        
        // Anti-aliasing pass
        const fxaaPass = new ShaderPass(FXAAShader);
        fxaaPass.material.uniforms['resolution'].value.x = 1 / this.container.clientWidth;
        fxaaPass.material.uniforms['resolution'].value.y = 1 / this.container.clientHeight;
        this.composer.addPass(fxaaPass);
    }

    animate() {
        this.animationId = requestAnimationFrame(() => this.animate());
        
        this.time += 0.016; // ~60fps
        
        this.updateRainingCode();
        this.updateHologramPanels();
        this.updateNeuralNetwork();
        this.updateDataStreams();
        this.updateCamera();
        
        // Render with post-processing
        this.composer.render();
    }

    updateRainingCode() {
        this.rainingCode.forEach(column => {
            column.forEach(drop => {
                drop.mesh.position.y -= drop.speed;
                
                // Reset position when off screen
                if (drop.mesh.position.y < -15) {
                    drop.mesh.position.y = 15;
                    drop.char = this.getRandomChar();
                    drop.isHighlight = Math.random() < 0.1;
                    
                    // Update character texture
                    this.updateCharTexture(drop);
                }
                
                // Flicker effect
                if (Math.random() < 0.01) {
                    drop.mesh.material.opacity = Math.random() * 0.8 + 0.2;
                }
            });
        });
    }

    updateHologramPanels() {
        this.hologramPanels.forEach((panel, index) => {
            if (panel.type === 'status') {
                panel.panel.rotation.y = Math.sin(this.time + index) * 0.1;
                panel.frame.rotation.y = panel.panel.rotation.y;
                
                // Pulse effect
                const pulse = (Math.sin(this.time * 2 + index) + 1) * 0.05 + 0.1;
                panel.panel.material.opacity = pulse;
            } else {
                // Main chat panel gentle floating
                panel.panel.position.y = Math.sin(this.time * 0.5) * 0.1;
                panel.frame.position.y = panel.panel.position.y;
            }
        });
    }

    updateNeuralNetwork() {
        if (!this.neuralNetwork) return;
        
        // Animate neural nodes
        this.neuralNetwork.nodes.forEach((node, index) => {
            const pulse = Math.sin(this.time * 2 + index) * 0.02 + 0.05;
            node.scale.setScalar(1 + pulse);
            
            // Random activation
            if (Math.random() < 0.02) {
                node.material.emissive.setHex(0x00ff41);
                setTimeout(() => {
                    node.material.emissive.setHex(0x004400);
                }, 200);
            }
        });
        
        // Animate connections
        this.neuralNetwork.connections.forEach((connection, index) => {
            const opacity = Math.sin(this.time + index) * 0.2 + 0.3;
            connection.material.opacity = Math.max(0.1, opacity);
        });
    }

    updateDataStreams() {
        this.dataStreams.forEach(stream => {
            stream.stream.rotation.y += stream.speed;
            
            // Update stream positions
            const positions = stream.stream.geometry.attributes.position.array;
            for (let i = 0; i < positions.length; i += 3) {
                positions[i + 1] += stream.speed * 10;
                if (positions[i + 1] > 5) {
                    positions[i + 1] = -5;
                }
            }
            stream.stream.geometry.attributes.position.needsUpdate = true;
        });
    }

    updateCamera() {
        // Subtle camera movement for immersion
        this.camera.position.x = Math.sin(this.time * 0.1) * 0.2;
        this.camera.position.y = Math.cos(this.time * 0.15) * 0.1;
        this.camera.lookAt(0, 0, -2);
    }

    getRandomChar() {
        return this.config.codeRain.chars.charAt(
            Math.floor(Math.random() * this.config.codeRain.chars.length)
        );
    }

    updateCharTexture(drop) {
        const canvas = document.createElement('canvas');
        canvas.width = 64;
        canvas.height = 64;
        const ctx = canvas.getContext('2d');
        
        ctx.fillStyle = drop.isHighlight ? 
            this.config.codeRain.colors.highlight : 
            this.config.codeRain.colors.primary;
        ctx.font = 'bold 48px monospace';
        ctx.textAlign = 'center';
        ctx.fillText(drop.char, 32, 48);
        
        drop.mesh.material.map = new THREE.CanvasTexture(canvas);
        drop.mesh.material.needsUpdate = true;
    }

    setupEventListeners() {
        window.addEventListener('resize', () => this.onWindowResize());
        
        // Mouse interaction for camera control
        let mouseX = 0, mouseY = 0;
        document.addEventListener('mousemove', (event) => {
            mouseX = (event.clientX / window.innerWidth) * 2 - 1;
            mouseY = -(event.clientY / window.innerHeight) * 2 + 1;
            
            // Subtle camera parallax
            this.camera.position.x += (mouseX * 0.5 - this.camera.position.x) * 0.05;
            this.camera.position.y += (mouseY * 0.3 - this.camera.position.y) * 0.05;
        });
    }

    onWindowResize() {
        const width = this.container.clientWidth;
        const height = this.container.clientHeight;
        
        this.camera.aspect = width / height;
        this.camera.updateProjectionMatrix();
        
        this.renderer.setSize(width, height);
        this.composer.setSize(width, height);
        
        // Update FXAA resolution
        const fxaaPass = this.composer.passes.find(pass => pass.material && pass.material.uniforms.resolution);
        if (fxaaPass) {
            fxaaPass.material.uniforms.resolution.value.x = 1 / width;
            fxaaPass.material.uniforms.resolution.value.y = 1 / height;
        }
    }

    // Public methods for UI integration
    addChatMessage(message, isUser = false) {
        // Create floating text effect
        const textGeometry = new THREE.TextGeometry(message.substring(0, 50), {
            font: null, // Load font separately
            size: 0.1,
            height: 0.01
        });
        
        const textMaterial = new THREE.MeshPhongMaterial({
            color: isUser ? 0x0088ff : 0x00ff41,
            transparent: true,
            opacity: 0.8
        });
        
        const textMesh = new THREE.Mesh(textGeometry, textMaterial);
        textMesh.position.set(-2, 1, -1.5);
        
        this.scene.add(textMesh);
        
        // Animate text
        const animate = () => {
            textMesh.position.y += 0.01;
            textMesh.material.opacity -= 0.01;
            
            if (textMesh.material.opacity > 0) {
                requestAnimationFrame(animate);
            } else {
                this.scene.remove(textMesh);
            }
        };
        animate();
    }

    setAIThinking(thinking) {
        // Animate neural network during AI processing
        if (this.neuralNetwork) {
            this.neuralNetwork.nodes.forEach(node => {
                if (thinking) {
                    node.material.emissive.setHex(0x00ff41);
                } else {
                    node.material.emissive.setHex(0x004400);
                }
            });
        }
    }

    updateMetrics(metrics) {
        // Update status panels with metrics
        this.hologramPanels.forEach((panel, index) => {
            if (panel.type === 'status') {
                const value = Object.values(metrics)[index] || 0;
                const intensity = Math.min(value / 100, 1);
                panel.panel.material.opacity = 0.1 + intensity * 0.3;
            }
        });
    }

    destroy() {
        if (this.animationId) {
            cancelAnimationFrame(this.animationId);
        }
        
        // Clean up resources
        this.scene.traverse((object) => {
            if (object.geometry) object.geometry.dispose();
            if (object.material) {
                if (Array.isArray(object.material)) {
                    object.material.forEach(material => material.dispose());
                } else {
                    object.material.dispose();
                }
            }
        });
        
        this.renderer.dispose();
        this.composer.dispose();
        
        if (this.container.contains(this.renderer.domElement)) {
            this.container.removeChild(this.renderer.domElement);
        }
        
        console.log('🎬 Matrix 3D Engine destroyed and resources cleaned up');
    }
}

// Export for use in other modules
export default Matrix3DEngine; 