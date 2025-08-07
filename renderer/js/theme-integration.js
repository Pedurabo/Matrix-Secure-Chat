/*
🎨 THEME INTEGRATION SCRIPT
Integrates new UI enhancements with existing theme system
*/

class ThemeIntegration {
    constructor() {
        this.initialized = false;
        this.matrixRainActive = false;
        this.quantumParticlesActive = false;
        this.init();
    }

    init() {
        // Wait for existing theme system to load
        setTimeout(() => {
            this.integrateWithExistingThemes();
            this.setupEnhancementToggle();
            this.initialized = true;
            console.log('🎨 Theme Integration initialized');
        }, 1000);
    }

    integrateWithExistingThemes() {
        // Listen to existing theme changes
        document.addEventListener('themeChanged', (event) => {
            const theme = event.detail?.theme || 'default';
            this.handleThemeChange(theme);
        });

        // Check if there's an existing theme manager
        if (window.themeManager && typeof window.themeManager.getCurrentTheme === 'function') {
            const currentTheme = window.themeManager.getCurrentTheme();
            this.handleThemeChange(currentTheme);
        }
    }

    handleThemeChange(theme) {
        console.log(`🎨 Theme changed to: ${theme}`);
        
        // Clean up existing effects
        this.stopAllEffects();
        
        // Apply theme-specific enhancements
        switch (theme) {
            case 'matrix':
                this.enableMatrixEnhancements();
                break;
            case 'quantum':
                this.enableQuantumEnhancements();
                break;
            case 'cyberpunk':
                this.enableMatrixEnhancements(); // Matrix effects for cyberpunk
                break;
            default:
                // Keep existing theme without our effects
                break;
        }
    }

    enableMatrixEnhancements() {
        if (!this.matrixRainActive && window.MatrixRain) {
            try {
                window.matrixRainInstance = new window.MatrixRain({
                    container: document.body,
                    speed: 30,
                    density: 0.8
                });
                this.matrixRainActive = true;
                console.log('🟢 Matrix rain enabled');
            } catch (error) {
                console.warn('⚠️ Could not initialize Matrix rain:', error);
            }
        }
    }

    enableQuantumEnhancements() {
        if (!this.quantumParticlesActive && window.QuantumParticles) {
            try {
                window.quantumParticlesInstance = new window.QuantumParticles(document.body);
                this.quantumParticlesActive = true;
                console.log('⚛️ Quantum particles enabled');
            } catch (error) {
                console.warn('⚠️ Could not initialize Quantum particles:', error);
            }
        }
    }

    stopAllEffects() {
        // Stop Matrix rain
        if (window.matrixRainInstance && typeof window.matrixRainInstance.stop === 'function') {
            window.matrixRainInstance.stop();
            window.matrixRainInstance = null;
            this.matrixRainActive = false;
        }

        // Stop Quantum particles
        if (window.quantumParticlesInstance && typeof window.quantumParticlesInstance.stop === 'function') {
            window.quantumParticlesInstance.stop();
            window.quantumParticlesInstance = null;
            this.quantumParticlesActive = false;
        }

        // Remove Matrix rain containers
        const matrixContainers = document.querySelectorAll('#matrix-rain-container');
        matrixContainers.forEach(container => container.remove());

        // Remove Quantum particle containers
        const quantumContainers = document.querySelectorAll('#quantum-particles-container');
        quantumContainers.forEach(container => container.remove());
    }

    setupEnhancementToggle() {
        // Add a toggle button for enhancements
        const toggleButton = document.createElement('button');
        toggleButton.id = 'enhancement-toggle';
        toggleButton.innerHTML = '🎨 Effects';
        toggleButton.style.cssText = `
            position: fixed;
            top: 60px;
            right: 20px;
            z-index: 1000;
            background: rgba(0, 0, 0, 0.8);
            color: #00ff88;
            border: 1px solid #00ff88;
            padding: 8px 12px;
            border-radius: 4px;
            cursor: pointer;
            font-size: 12px;
            font-family: monospace;
        `;

        toggleButton.addEventListener('click', () => {
            this.toggleEnhancements();
        });

        document.body.appendChild(toggleButton);
    }

    toggleEnhancements() {
        if (this.matrixRainActive || this.quantumParticlesActive) {
            this.stopAllEffects();
            console.log('🎨 Visual enhancements disabled');
        } else {
            // Re-enable based on current theme
            const currentTheme = this.getCurrentTheme();
            this.handleThemeChange(currentTheme);
            console.log('🎨 Visual enhancements enabled');
        }
    }

    getCurrentTheme() {
        // Try to get theme from existing theme manager
        if (window.themeManager && typeof window.themeManager.getCurrentTheme === 'function') {
            return window.themeManager.getCurrentTheme();
        }
        
        // Fallback: detect from body class
        const bodyClasses = document.body.className.split(' ');
        for (const className of bodyClasses) {
            if (className.includes('theme-') || className.includes('-theme')) {
                return className.replace('theme-', '').replace('-theme', '');
            }
        }
        
        return 'default';
    }

    // Public API
    enableMatrixRain() {
        this.enableMatrixEnhancements();
    }

    enableQuantumParticles() {
        this.enableQuantumEnhancements();
    }

    disableAllEffects() {
        this.stopAllEffects();
    }
}

// Initialize theme integration
document.addEventListener('DOMContentLoaded', () => {
    // Wait for other systems to load first
    setTimeout(() => {
        window.themeIntegration = new ThemeIntegration();
    }, 2000);
});

// Export for global access
window.ThemeIntegration = ThemeIntegration; 