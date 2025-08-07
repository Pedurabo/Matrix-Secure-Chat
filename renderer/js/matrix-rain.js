/*
🟢 MATRIX RAIN JAVASCRIPT
Advanced Matrix Rain Effect Implementation
Phase 6: UI/UX Enhancement - Matrix Rain Animation
*/

class MatrixRain {
    constructor(options = {}) {
        this.options = {
            container: options.container || document.body,
            characters: options.characters || 'アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲン0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ',
            fontSize: options.fontSize || 14,
            columns: options.columns || Math.floor(window.innerWidth / 20),
            speed: options.speed || 50,
            density: options.density || 0.95,
            color: options.color || '#00ff88',
            brightColor: options.brightColor || '#00ff41',
            dimColor: options.dimColor || '#004d25'
        };

        this.canvas = null;
        this.ctx = null;
        this.drops = [];
        this.animationId = null;
        this.isRunning = false;

        this.init();
    }

    init() {
        this.createCanvas();
        this.setupDrops();
        this.bindEvents();
        this.start();
    }

    createCanvas() {
        // Create matrix rain container
        const matrixContainer = document.createElement('div');
        matrixContainer.className = 'matrix-rain';
        matrixContainer.id = 'matrix-rain-container';

        // Create canvas for better performance
        this.canvas = document.createElement('canvas');
        this.canvas.style.position = 'fixed';
        this.canvas.style.top = '0';
        this.canvas.style.left = '0';
        this.canvas.style.width = '100vw';
        this.canvas.style.height = '100vh';
        this.canvas.style.pointerEvents = 'none';
        this.canvas.style.zIndex = '-1';
        this.canvas.style.opacity = '0.8';

        this.ctx = this.canvas.getContext('2d');
        this.resizeCanvas();

        matrixContainer.appendChild(this.canvas);
        this.options.container.appendChild(matrixContainer);

        // Create fallback HTML elements for accessibility
        this.createFallbackElements();
    }

    createFallbackElements() {
        const fallbackContainer = document.createElement('div');
        fallbackContainer.className = 'matrix-rain-fallback';
        fallbackContainer.style.display = 'none';
        
        for (let i = 0; i < Math.min(this.options.columns, 50); i++) {
            const column = document.createElement('div');
            column.className = 'matrix-column';
            column.style.left = `${i * 20}px`;
            column.style.animationDelay = `${Math.random() * 5}s`;
            
            // Generate random characters for this column
            const characters = this.generateColumnCharacters();
            column.innerHTML = characters;
            
            fallbackContainer.appendChild(column);
        }
        
        document.querySelector('.matrix-rain').appendChild(fallbackContainer);
    }

    generateColumnCharacters() {
        const chars = [];
        const charCount = Math.floor(Math.random() * 20) + 10;
        
        for (let i = 0; i < charCount; i++) {
            const char = this.options.characters.charAt(
                Math.floor(Math.random() * this.options.characters.length)
            );
            const span = `<span class="matrix-char ${this.getRandomClass()}">${char}</span>`;
            chars.push(span);
        }
        
        return chars.join('');
    }

    getRandomClass() {
        const classes = ['', 'bright', 'dim'];
        return classes[Math.floor(Math.random() * classes.length)];
    }

    setupDrops() {
        this.drops = [];
        for (let i = 0; i < this.options.columns; i++) {
            this.drops[i] = {
                y: Math.random() * this.canvas.height,
                speed: Math.random() * 3 + 1,
                chars: [],
                opacity: Math.random() * 0.5 + 0.5
            };

            // Initialize characters for each drop
            const charCount = Math.floor(Math.random() * 20) + 10;
            for (let j = 0; j < charCount; j++) {
                this.drops[i].chars.push({
                    char: this.options.characters.charAt(
                        Math.floor(Math.random() * this.options.characters.length)
                    ),
                    brightness: Math.random()
                });
            }
        }
    }

    resizeCanvas() {
        this.canvas.width = window.innerWidth;
        this.canvas.height = window.innerHeight;
        this.options.columns = Math.floor(window.innerWidth / 20);
        
        if (this.isRunning) {
            this.setupDrops();
        }
    }

    bindEvents() {
        window.addEventListener('resize', () => {
            this.resizeCanvas();
        });

        // Pause animation when page is not visible
        document.addEventListener('visibilitychange', () => {
            if (document.hidden) {
                this.pause();
            } else {
                this.resume();
            }
        });

        // Accessibility: respect reduced motion preference
        const mediaQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
        this.handleReducedMotion(mediaQuery);
        mediaQuery.addListener(this.handleReducedMotion.bind(this));
    }

    handleReducedMotion(mediaQuery) {
        if (mediaQuery.matches) {
            this.pause();
            // Show static fallback
            const fallback = document.querySelector('.matrix-rain-fallback');
            if (fallback) {
                this.canvas.style.display = 'none';
                fallback.style.display = 'block';
            }
        } else {
            this.resume();
            // Hide static fallback
            const fallback = document.querySelector('.matrix-rain-fallback');
            if (fallback) {
                this.canvas.style.display = 'block';
                fallback.style.display = 'none';
            }
        }
    }

    draw() {
        // Clear canvas with slight transparency for trail effect
        this.ctx.fillStyle = 'rgba(0, 0, 0, 0.05)';
        this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);

        this.ctx.font = `${this.options.fontSize}px monospace`;

        for (let i = 0; i < this.drops.length; i++) {
            const drop = this.drops[i];
            const x = i * 20;

            // Draw characters in the drop
            for (let j = 0; j < drop.chars.length; j++) {
                const charData = drop.chars[j];
                const y = drop.y - (j * this.options.fontSize);

                if (y > 0 && y < this.canvas.height) {
                    // Determine color based on position and brightness
                    let color;
                    if (j === 0) {
                        // Brightest character at the front
                        color = this.options.brightColor;
                        this.ctx.shadowColor = this.options.brightColor;
                        this.ctx.shadowBlur = 10;
                    } else if (charData.brightness > 0.7) {
                        color = this.options.color;
                        this.ctx.shadowBlur = 5;
                    } else {
                        color = this.options.dimColor;
                        this.ctx.shadowBlur = 0;
                    }

                    this.ctx.fillStyle = color;
                    this.ctx.fillText(charData.char, x, y);

                    // Random character change
                    if (Math.random() > 0.98) {
                        charData.char = this.options.characters.charAt(
                            Math.floor(Math.random() * this.options.characters.length)
                        );
                    }
                }
            }

            // Move drop down
            drop.y += drop.speed;

            // Reset drop when it goes off screen
            if (drop.y > this.canvas.height + (drop.chars.length * this.options.fontSize)) {
                drop.y = -drop.chars.length * this.options.fontSize;
                drop.speed = Math.random() * 3 + 1;
                
                // Randomly change some characters
                for (let j = 0; j < drop.chars.length; j++) {
                    if (Math.random() > 0.8) {
                        drop.chars[j].char = this.options.characters.charAt(
                            Math.floor(Math.random() * this.options.characters.length)
                        );
                        drop.chars[j].brightness = Math.random();
                    }
                }
            }
        }

        // Reset shadow
        this.ctx.shadowBlur = 0;
    }

    animate() {
        if (this.isRunning) {
            this.draw();
            this.animationId = requestAnimationFrame(() => this.animate());
        }
    }

    start() {
        if (!this.isRunning) {
            this.isRunning = true;
            this.animate();
        }
    }

    pause() {
        this.isRunning = false;
        if (this.animationId) {
            cancelAnimationFrame(this.animationId);
        }
    }

    resume() {
        if (!this.isRunning) {
            this.start();
        }
    }

    stop() {
        this.pause();
        const container = document.getElementById('matrix-rain-container');
        if (container) {
            container.remove();
        }
    }

    updateOptions(newOptions) {
        this.options = { ...this.options, ...newOptions };
        this.options.columns = Math.floor(window.innerWidth / 20);
        this.setupDrops();
    }

    // Public API methods
    setSpeed(speed) {
        this.updateOptions({ speed });
    }

    setDensity(density) {
        this.updateOptions({ density });
    }

    setColor(color, brightColor, dimColor) {
        this.updateOptions({
            color,
            brightColor: brightColor || color,
            dimColor: dimColor || this.adjustColorBrightness(color, -0.5)
        });
    }

    adjustColorBrightness(color, factor) {
        // Simple color adjustment (works for hex colors)
        const hex = color.replace('#', '');
        const r = parseInt(hex.substr(0, 2), 16);
        const g = parseInt(hex.substr(2, 2), 16);
        const b = parseInt(hex.substr(4, 2), 16);

        const newR = Math.max(0, Math.min(255, Math.floor(r * (1 + factor))));
        const newG = Math.max(0, Math.min(255, Math.floor(g * (1 + factor))));
        const newB = Math.max(0, Math.min(255, Math.floor(b * (1 + factor))));

        return `#${newR.toString(16).padStart(2, '0')}${newG.toString(16).padStart(2, '0')}${newB.toString(16).padStart(2, '0')}`;
    }
}

// Quantum Particle System
class QuantumParticles {
    constructor(container = document.body) {
        this.container = container;
        this.particles = [];
        this.particleCount = 50;
        this.animationId = null;
        this.isRunning = false;

        this.init();
    }

    init() {
        this.createContainer();
        this.createParticles();
        this.start();
    }

    createContainer() {
        const particleContainer = document.createElement('div');
        particleContainer.className = 'quantum-particles';
        particleContainer.id = 'quantum-particles-container';
        this.container.appendChild(particleContainer);
        this.particleContainer = particleContainer;
    }

    createParticles() {
        for (let i = 0; i < this.particleCount; i++) {
            const particle = document.createElement('div');
            particle.className = 'quantum-particle';
            
            // Random position
            particle.style.left = `${Math.random() * 100}vw`;
            particle.style.top = `${Math.random() * 100}vh`;
            
            // Random animation delay
            particle.style.animationDelay = `${Math.random() * 4}s`;
            
            this.particleContainer.appendChild(particle);
            this.particles.push(particle);
        }
    }

    start() {
        this.isRunning = true;
        this.animate();
    }

    animate() {
        if (this.isRunning) {
            // Randomly update particle positions
            this.particles.forEach(particle => {
                if (Math.random() > 0.99) {
                    particle.style.left = `${Math.random() * 100}vw`;
                    particle.style.top = `${Math.random() * 100}vh`;
                }
            });

            this.animationId = requestAnimationFrame(() => this.animate());
        }
    }

    stop() {
        this.isRunning = false;
        if (this.animationId) {
            cancelAnimationFrame(this.animationId);
        }
        if (this.particleContainer) {
            this.particleContainer.remove();
        }
    }
}

// Theme Manager
class ThemeManager {
    constructor() {
        this.currentTheme = 'matrix';
        this.matrixRain = null;
        this.quantumParticles = null;
        this.themes = {
            matrix: {
                name: 'Matrix',
                colors: {
                    primary: '#000000',
                    accent: '#00ff88',
                    background: '#0d1117'
                },
                effects: ['matrix-rain']
            },
            quantum: {
                name: 'Quantum',
                colors: {
                    primary: '#1e293b',
                    accent: '#4facfe',
                    background: '#0f172a'
                },
                effects: ['quantum-particles']
            },
            enterprise: {
                name: 'Enterprise',
                colors: {
                    primary: '#1a1a2e',
                    accent: '#00ff88',
                    background: '#16213e'
                },
                effects: []
            }
        };

        this.init();
    }

    init() {
        this.loadTheme();
        this.setupThemeControls();
    }

    loadTheme() {
        const savedTheme = localStorage.getItem('preferred-theme') || 'matrix';
        this.setTheme(savedTheme);
    }

    setTheme(themeName) {
        if (!this.themes[themeName]) return;

        this.currentTheme = themeName;
        const theme = this.themes[themeName];

        // Update CSS custom properties
        document.documentElement.style.setProperty('--theme-primary', theme.colors.primary);
        document.documentElement.style.setProperty('--theme-accent', theme.colors.accent);
        document.documentElement.style.setProperty('--theme-background', theme.colors.background);

        // Update body class
        document.body.className = `${themeName}-theme`;

        // Handle theme effects
        this.stopAllEffects();
        this.startThemeEffects(theme.effects);

        // Save preference
        localStorage.setItem('preferred-theme', themeName);

        // Dispatch theme change event
        window.dispatchEvent(new CustomEvent('themechange', {
            detail: { theme: themeName, config: theme }
        }));
    }

    startThemeEffects(effects) {
        effects.forEach(effect => {
            switch (effect) {
                case 'matrix-rain':
                    if (!this.matrixRain) {
                        this.matrixRain = new MatrixRain();
                    }
                    break;
                case 'quantum-particles':
                    if (!this.quantumParticles) {
                        this.quantumParticles = new QuantumParticles();
                    }
                    break;
            }
        });
    }

    stopAllEffects() {
        if (this.matrixRain) {
            this.matrixRain.stop();
            this.matrixRain = null;
        }
        if (this.quantumParticles) {
            this.quantumParticles.stop();
            this.quantumParticles = null;
        }
    }

    setupThemeControls() {
        // Disabled to avoid conflicts with existing theme system
        console.log('🎨 Theme controls disabled to prevent conflicts');
    }

    getCurrentTheme() {
        return this.currentTheme;
    }

    getAvailableThemes() {
        return Object.keys(this.themes);
    }
}

// Initialize when DOM is loaded - DISABLED to prevent conflicts
// document.addEventListener('DOMContentLoaded', () => {
//     // Initialize theme manager
//     window.themeManager = new ThemeManager();
// 
//     // Initialize Matrix rain by default
//     if (window.themeManager.getCurrentTheme() === 'matrix') {
//         window.matrixRain = new MatrixRain();
//     }
// 
//     console.log('🟢 Matrix Rain and Theme System Initialized');
// });

// Manual initialization only when requested
window.initializeMatrixRain = function() {
    if (!window.matrixRain) {
        window.matrixRain = new MatrixRain();
        console.log('🟢 Matrix Rain manually initialized');
    }
};

// Export for global access
window.MatrixRain = MatrixRain;
window.QuantumParticles = QuantumParticles;
window.ThemeManager = ThemeManager; 