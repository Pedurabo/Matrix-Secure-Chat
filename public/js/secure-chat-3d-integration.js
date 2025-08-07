/**
 * ===================================================================
 * SECURE CHAT AI - 3D INTEGRATION LAYER
 * Connects Hybrid Matrix Engine with existing chat functionality
 * Maintains existing theme while adding immersive 3D effects
 * ===================================================================
 */

import HybridMatrixEngine from '../renderer/js/hybrid-matrix-engine.js';

class SecureChat3DIntegration {
    constructor() {
        this.matrixEngine = null;
        this.chatClient = null;
        this.isInitialized = false;
        this.metrics = {
            messagesSent: 0,
            avgResponseTime: 0,
            aiConfidence: 0,
            connectionQuality: 0,
            systemLoad: 0,
            securityLevel: 100
        };
        
        this.init();
    }

    async init() {
        try {
            // Wait for DOM to be ready
            if (document.readyState === 'loading') {
                await new Promise(resolve => {
                    document.addEventListener('DOMContentLoaded', resolve);
                });
            }

            // Initialize 3D environment
            await this.initialize3DEnvironment();
            
            // Enhance existing chat interface
            this.enhanceExistingInterface();
            
            // Connect to existing chat client
            this.connectToChatClient();
            
            // Setup 3D UI event handlers
            this.setup3DEventHandlers();
            
            this.isInitialized = true;
            console.log('🎮 Secure Chat 3D Integration initialized successfully');
            
        } catch (error) {
            console.error('❌ Failed to initialize 3D integration:', error);
            this.fallbackToRegularUI();
        }
    }

    async initialize3DEnvironment() {
        // Create 3D container overlay
        const existingContainer = document.querySelector('.chat-container');
        if (!existingContainer) {
            throw new Error('Existing chat container not found');
        }

        // Create 3D canvas container
        const canvas3D = document.createElement('div');
        canvas3D.id = 'matrix-3d-canvas';
        canvas3D.style.cssText = `
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            pointer-events: none;
            z-index: 0;
        `;

        // Insert 3D canvas behind existing content
        existingContainer.style.position = 'relative';
        existingContainer.insertBefore(canvas3D, existingContainer.firstChild);

        // Make existing content semi-transparent to show 3D effects
        this.makeInterfaceTransparent(existingContainer);

        // Initialize Matrix Engine
        this.matrixEngine = new HybridMatrixEngine(canvas3D);
        
        // Wait for engine to be ready
        await new Promise(resolve => setTimeout(resolve, 1000));
    }

    makeInterfaceTransparent(container) {
        // Apply transparency and glass effects to existing elements
        const style = document.createElement('style');
        style.textContent = `
            .chat-container {
                background: rgba(0, 0, 0, 0.7) !important;
                backdrop-filter: blur(10px);
                border: 1px solid rgba(0, 255, 65, 0.3);
                box-shadow: 0 0 30px rgba(0, 255, 65, 0.2);
            }
            
            .chat-header {
                background: linear-gradient(90deg, 
                    rgba(76, 175, 80, 0.8), 
                    rgba(69, 160, 73, 0.8)) !important;
                backdrop-filter: blur(5px);
                border-bottom: 1px solid rgba(0, 255, 65, 0.3);
            }
            
            .status-bar {
                background: rgba(0, 0, 0, 0.5) !important;
                backdrop-filter: blur(5px);
            }
            
            .chat-messages {
                background: rgba(248, 249, 250, 0.05) !important;
                backdrop-filter: blur(10px);
            }
            
            .message-content {
                backdrop-filter: blur(5px);
                border: 1px solid rgba(0, 255, 65, 0.2);
            }
            
            .message.user .message-content {
                background: rgba(33, 150, 243, 0.8) !important;
                box-shadow: 0 0 15px rgba(33, 150, 243, 0.3);
            }
            
            .message.assistant .message-content {
                background: rgba(0, 0, 0, 0.6) !important;
                border: 1px solid rgba(0, 255, 65, 0.5);
                color: #00ff41 !important;
                box-shadow: 0 0 15px rgba(0, 255, 65, 0.2);
            }
            
            .message.system .message-content {
                background: rgba(255, 152, 0, 0.2) !important;
                border: 1px solid rgba(255, 152, 0, 0.5);
                box-shadow: 0 0 15px rgba(255, 152, 0, 0.2);
            }
            
            .chat-input-container {
                background: rgba(0, 0, 0, 0.8) !important;
                backdrop-filter: blur(10px);
                border-top: 1px solid rgba(0, 255, 65, 0.3);
            }
            
            .chat-input {
                background: rgba(0, 0, 0, 0.6) !important;
                border: 2px solid rgba(0, 255, 65, 0.3) !important;
                color: #00ff41 !important;
                backdrop-filter: blur(5px);
            }
            
            .chat-input:focus {
                border-color: rgba(0, 255, 65, 0.8) !important;
                box-shadow: 0 0 20px rgba(0, 255, 65, 0.3) !important;
            }
            
            .send-button {
                background: linear-gradient(45deg, 
                    rgba(76, 175, 80, 0.8), 
                    rgba(69, 160, 73, 0.8)) !important;
                backdrop-filter: blur(5px);
                border: 1px solid rgba(0, 255, 65, 0.5);
                box-shadow: 0 0 15px rgba(0, 255, 65, 0.3);
            }
            
            .advanced-controls {
                background: rgba(0, 0, 0, 0.3);
                backdrop-filter: blur(5px);
                border-radius: 10px;
                padding: 10px;
                margin-top: 10px;
                border: 1px solid rgba(0, 255, 65, 0.2);
            }
            
            .control-input {
                background: rgba(0, 0, 0, 0.6) !important;
                border: 1px solid rgba(0, 255, 65, 0.3) !important;
                color: #00ff41 !important;
            }
            
            .command-button {
                background: rgba(0, 0, 0, 0.6) !important;
                border: 1px solid rgba(0, 255, 65, 0.3) !important;
                color: #00ff41 !important;
                backdrop-filter: blur(3px);
            }
            
            .command-button:hover {
                background: rgba(0, 255, 65, 0.2) !important;
                box-shadow: 0 0 10px rgba(0, 255, 65, 0.3);
            }
            
            .metrics-panel {
                background: rgba(0, 0, 0, 0.9) !important;
                backdrop-filter: blur(10px);
                border: 1px solid rgba(0, 255, 65, 0.5);
                box-shadow: 0 0 20px rgba(0, 255, 65, 0.3);
            }
            
            /* Enhanced hover effects */
            .message:hover .message-content {
                transform: translateZ(10px);
                box-shadow: 0 5px 25px rgba(0, 255, 65, 0.4);
            }
            
            /* Glitch text effect for system messages */
            .message.system .message-content::before {
                content: attr(data-text);
                position: absolute;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: transparent;
                color: #ff0040;
                opacity: 0;
                z-index: -1;
                animation: glitch 0.3s infinite;
            }
            
            @keyframes glitch {
                0% { transform: translate(0); opacity: 0; }
                10% { transform: translate(-2px, 2px); opacity: 0.1; }
                20% { transform: translate(2px, -2px); opacity: 0; }
                30% { transform: translate(-2px, -2px); opacity: 0.1; }
                40% { transform: translate(2px, 2px); opacity: 0; }
                50% { transform: translate(-2px, 2px); opacity: 0.1; }
                60% { transform: translate(2px, -2px); opacity: 0; }
                70% { transform: translate(-2px, -2px); opacity: 0.1; }
                80% { transform: translate(2px, 2px); opacity: 0; }
                90% { transform: translate(-2px, 2px); opacity: 0.1; }
                100% { transform: translate(0); opacity: 0; }
            }
            
            /* Matrix-style scrollbar */
            .chat-messages::-webkit-scrollbar {
                width: 8px;
            }
            
            .chat-messages::-webkit-scrollbar-track {
                background: rgba(0, 0, 0, 0.3);
            }
            
            .chat-messages::-webkit-scrollbar-thumb {
                background: rgba(0, 255, 65, 0.5);
                border-radius: 4px;
            }
            
            .chat-messages::-webkit-scrollbar-thumb:hover {
                background: rgba(0, 255, 65, 0.8);
            }
        `;
        
        document.head.appendChild(style);
    }

    enhanceExistingInterface() {
        // Add Matrix-style enhancements to existing elements
        this.addMatrixEffectsToElements();
        this.enhanceTypingIndicator();
        this.addHolographicEffects();
    }

    addMatrixEffectsToElements() {
        // Add data attributes for 3D interactions
        const messages = document.querySelectorAll('.message');
        messages.forEach((message, index) => {
            message.addEventListener('mouseenter', () => {
                this.highlight3DElement(index, 'message');
            });
            
            message.addEventListener('mouseleave', () => {
                this.unhighlight3DElement(index, 'message');
            });
        });

        // Enhance input field with 3D feedback
        const input = document.getElementById('messageInput');
        if (input) {
            input.addEventListener('input', (e) => {
                this.triggerInputEffect(e.target.value);
            });
            
            input.addEventListener('focus', () => {
                this.activateInputMode();
            });
            
            input.addEventListener('blur', () => {
                this.deactivateInputMode();
            });
        }

        // Enhance send button
        const sendButton = document.getElementById('sendButton');
        if (sendButton) {
            sendButton.addEventListener('click', () => {
                this.triggerSendEffect();
            });
        }
    }

    enhanceTypingIndicator() {
        const typingIndicator = document.getElementById('typingIndicator');
        if (typingIndicator) {
            const observer = new MutationObserver((mutations) => {
                mutations.forEach((mutation) => {
                    if (mutation.type === 'attributes' && mutation.attributeName === 'style') {
                        const isVisible = typingIndicator.style.display === 'flex';
                        this.matrixEngine?.setAIThinking(isVisible);
                    }
                });
            });
            
            observer.observe(typingIndicator, { attributes: true });
        }
    }

    addHolographicEffects() {
        // Add holographic shimmer to important elements
        const importantElements = document.querySelectorAll('.chat-header h1, .status-item, .send-button');
        
        importantElements.forEach(element => {
            element.style.position = 'relative';
            element.style.overflow = 'hidden';
            
            const shimmer = document.createElement('div');
            shimmer.style.cssText = `
                position: absolute;
                top: 0;
                left: -100%;
                width: 100%;
                height: 100%;
                background: linear-gradient(90deg, 
                    transparent, 
                    rgba(0, 255, 65, 0.3), 
                    transparent);
                animation: shimmer 3s infinite;
                pointer-events: none;
            `;
            
            element.appendChild(shimmer);
        });
        
        // Add shimmer animation
        const shimmerStyle = document.createElement('style');
        shimmerStyle.textContent = `
            @keyframes shimmer {
                0% { left: -100%; }
                50% { left: 100%; }
                100% { left: 100%; }
            }
        `;
        document.head.appendChild(shimmerStyle);
    }

    connectToChatClient() {
        // Hook into existing chat client if available
        if (window.chatClient) {
            this.chatClient = window.chatClient;
            
            // Override message handling to add 3D effects
            const originalAddMessage = this.chatClient.addMessage;
            if (originalAddMessage) {
                this.chatClient.addMessage = (type, content, metadata = {}) => {
                    // Call original method
                    originalAddMessage.call(this.chatClient, type, content, metadata);
                    
                    // Add 3D effects
                    this.handle3DMessage(type, content, metadata);
                };
            }
            
            // Override metrics updates
            const originalUpdateMetrics = this.chatClient.updateMetrics;
            if (originalUpdateMetrics) {
                this.chatClient.updateMetrics = () => {
                    originalUpdateMetrics.call(this.chatClient);
                    this.update3DMetrics();
                };
            }
        }
    }

    setup3DEventHandlers() {
        // Connect UI events to 3D effects
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && e.target.id === 'messageInput') {
                this.triggerMessageSend3D();
            }
        });
        
        // Role switching effects
        const roleSelector = document.getElementById('roleSelector');
        if (roleSelector) {
            roleSelector.addEventListener('change', (e) => {
                this.triggerRoleSwitch3D(e.target.value);
            });
        }
        
        // Command button effects
        const commandButtons = document.querySelectorAll('.command-button');
        commandButtons.forEach(button => {
            button.addEventListener('click', () => {
                this.triggerCommand3D(button.textContent);
            });
        });
    }

    // 3D Effect Methods
    highlight3DElement(index, type) {
        if (this.matrixEngine) {
            // Trigger highlighting effect in 3D scene
            console.log(`Highlighting ${type} ${index} in 3D`);
        }
    }

    unhighlight3DElement(index, type) {
        if (this.matrixEngine) {
            // Remove highlighting effect
            console.log(`Unhighlighting ${type} ${index} in 3D`);
        }
    }

    triggerInputEffect(value) {
        if (this.matrixEngine && value.length > 0) {
            // Create typing effect in code rain
            this.matrixEngine.codeRainSystem?.setIntensity(1.2);
        }
    }

    activateInputMode() {
        if (this.matrixEngine) {
            this.matrixEngine.setAIThinking(false);
            // Highlight input area in 3D
        }
    }

    deactivateInputMode() {
        if (this.matrixEngine) {
            this.matrixEngine.codeRainSystem?.setIntensity(1.0);
        }
    }

    triggerSendEffect() {
        if (this.matrixEngine) {
            // Create burst effect when sending message
            this.matrixEngine.codeRainSystem?.addMessageEffect('user_message', true);
        }
    }

    handle3DMessage(type, content, metadata) {
        if (!this.matrixEngine) return;
        
        // Update metrics
        this.metrics.messagesSent++;
        if (metadata.confidence) {
            this.metrics.aiConfidence = metadata.confidence * 100;
        }
        if (metadata.processing_time) {
            this.metrics.avgResponseTime = metadata.processing_time * 1000;
        }
        
        // Trigger 3D effects
        this.matrixEngine.addChatMessage(content, type === 'user');
        this.update3DMetrics();
    }

    triggerMessageSend3D() {
        if (this.matrixEngine) {
            this.matrixEngine.codeRainSystem?.addMessageEffect('sending', true);
        }
    }

    triggerRoleSwitch3D(newRole) {
        if (this.matrixEngine) {
            // Change 3D environment based on role
            const roleColors = {
                'assistant': 0x00ff41,
                'security_analyst': 0xff4444,
                'technical_support': 0x4488ff,
                'system_admin': 0xff8844
            };
            
            console.log(`Switching to ${newRole} role in 3D environment`);
            // Could update hologram colors, neural network activity, etc.
        }
    }

    triggerCommand3D(command) {
        if (this.matrixEngine) {
            switch (command.toLowerCase()) {
                case 'session info':
                    this.matrixEngine.codeRainSystem?.setIntensity(1.5);
                    break;
                case 'clear history':
                    this.matrixEngine.codeRainSystem?.addMessageEffect('clear', false);
                    break;
                case 'security status':
                    this.metrics.securityLevel = Math.random() * 20 + 80;
                    this.update3DMetrics();
                    break;
                case 'toggle metrics':
                    this.toggleMetricsDisplay();
                    break;
            }
        }
    }

    update3DMetrics() {
        if (this.matrixEngine) {
            // Add some randomness for demo
            this.metrics.connectionQuality = Math.random() * 30 + 70;
            this.metrics.systemLoad = Math.random() * 40 + 30;
            
            this.matrixEngine.updateMetrics(this.metrics);
        }
    }

    toggleMetricsDisplay() {
        const metricsPanel = document.getElementById('metricsPanel');
        if (metricsPanel) {
            const isVisible = metricsPanel.style.display !== 'none';
            metricsPanel.style.display = isVisible ? 'none' : 'block';
            
            if (this.matrixEngine) {
                // Adjust 3D effects based on metrics visibility
                this.matrixEngine.codeRainSystem?.setIntensity(isVisible ? 1.0 : 1.3);
            }
        }
    }

    fallbackToRegularUI() {
        console.warn('⚠️ Falling back to regular UI due to 3D initialization failure');
        // Ensure existing functionality still works
        if (window.chatClient) {
            console.log('✅ Regular chat client is still functional');
        }
    }

    // Public API
    getMatrixEngine() {
        return this.matrixEngine;
    }

    isReady() {
        return this.isInitialized && this.matrixEngine;
    }

    destroy() {
        if (this.matrixEngine) {
            this.matrixEngine.destroy();
        }
        this.isInitialized = false;
        console.log('🎮 Secure Chat 3D Integration destroyed');
    }
}

// Auto-initialize when loaded
let secureChat3D = null;

// Initialize when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        secureChat3D = new SecureChat3DIntegration();
    });
} else {
    secureChat3D = new SecureChat3DIntegration();
}

// Export for external access
window.SecureChat3D = secureChat3D;

export default SecureChat3DIntegration; 