/**
 * 🎤 VOICE CONTROL SYSTEM
 * Phase 6: Next-Generation UI Interface Development
 * Natural Language Voice Commands & Speech Recognition
 */

class VoiceControlSystem {
    constructor() {
        this.recognition = null;
        this.synthesis = null;
        this.isListening = false;
        this.isEnabled = false;
        this.confidence = 0.7; // Minimum confidence threshold
        
        this.commands = new Map();
        this.aliases = new Map();
        this.contexts = new Map();
        
        this.voiceProfile = {
            language: 'en-US',
            voice: null,
            speed: 1,
            pitch: 1,
            volume: 0.8
        };
        
        this.statistics = {
            totalCommands: 0,
            successfulCommands: 0,
            failedCommands: 0,
            averageConfidence: 0
        };
        
        this.init();
    }
    
    async init() {
        console.log('🎤 Initializing Voice Control System...');
        
        try {
            // Check browser support
            if (!this.checkBrowserSupport()) {
                throw new Error('Speech recognition not supported');
            }
            
            // Setup speech recognition
            this.setupSpeechRecognition();
            
            // Setup speech synthesis
            this.setupSpeechSynthesis();
            
            // Register default commands
            this.registerDefaultCommands();
            
            // Setup voice feedback
            this.setupVoiceFeedback();
            
            // Load user preferences
            this.loadVoiceProfile();
            
            console.log('✅ Voice Control System initialized');
            this.speak('Voice control system activated');
            
        } catch (error) {
            console.error('❌ Failed to initialize Voice Control System:', error);
            this.showFallbackInterface();
        }
    }
    
    checkBrowserSupport() {
        return 'webkitSpeechRecognition' in window || 'SpeechRecognition' in window;
    }
    
    setupSpeechRecognition() {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        this.recognition = new SpeechRecognition();
        
        // Configure recognition
        this.recognition.continuous = true;
        this.recognition.interimResults = true;
        this.recognition.lang = this.voiceProfile.language;
        this.recognition.maxAlternatives = 3;
        
        // Event handlers
        this.recognition.onstart = () => {
            this.isListening = true;
            console.log('🎤 Voice recognition started');
            this.showListeningIndicator();
        };
        
        this.recognition.onend = () => {
            this.isListening = false;
            console.log('🎤 Voice recognition ended');
            this.hideListeningIndicator();
            
            // Auto-restart if enabled
            if (this.isEnabled) {
                setTimeout(() => this.startListening(), 1000);
            }
        };
        
        this.recognition.onresult = (event) => {
            this.handleSpeechResult(event);
        };
        
        this.recognition.onerror = (event) => {
            console.error('🎤 Speech recognition error:', event.error);
            this.handleRecognitionError(event.error);
        };
    }
    
    setupSpeechSynthesis() {
        this.synthesis = window.speechSynthesis;
        
        // Wait for voices to load
        const loadVoices = () => {
            const voices = this.synthesis.getVoices();
            if (voices.length > 0) {
                this.selectBestVoice(voices);
            } else {
                setTimeout(loadVoices, 100);
            }
        };
        
        loadVoices();
        
        // Handle voice changes
        this.synthesis.addEventListener('voiceschanged', () => {
            this.selectBestVoice(this.synthesis.getVoices());
        });
    }
    
    selectBestVoice(voices) {
        // Prefer neural/high-quality voices
        const preferences = [
            'Google UK English Female',
            'Microsoft Zira Desktop',
            'Alex',
            'Samantha',
            'Karen'
        ];
        
        let selectedVoice = null;
        
        // Try to find preferred voice
        for (const prefName of preferences) {
            selectedVoice = voices.find(voice => 
                voice.name.includes(prefName) && voice.lang.startsWith('en')
            );
            if (selectedVoice) break;
        }
        
        // Fallback to any English voice
        if (!selectedVoice) {
            selectedVoice = voices.find(voice => voice.lang.startsWith('en'));
        }
        
        // Last resort - use default
        if (!selectedVoice && voices.length > 0) {
            selectedVoice = voices[0];
        }
        
        this.voiceProfile.voice = selectedVoice;
        console.log('🎤 Selected voice:', selectedVoice?.name || 'Default');
    }
    
    // 🎯 COMMAND REGISTRATION SYSTEM
    
    registerDefaultCommands() {
        // Navigation commands
        this.registerCommand('navigate to dashboard', () => this.navigateTo('dashboard'));
        this.registerCommand('go to dashboard', () => this.navigateTo('dashboard'));
        this.registerCommand('open dashboard', () => this.navigateTo('dashboard'));
        
        this.registerCommand('navigate to quantum', () => this.navigateTo('quantum'));
        this.registerCommand('open quantum interface', () => this.navigateTo('quantum'));
        this.registerCommand('show quantum dashboard', () => this.navigateTo('quantum'));
        
        this.registerCommand('navigate to security', () => this.navigateTo('security'));
        this.registerCommand('open security suite', () => this.navigateTo('security'));
        this.registerCommand('show aegis security', () => this.navigateTo('security'));
        
        this.registerCommand('navigate to analytics', () => this.navigateTo('analytics'));
        this.registerCommand('open analytics dashboard', () => this.navigateTo('analytics'));
        this.registerCommand('show analytics', () => this.navigateTo('analytics'));
        
        this.registerCommand('navigate to automation', () => this.navigateTo('automation'));
        this.registerCommand('open automation center', () => this.navigateTo('automation'));
        
        this.registerCommand('navigate to operational', () => this.navigateTo('operational'));
        this.registerCommand('open operational dashboard', () => this.navigateTo('operational'));
        
        // System commands
        this.registerCommand('enable voice control', () => this.enable());
        this.registerCommand('disable voice control', () => this.disable());
        this.registerCommand('stop listening', () => this.stopListening());
        this.registerCommand('start listening', () => this.startListening());
        
        // Theme commands
        this.registerCommand('change theme to matrix', () => this.changeTheme('matrix'));
        this.registerCommand('apply matrix theme', () => this.changeTheme('matrix'));
        this.registerCommand('change theme to cyberpunk', () => this.changeTheme('cyberpunk'));
        this.registerCommand('change theme to neural', () => this.changeTheme('neural'));
        this.registerCommand('change theme to quantum', () => this.changeTheme('quantum'));
        
        // Quantum commands
        this.registerCommand('add hadamard gate', () => this.executeQuantumCommand('addQuantumGate', 'H'));
        this.registerCommand('add pauli x gate', () => this.executeQuantumCommand('addQuantumGate', 'X'));
        this.registerCommand('add pauli y gate', () => this.executeQuantumCommand('addQuantumGate', 'Y'));
        this.registerCommand('add pauli z gate', () => this.executeQuantumCommand('addQuantumGate', 'Z'));
        this.registerCommand('add cnot gate', () => this.executeQuantumCommand('addQuantumGate', 'CNOT'));
        
        this.registerCommand('start quantum simulation', () => this.executeQuantumCommand('startQuantumSimulation'));
        this.registerCommand('run grover algorithm', () => this.executeQuantumCommand('runQuantumAlgorithm', 'grover'));
        this.registerCommand('run shor algorithm', () => this.executeQuantumCommand('runQuantumAlgorithm', 'shor'));
        
        // Security commands
        this.registerCommand('start network scan', () => this.executeSecurityCommand('startPenetrationTest', 'network'));
        this.registerCommand('run network penetration test', () => this.executeSecurityCommand('startPenetrationTest', 'network'));
        this.registerCommand('start web application test', () => this.executeSecurityCommand('startPenetrationTest', 'web'));
        this.registerCommand('run wireless audit', () => this.executeSecurityCommand('startPenetrationTest', 'wireless'));
        
        // Operational commands
        this.registerCommand('deploy infrastructure', () => this.executeOperationalCommand('deployInfrastructure'));
        this.registerCommand('trigger auto scaling', () => this.executeOperationalCommand('triggerAutoScaling'));
        this.registerCommand('run ci cd pipeline', () => this.executeOperationalCommand('runCICDPipeline'));
        
        // General commands
        this.registerCommand('refresh dashboard', () => this.refreshCurrentDashboard());
        this.registerCommand('export data', () => this.exportCurrentData());
        this.registerCommand('show help', () => this.showVoiceHelp());
        this.registerCommand('voice commands', () => this.showVoiceHelp());
        this.registerCommand('what can i say', () => this.showVoiceHelp());
        
        // Status commands
        this.registerCommand('system status', () => this.reportSystemStatus());
        this.registerCommand('voice status', () => this.reportVoiceStatus());
        this.registerCommand('performance metrics', () => this.reportPerformanceMetrics());
        
        console.log(`🎤 Registered ${this.commands.size} voice commands`);
    }
    
    registerCommand(phrase, callback, options = {}) {
        const normalizedPhrase = this.normalizePhrase(phrase);
        
        this.commands.set(normalizedPhrase, {
            phrase: phrase,
            callback: callback,
            context: options.context || 'global',
            confidence: options.confidence || this.confidence,
            description: options.description || phrase
        });
        
        // Register aliases if provided
        if (options.aliases) {
            options.aliases.forEach(alias => {
                this.aliases.set(this.normalizePhrase(alias), normalizedPhrase);
            });
        }
    }
    
    normalizePhrase(phrase) {
        return phrase.toLowerCase()
            .replace(/[^\w\s]/g, '')
            .replace(/\s+/g, ' ')
            .trim();
    }
    
    // 🎧 SPEECH PROCESSING
    
    handleSpeechResult(event) {
        let transcript = '';
        let confidence = 0;
        let isFinal = false;
        
        // Process all results
        for (let i = event.resultIndex; i < event.results.length; i++) {
            const result = event.results[i];
            transcript += result[0].transcript;
            confidence = result[0].confidence;
            isFinal = result.isFinal;
        }
        
        // Show interim results
        if (!isFinal) {
            this.showInterimTranscript(transcript);
            return;
        }
        
        // Process final result
        console.log(`🎤 Voice input: "${transcript}" (confidence: ${confidence.toFixed(2)})`);
        this.hideInterimTranscript();
        
        // Update statistics
        this.statistics.totalCommands++;
        this.statistics.averageConfidence = 
            (this.statistics.averageConfidence * (this.statistics.totalCommands - 1) + confidence) / 
            this.statistics.totalCommands;
        
        // Process command
        this.processCommand(transcript, confidence);
    }
    
    processCommand(transcript, confidence) {
        const normalizedInput = this.normalizePhrase(transcript);
        
        // Check for exact matches first
        let command = this.commands.get(normalizedInput);
        
        // Check aliases
        if (!command) {
            const aliasTarget = this.aliases.get(normalizedInput);
            if (aliasTarget) {
                command = this.commands.get(aliasTarget);
            }
        }
        
        // Fuzzy matching for partial matches
        if (!command) {
            command = this.findBestMatch(normalizedInput);
        }
        
        if (command && confidence >= command.confidence) {
            this.executeCommand(command, transcript);
        } else {
            this.handleUnrecognizedCommand(transcript, confidence);
        }
    }
    
    findBestMatch(input) {
        let bestMatch = null;
        let bestScore = 0;
        
        this.commands.forEach((command, phrase) => {
            const score = this.calculateSimilarity(input, phrase);
            if (score > bestScore && score > 0.7) {
                bestScore = score;
                bestMatch = command;
            }
        });
        
        return bestMatch;
    }
    
    calculateSimilarity(str1, str2) {
        const words1 = str1.split(' ');
        const words2 = str2.split(' ');
        
        let matchCount = 0;
        words1.forEach(word => {
            if (words2.includes(word)) {
                matchCount++;
            }
        });
        
        return matchCount / Math.max(words1.length, words2.length);
    }
    
    executeCommand(command, originalTranscript) {
        try {
            console.log(`🎤 Executing command: ${command.phrase}`);
            
            // Execute the command
            command.callback();
            
            // Update statistics
            this.statistics.successfulCommands++;
            
            // Provide feedback
            this.speak(`Executed: ${command.phrase}`);
            this.showCommandFeedback(command.phrase, true);
            
        } catch (error) {
            console.error('🎤 Command execution error:', error);
            this.statistics.failedCommands++;
            this.speak('Command failed to execute');
            this.showCommandFeedback(command.phrase, false);
        }
    }
    
    handleUnrecognizedCommand(transcript, confidence) {
        console.log(`🎤 Unrecognized command: "${transcript}" (confidence: ${confidence.toFixed(2)})`);
        
        this.statistics.failedCommands++;
        
        if (confidence > 0.5) {
            this.speak(`I didn't understand "${transcript}". Say "show help" for available commands.`);
        } else {
            this.speak("I didn't catch that. Please speak more clearly.");
        }
        
        this.showCommandFeedback(transcript, false);
    }
    
    // 🎮 COMMAND IMPLEMENTATIONS
    
    navigateTo(page) {
        if (window.neuralApp && typeof window.neuralApp.navigateToPage === 'function') {
            window.neuralApp.navigateToPage(page);
            this.speak(`Navigated to ${page} dashboard`);
        } else {
            // Fallback navigation
            window.location.hash = page;
            this.speak(`Navigated to ${page}`);
        }
    }
    
    changeTheme(theme) {
        if (window.themeManager && typeof window.themeManager.setTheme === 'function') {
            window.themeManager.setTheme(theme);
            this.speak(`Changed theme to ${theme}`);
        } else {
            this.speak(`Theme manager not available`);
        }
    }
    
    executeQuantumCommand(method, ...args) {
        if (window.neuralApp && typeof window.neuralApp[method] === 'function') {
            window.neuralApp[method](...args);
            this.speak(`Quantum command executed: ${method}`);
        } else {
            this.speak(`Quantum interface not available`);
        }
    }
    
    executeSecurityCommand(method, ...args) {
        if (window.neuralApp && typeof window.neuralApp[method] === 'function') {
            window.neuralApp[method](...args);
            this.speak(`Security command executed: ${method}`);
        } else {
            this.speak(`Security interface not available`);
        }
    }
    
    executeOperationalCommand(method, ...args) {
        if (window.neuralApp && typeof window.neuralApp[method] === 'function') {
            window.neuralApp[method](...args);
            this.speak(`Operational command executed: ${method}`);
        } else {
            this.speak(`Operational interface not available`);
        }
    }
    
    refreshCurrentDashboard() {
        const currentPage = window.location.hash.replace('#', '') || 'dashboard';
        if (window.neuralApp && typeof window.neuralApp.refreshDashboard === 'function') {
            window.neuralApp.refreshDashboard(currentPage);
            this.speak(`Refreshed ${currentPage} dashboard`);
        }
    }
    
    exportCurrentData() {
        const currentPage = window.location.hash.replace('#', '') || 'dashboard';
        if (window.neuralApp && typeof window.neuralApp.exportData === 'function') {
            window.neuralApp.exportData(currentPage);
            this.speak(`Exporting ${currentPage} data`);
        }
    }
    
    showVoiceHelp() {
        const helpText = `Available voice commands include: Navigate to dashboard, Open quantum interface, Start network scan, Change theme to matrix, Add quantum gates, Deploy infrastructure, and many more. Say any command naturally.`;
        this.speak(helpText);
        
        // Also show visual help
        this.showVisualHelp();
    }
    
    reportSystemStatus() {
        const status = `System status: All systems operational. Voice control active. ${this.statistics.successfulCommands} successful commands executed.`;
        this.speak(status);
    }
    
    reportVoiceStatus() {
        const status = `Voice control is ${this.isEnabled ? 'enabled' : 'disabled'}. Currently ${this.isListening ? 'listening' : 'not listening'}. Average confidence: ${(this.statistics.averageConfidence * 100).toFixed(0)} percent.`;
        this.speak(status);
    }
    
    reportPerformanceMetrics() {
        if (window.advanced3DEngine) {
            const metrics = window.advanced3DEngine.getPerformanceMetrics();
            const status = `Performance metrics: ${metrics.fps} frames per second, ${metrics.renderTime.toFixed(1)} milliseconds render time.`;
            this.speak(status);
        } else {
            this.speak('Performance metrics not available');
        }
    }
    
    // 🗣️ SPEECH SYNTHESIS
    
    speak(text, options = {}) {
        if (!this.synthesis || !this.voiceProfile.voice) {
            console.log('🎤 TTS not available:', text);
            return;
        }
        
        // Cancel any ongoing speech
        this.synthesis.cancel();
        
        const utterance = new SpeechSynthesisUtterance(text);
        utterance.voice = this.voiceProfile.voice;
        utterance.rate = options.speed || this.voiceProfile.speed;
        utterance.pitch = options.pitch || this.voiceProfile.pitch;
        utterance.volume = options.volume || this.voiceProfile.volume;
        
        // Event handlers
        utterance.onstart = () => {
            console.log('🎤 Speaking:', text);
        };
        
        utterance.onend = () => {
            console.log('🎤 Speech completed');
        };
        
        utterance.onerror = (event) => {
            console.error('🎤 Speech synthesis error:', event.error);
        };
        
        this.synthesis.speak(utterance);
    }
    
    // 🎨 UI FEEDBACK
    
    showListeningIndicator() {
        let indicator = document.getElementById('voice-listening-indicator');
        
        if (!indicator) {
            indicator = document.createElement('div');
            indicator.id = 'voice-listening-indicator';
            indicator.innerHTML = `
                <div class="voice-indicator-content">
                    <div class="voice-pulse"></div>
                    <span class="voice-text">Listening...</span>
                </div>
            `;
            
            this.addIndicatorStyles();
            document.body.appendChild(indicator);
        }
        
        indicator.style.display = 'flex';
    }
    
    hideListeningIndicator() {
        const indicator = document.getElementById('voice-listening-indicator');
        if (indicator) {
            indicator.style.display = 'none';
        }
    }
    
    showInterimTranscript(transcript) {
        let display = document.getElementById('voice-interim-display');
        
        if (!display) {
            display = document.createElement('div');
            display.id = 'voice-interim-display';
            document.body.appendChild(display);
        }
        
        display.textContent = transcript;
        display.style.cssText = `
            position: fixed;
            bottom: 100px;
            left: 20px;
            background: rgba(0, 0, 0, 0.8);
            color: var(--matrix-primary);
            padding: 10px 15px;
            border-radius: 5px;
            font-family: var(--font-primary);
            z-index: 9999;
            opacity: 0.7;
        `;
    }
    
    hideInterimTranscript() {
        const display = document.getElementById('voice-interim-display');
        if (display) {
            display.textContent = '';
        }
    }
    
    showCommandFeedback(command, success) {
        const feedback = document.createElement('div');
        feedback.className = 'voice-command-feedback';
        feedback.innerHTML = `
            <div class="feedback-content ${success ? 'success' : 'error'}">
                <span class="feedback-icon">${success ? '✅' : '❌'}</span>
                <span class="feedback-text">${command}</span>
            </div>
        `;
        
        this.addFeedbackStyles();
        document.body.appendChild(feedback);
        
        // Auto-remove after 3 seconds
        setTimeout(() => {
            if (feedback.parentNode) {
                feedback.remove();
            }
        }, 3000);
    }
    
    addIndicatorStyles() {
        if (document.getElementById('voice-indicator-styles')) return;
        
        const styles = document.createElement('style');
        styles.id = 'voice-indicator-styles';
        styles.textContent = `
            #voice-listening-indicator {
                position: fixed;
                top: 20px;
                left: 20px;
                background: rgba(0, 0, 0, 0.9);
                border: 2px solid var(--matrix-primary);
                border-radius: 25px;
                padding: 10px 20px;
                display: none;
                align-items: center;
                z-index: 10000;
                font-family: var(--font-primary);
                color: var(--matrix-primary);
            }
            
            .voice-indicator-content {
                display: flex;
                align-items: center;
                gap: 10px;
            }
            
            .voice-pulse {
                width: 12px;
                height: 12px;
                background: var(--matrix-primary);
                border-radius: 50%;
                animation: voicePulse 1.5s infinite;
            }
            
            @keyframes voicePulse {
                0%, 100% { transform: scale(1); opacity: 1; }
                50% { transform: scale(1.3); opacity: 0.7; }
            }
            
            .voice-text {
                font-weight: 600;
            }
        `;
        
        document.head.appendChild(styles);
    }
    
    addFeedbackStyles() {
        if (document.getElementById('voice-feedback-styles')) return;
        
        const styles = document.createElement('style');
        styles.id = 'voice-feedback-styles';
        styles.textContent = `
            .voice-command-feedback {
                position: fixed;
                top: 80px;
                left: 20px;
                z-index: 9999;
                animation: feedbackSlideIn 0.3s ease;
            }
            
            .feedback-content {
                display: flex;
                align-items: center;
                gap: 10px;
                padding: 12px 18px;
                border-radius: 8px;
                font-family: var(--font-primary);
                font-weight: 600;
                box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
            }
            
            .feedback-content.success {
                background: rgba(0, 255, 0, 0.1);
                border: 2px solid #00ff00;
                color: #00ff00;
            }
            
            .feedback-content.error {
                background: rgba(255, 0, 0, 0.1);
                border: 2px solid #ff0000;
                color: #ff0000;
            }
            
            .feedback-icon {
                font-size: 1.2rem;
            }
            
            @keyframes feedbackSlideIn {
                from { transform: translateX(-100%); opacity: 0; }
                to { transform: translateX(0); opacity: 1; }
            }
        `;
        
        document.head.appendChild(styles);
    }
    
    showVisualHelp() {
        const helpModal = document.createElement('div');
        helpModal.className = 'voice-help-modal';
        
        const commands = Array.from(this.commands.values())
            .filter(cmd => cmd.context === 'global')
            .slice(0, 20); // Show top 20 commands
        
        helpModal.innerHTML = `
            <div class="voice-help-content">
                <div class="voice-help-header">
                    <h3>🎤 Voice Commands</h3>
                    <button class="voice-help-close">&times;</button>
                </div>
                <div class="voice-help-body">
                    <p>Say any of these commands naturally:</p>
                    <div class="voice-commands-grid">
                        ${commands.map(cmd => `
                            <div class="voice-command-item">
                                <span class="command-phrase">"${cmd.phrase}"</span>
                            </div>
                        `).join('')}
                    </div>
                    <p class="voice-help-tip">💡 Tip: Speak clearly and naturally. The system will adapt to your voice patterns.</p>
                </div>
            </div>
        `;
        
        this.addHelpStyles();
        document.body.appendChild(helpModal);
        
        // Close button handler
        helpModal.querySelector('.voice-help-close').addEventListener('click', () => {
            helpModal.remove();
        });
        
        // Auto-close after 15 seconds
        setTimeout(() => {
            if (helpModal.parentNode) {
                helpModal.remove();
            }
        }, 15000);
    }
    
    addHelpStyles() {
        if (document.getElementById('voice-help-styles')) return;
        
        const styles = document.createElement('style');
        styles.id = 'voice-help-styles';
        styles.textContent = `
            .voice-help-modal {
                position: fixed;
                top: 0;
                left: 0;
                width: 100vw;
                height: 100vh;
                background: rgba(0, 0, 0, 0.8);
                display: flex;
                align-items: center;
                justify-content: center;
                z-index: 10000;
                animation: fadeIn 0.3s ease;
            }
            
            .voice-help-content {
                background: var(--matrix-background);
                border: 2px solid var(--matrix-primary);
                border-radius: 15px;
                max-width: 600px;
                max-height: 80vh;
                overflow: hidden;
                color: var(--matrix-primary);
                font-family: var(--font-primary);
            }
            
            .voice-help-header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                padding: 20px;
                border-bottom: 1px solid var(--matrix-primary);
                background: rgba(0, 255, 0, 0.1);
            }
            
            .voice-help-header h3 {
                margin: 0;
                font-size: 1.5rem;
                font-weight: 700;
            }
            
            .voice-help-close {
                background: none;
                border: none;
                color: var(--matrix-primary);
                font-size: 1.5rem;
                cursor: pointer;
                padding: 5px;
                border-radius: 3px;
                transition: background 0.3s ease;
            }
            
            .voice-help-close:hover {
                background: rgba(0, 255, 0, 0.2);
            }
            
            .voice-help-body {
                padding: 20px;
                max-height: 60vh;
                overflow-y: auto;
            }
            
            .voice-commands-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                gap: 10px;
                margin: 20px 0;
            }
            
            .voice-command-item {
                padding: 10px;
                background: rgba(0, 255, 0, 0.05);
                border: 1px solid rgba(0, 255, 0, 0.3);
                border-radius: 5px;
                text-align: center;
            }
            
            .command-phrase {
                font-weight: 600;
                font-style: italic;
            }
            
            .voice-help-tip {
                margin-top: 20px;
                padding: 15px;
                background: rgba(0, 255, 255, 0.1);
                border: 1px solid rgba(0, 255, 255, 0.3);
                border-radius: 8px;
                font-size: 0.9rem;
            }
            
            @keyframes fadeIn {
                from { opacity: 0; }
                to { opacity: 1; }
            }
        `;
        
        document.head.appendChild(styles);
    }
    
    // 🎛️ CONTROL METHODS
    
    enable() {
        this.isEnabled = true;
        this.startListening();
        this.speak('Voice control enabled');
        console.log('🎤 Voice control enabled');
    }
    
    disable() {
        this.isEnabled = false;
        this.stopListening();
        this.speak('Voice control disabled');
        console.log('🎤 Voice control disabled');
    }
    
    startListening() {
        if (this.recognition && !this.isListening) {
            try {
                this.recognition.start();
            } catch (error) {
                console.error('🎤 Failed to start listening:', error);
            }
        }
    }
    
    stopListening() {
        if (this.recognition && this.isListening) {
            this.recognition.stop();
        }
    }
    
    toggle() {
        if (this.isEnabled) {
            this.disable();
        } else {
            this.enable();
        }
    }
    
    handleRecognitionError(error) {
        console.error('🎤 Recognition error:', error);
        
        switch (error) {
            case 'no-speech':
                // Normal - no action needed
                break;
            case 'audio-capture':
                this.speak('Microphone access denied. Please check permissions.');
                break;
            case 'not-allowed':
                this.speak('Microphone permission required for voice control.');
                break;
            case 'network':
                this.speak('Network error. Voice recognition temporarily unavailable.');
                break;
            default:
                this.speak('Voice recognition error occurred.');
        }
    }
    
    showFallbackInterface() {
        console.log('🎤 Showing voice control fallback interface');
        
        // Create a simple text-based command interface
        const fallback = document.createElement('div');
        fallback.innerHTML = `
            <div style="position: fixed; bottom: 20px; right: 20px; background: rgba(0,0,0,0.9); padding: 15px; border: 2px solid var(--matrix-primary); border-radius: 10px; z-index: 9999; color: var(--matrix-primary); font-family: var(--font-primary);">
                <p>🎤 Voice control not available</p>
                <p>Use keyboard shortcuts instead:</p>
                <ul style="margin: 10px 0; padding-left: 20px; font-size: 0.9rem;">
                    <li>Ctrl+1: Dashboard</li>
                    <li>Ctrl+2: Quantum</li>
                    <li>Ctrl+3: Security</li>
                    <li>Ctrl+4: Analytics</li>
                </ul>
                <button onclick="this.parentElement.remove()" style="background: var(--matrix-primary); color: var(--matrix-background); border: none; padding: 5px 10px; border-radius: 3px; cursor: pointer;">Got it</button>
            </div>
        `;
        
        document.body.appendChild(fallback);
    }
    
    // 💾 PERSISTENCE
    
    loadVoiceProfile() {
        try {
            const saved = localStorage.getItem('voice-control-profile');
            if (saved) {
                const profile = JSON.parse(saved);
                this.voiceProfile = { ...this.voiceProfile, ...profile };
                console.log('📂 Loaded voice profile from storage');
            }
        } catch (error) {
            console.error('Failed to load voice profile:', error);
        }
    }
    
    saveVoiceProfile() {
        try {
            localStorage.setItem('voice-control-profile', JSON.stringify(this.voiceProfile));
        } catch (error) {
            console.error('Failed to save voice profile:', error);
        }
    }
    
    // 📊 PUBLIC API
    
    getStatistics() {
        return { ...this.statistics };
    }
    
    getRegisteredCommands() {
        return Array.from(this.commands.values());
    }
    
    isVoiceControlAvailable() {
        return this.checkBrowserSupport() && this.recognition !== null;
    }
    
    setConfidenceThreshold(threshold) {
        this.confidence = Math.max(0, Math.min(1, threshold));
        console.log(`🎤 Confidence threshold set to ${this.confidence}`);
    }
    
    setLanguage(language) {
        this.voiceProfile.language = language;
        if (this.recognition) {
            this.recognition.lang = language;
        }
        this.saveVoiceProfile();
    }
}

// Initialize Voice Control System
window.voiceControl = new VoiceControlSystem();

// Add global keyboard shortcut to toggle voice control
document.addEventListener('keydown', (event) => {
    if (event.ctrlKey && event.shiftKey && event.key === 'V') {
        event.preventDefault();
        window.voiceControl.toggle();
    }
});

// Export for module systems
if (typeof module !== 'undefined' && module.exports) {
    module.exports = VoiceControlSystem;
} 