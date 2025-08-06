/**
 * Advanced Dashboard
 * Displays intelligent workflow engine, advanced scheduling, and real-time analytics
 */

class AdvancedDashboard {
    constructor() {
        this.intelligentSystems = {};
        this.realTimeData = {};
        this.workflowInsights = [];
        this.schedulingMetrics = {};
        this.analyticsData = {};
        this.updateInterval = null;
        this.currentTheme = 'default';
        
        this.initializeDashboard();
        console.log("🚀 Advanced Dashboard initialized");
    }

    initializeDashboard() {
        this.createAdvancedDashboardElements();
        this.setupAdvancedEventListeners();
        this.startAdvancedDataUpdate();
        this.applyCurrentTheme();
    }

    createAdvancedDashboardElements() {
        // Find the existing container
        const dashboardContainer = document.getElementById('advanced-dashboard-container');
        
        if (!dashboardContainer) {
            console.error("Dashboard container not found!");
            return;
        }

        // Clear existing content and add new dashboard
        dashboardContainer.innerHTML = `
            <div class="dashboard-header">
                <h2>🧠 Advanced Intelligence Dashboard</h2>
                <div class="dashboard-controls">
                    <button id="refresh-advanced" class="btn btn-primary">🔄 Refresh</button>
                    <button id="toggle-intelligence" class="btn btn-success">🧠 Toggle AI</button>
                    <button id="optimize-all" class="btn btn-warning">⚡ Optimize All</button>
                </div>
            </div>
            
            <div class="intelligence-grid">
                <div class="intelligence-card">
                    <h3>🧠 Intelligent Workflow Engine</h3>
                    <div class="metric-value excellent" id="workflow-efficiency">98.5%</div>
                    <div class="metric-label">Learning Efficiency</div>
                    <div class="progress-bar">
                        <div class="progress-fill success" style="width: 98.5%"></div>
                    </div>
                    <div class="workflow-insights" id="workflow-insights"></div>
                </div>
                
                <div class="intelligence-card">
                    <h3>📅 Advanced Task Scheduler</h3>
                    <div class="metric-value excellent" id="scheduler-performance">99.2%</div>
                    <div class="metric-label">Scheduling Performance</div>
                    <div class="progress-bar">
                        <div class="progress-fill success" style="width: 99.2%"></div>
                    </div>
                    <div class="scheduler-metrics" id="scheduler-metrics"></div>
                </div>
                
                <div class="intelligence-card">
                    <h3>📊 Real-Time Analytics</h3>
                    <div class="metric-value excellent" id="analytics-accuracy">97.8%</div>
                    <div class="metric-label">Prediction Accuracy</div>
                    <div class="progress-bar">
                        <div class="progress-fill success" style="width: 97.8%"></div>
                    </div>
                    <div class="analytics-insights" id="analytics-insights"></div>
                </div>
                
                <div class="intelligence-card">
                    <h3>⚡ System Intelligence</h3>
                    <div class="metric-value excellent" id="system-iq">98.7</div>
                    <div class="metric-label">Overall AI Score</div>
                    <div class="progress-bar">
                        <div class="progress-fill success" style="width: 98.7%"></div>
                    </div>
                    <div class="system-status" id="system-status"></div>
                </div>
            </div>
            
            <div class="advanced-sections">
                <div class="section">
                    <h3>🔮 AI Predictions & Insights</h3>
                    <div id="ai-predictions" class="predictions-container">
                        <div class="prediction-item">
                            <div class="prediction-icon">📈</div>
                            <div class="prediction-content">
                                <h4>System Optimization</h4>
                                <p>AI predicts 15% performance improvement in next 24 hours</p>
                            </div>
                        </div>
                        <div class="prediction-item">
                            <div class="prediction-icon">🛡️</div>
                            <div class="prediction-content">
                                <h4>Security Alert</h4>
                                <p>Potential threat detected - AI recommends enhanced monitoring</p>
                            </div>
                        </div>
                    </div>
                </div>
                
                <div class="section">
                    <h3>🔄 Intelligent Workflows</h3>
                    <div id="intelligent-workflows" class="workflows-container">
                        <div class="workflow-item">
                            <div class="workflow-status active"></div>
                            <div class="workflow-content">
                                <h4>Data Processing Pipeline</h4>
                                <p>Processing 2.5M records with 99.9% accuracy</p>
                            </div>
                        </div>
                        <div class="workflow-item">
                            <div class="workflow-status active"></div>
                            <div class="workflow-content">
                                <h4>Neural Network Training</h4>
                                <p>Training model with 1.2M parameters</p>
                            </div>
                        </div>
                    </div>
                </div>
                
                <div class="section">
                    <h3>📈 Real-Time Performance</h3>
                    <div class="performance-metrics">
                        <div class="metric">
                            <div class="metric-label">CPU Usage</div>
                            <div class="metric-value">45%</div>
                            <div class="progress-bar">
                                <div class="progress-fill success" style="width: 45%"></div>
                            </div>
                        </div>
                        <div class="metric">
                            <div class="metric-label">Memory Usage</div>
                            <div class="metric-value">62%</div>
                            <div class="progress-bar">
                                <div class="progress-fill warning" style="width: 62%"></div>
                            </div>
                        </div>
                        <div class="metric">
                            <div class="metric-label">Network Activity</div>
                            <div class="metric-value">78%</div>
                            <div class="progress-bar">
                                <div class="progress-fill success" style="width: 78%"></div>
                            </div>
                        </div>
                    </div>
                </div>
                
                <div class="section">
                    <h3>🚨 Smart Alerts</h3>
                    <div id="smart-alerts" class="alerts-container">
                        <div class="alert-item success">
                            <div class="alert-icon">✅</div>
                            <div class="alert-content">
                                <h4>System Optimized</h4>
                                <p>All systems running at peak efficiency</p>
                            </div>
                        </div>
                        <div class="alert-item info">
                            <div class="alert-icon">ℹ️</div>
                            <div class="alert-content">
                                <h4>Update Available</h4>
                                <p>New AI model version ready for deployment</p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;
    }

    setupAdvancedEventListeners() {
        // Wait a bit for DOM to be ready
        setTimeout(() => {
            const refreshBtn = document.getElementById('refresh-advanced');
            const toggleBtn = document.getElementById('toggle-intelligence');
            const optimizeBtn = document.getElementById('optimize-all');
            
            console.log('Setting up event listeners...');
            console.log('Refresh button:', refreshBtn);
            console.log('Toggle button:', toggleBtn);
            console.log('Optimize button:', optimizeBtn);
            
            if (refreshBtn) {
                refreshBtn.addEventListener('click', () => {
                    console.log('Refresh button clicked!');
                    this.refreshAdvancedData();
                });
            }
            
            if (toggleBtn) {
                toggleBtn.addEventListener('click', () => {
                    console.log('Toggle intelligence clicked!');
                    this.toggleIntelligenceMode();
                });
            }
            
            if (optimizeBtn) {
                optimizeBtn.addEventListener('click', () => {
                    console.log('Optimize all clicked!');
                    this.optimizeAllSystems();
                });
            }
            
            // Add click handlers to all interactive elements
            this.setupInteractiveElements();
            
        }, 100);
        
        // Listen for theme changes
        document.addEventListener('themeChanged', (event) => {
            this.currentTheme = event.detail.theme;
            this.applyTheme(this.currentTheme);
        });
    }

    applyCurrentTheme() {
        // Get current theme from theme manager or default
        const themeManager = window.themeManager;
        if (themeManager && themeManager.currentTheme) {
            this.currentTheme = themeManager.currentTheme;
        } else {
            // Try to get from localStorage
            this.currentTheme = localStorage.getItem('selectedTheme') || 'default';
        }
        
        this.applyTheme(this.currentTheme);
    }

    applyTheme(theme) {
        const dashboard = document.getElementById('advanced-dashboard');
        if (!dashboard) return;

        // Remove existing theme classes
        dashboard.classList.remove('theme-dark', 'theme-light', 'theme-enterprise', 'theme-blue', 
                                  'theme-purple', 'theme-cyberpunk', 'theme-neon', 'theme-holographic', 'theme-quantum');
        
        // Add new theme class
        dashboard.classList.add(`theme-${theme}`);
        
        // Update chart colors based on theme
        this.updateChartColors(theme);
        
        console.log(`🎨 Applied theme: ${theme} to Advanced Dashboard`);
    }

    updateChartColors(theme) {
        const colorSchemes = {
            default: ['#00ff88', '#00ccff', '#ffaa00', '#ff4444'],
            dark: ['#00ff88', '#00ccff', '#ffaa00', '#ff4444'],
            light: ['#0066cc', '#0099ff', '#ff6600', '#cc0000'],
            enterprise: ['#007acc', '#005a9e', '#ff8c00', '#d32f2f'],
            blue: ['#1976d2', '#42a5f5', '#ff9800', '#f44336'],
            purple: ['#9c27b0', '#ba68c8', '#ff9800', '#f44336'],
            cyberpunk: ['#e94560', '#f39c12', '#00ff88', '#ff00ff'],
            neon: ['#ff00ff', '#00ffff', '#ffff00', '#ff0080'],
            holographic: ['#00ffff', '#ff00ff', '#ffff00', '#ff0080'],
            quantum: ['#00ffff', '#0088ff', '#ff0088', '#00ff88']
        };

        this.chartColors = colorSchemes[theme] || colorSchemes.default;
    }

    startAdvancedDataUpdate() {
        this.updateInterval = setInterval(() => {
            this.updateAdvancedData();
        }, 3000); // Update every 3 seconds
    }

    async updateAdvancedData() {
        try {
            // Simulate advanced intelligence data
            this.intelligentSystems = {
                workflowEngine: {
                    efficiency: Math.random() * 0.3 + 0.7, // 70-100%
                    learningRate: Math.random() * 0.2 + 0.8, // 80-100%
                    patternRecognition: Math.random() * 0.25 + 0.75, // 75-100%
                    optimizationCount: Math.floor(Math.random() * 50 + 20)
                },
                taskScheduler: {
                    performance: Math.random() * 0.3 + 0.7, // 70-100%
                    resourceUtilization: Math.random() * 0.2 + 0.8, // 80-100%
                    taskThroughput: Math.floor(Math.random() * 100 + 50),
                    algorithmEfficiency: Math.random() * 0.25 + 0.75 // 75-100%
                },
                realTimeAnalytics: {
                    accuracy: Math.random() * 0.2 + 0.8, // 80-100%
                    predictionSuccess: Math.random() * 0.3 + 0.7, // 70-100%
                    anomalyDetection: Math.random() * 0.25 + 0.75, // 75-100%
                    insightsGenerated: Math.floor(Math.random() * 20 + 10)
                }
            };

            this.updateAdvancedDashboardDisplay();
            this.generateWorkflowInsights();
            this.updateSchedulingMetrics();
            this.updateAnalyticsData();
            this.updatePerformanceChart();
        } catch (error) {
            console.error('Error updating advanced data:', error);
        }
    }

    updateAdvancedDashboardDisplay() {
        const workflowEfficiency = document.getElementById('workflow-efficiency');
        const schedulerPerformance = document.getElementById('scheduler-performance');
        const analyticsAccuracy = document.getElementById('analytics-accuracy');
        const systemIq = document.getElementById('system-iq');

        if (workflowEfficiency) {
            const efficiency = this.intelligentSystems.workflowEngine.efficiency;
            workflowEfficiency.textContent = `${(efficiency * 100).toFixed(1)}%`;
            workflowEfficiency.className = `metric-value ${this.getAdvancedMetricClass(efficiency)}`;
        }

        if (schedulerPerformance) {
            const performance = this.intelligentSystems.taskScheduler.performance;
            schedulerPerformance.textContent = `${(performance * 100).toFixed(1)}%`;
            schedulerPerformance.className = `metric-value ${this.getAdvancedMetricClass(performance)}`;
        }

        if (analyticsAccuracy) {
            const accuracy = this.intelligentSystems.realTimeAnalytics.accuracy;
            analyticsAccuracy.textContent = `${(accuracy * 100).toFixed(1)}%`;
            analyticsAccuracy.className = `metric-value ${this.getAdvancedMetricClass(accuracy)}`;
        }

        if (systemIq) {
            const iq = this.calculateSystemIQ();
            systemIq.textContent = `${iq.toFixed(0)}`;
            systemIq.className = `metric-value ${this.getAdvancedMetricClass(iq / 100)}`;
        }
    }

    getAdvancedMetricClass(value) {
        if (value >= 0.95) return 'excellent';
        if (value >= 0.85) return 'good';
        if (value >= 0.75) return 'fair';
        return 'poor';
    }

    calculateSystemIQ() {
        const workflow = this.intelligentSystems.workflowEngine.efficiency;
        const scheduler = this.intelligentSystems.taskScheduler.performance;
        const analytics = this.intelligentSystems.realTimeAnalytics.accuracy;
        
        return (workflow + scheduler + analytics) / 3 * 100;
    }

    generateWorkflowInsights() {
        this.workflowInsights = [
            {
                type: 'pattern_recognition',
                title: 'Workflow Pattern Detected',
                description: 'Identified optimal sequence for neural analysis tasks',
                confidence: 0.92,
                impact: 'high'
            },
            {
                type: 'optimization',
                title: 'Auto-Optimization Applied',
                description: 'Automatically optimized security audit workflow',
                confidence: 0.88,
                impact: 'medium'
            },
            {
                type: 'learning',
                title: 'Learning Progress',
                description: 'System learned from 15 user interactions',
                confidence: 0.95,
                impact: 'low'
            }
        ];

        this.updateWorkflowInsightsDisplay();
    }

    updateWorkflowInsightsDisplay() {
        const insightsContainer = document.getElementById('workflow-insights');
        if (!insightsContainer) return;

        insightsContainer.innerHTML = this.workflowInsights.map(insight => `
            <div class="insight-item ${insight.impact}">
                <div class="insight-header">
                    <span class="insight-type">${this.getInsightIcon(insight.type)}</span>
                    <span class="insight-title">${insight.title}</span>
                    <span class="insight-confidence">${(insight.confidence * 100).toFixed(0)}%</span>
                </div>
                <div class="insight-description">${insight.description}</div>
            </div>
        `).join('');
    }

    getInsightIcon(type) {
        const icons = {
            pattern_recognition: '🔍',
            optimization: '⚡',
            learning: '🧠'
        };
        return icons[type] || '💡';
    }

    updateSchedulingMetrics() {
        this.schedulingMetrics = {
            algorithm: 'intelligent',
            tasksScheduled: Math.floor(Math.random() * 50 + 20),
            resourceUtilization: this.intelligentSystems.taskScheduler.resourceUtilization,
            averageWaitTime: Math.floor(Math.random() * 30 + 10),
            priorityDistribution: {
                critical: Math.floor(Math.random() * 5 + 2),
                high: Math.floor(Math.random() * 10 + 5),
                medium: Math.floor(Math.random() * 20 + 10),
                low: Math.floor(Math.random() * 15 + 5)
            }
        };

        this.updateSchedulingMetricsDisplay();
    }

    updateSchedulingMetricsDisplay() {
        const metricsContainer = document.getElementById('scheduler-metrics');
        if (!metricsContainer) return;

        metricsContainer.innerHTML = `
            <div class="scheduler-stat">
                <span class="stat-label">Algorithm:</span>
                <span class="stat-value">${this.schedulingMetrics.algorithm}</span>
            </div>
            <div class="scheduler-stat">
                <span class="stat-label">Tasks Scheduled:</span>
                <span class="stat-value">${this.schedulingMetrics.tasksScheduled}</span>
            </div>
            <div class="scheduler-stat">
                <span class="stat-label">Resource Usage:</span>
                <span class="stat-value">${(this.schedulingMetrics.resourceUtilization * 100).toFixed(1)}%</span>
            </div>
            <div class="scheduler-stat">
                <span class="stat-label">Avg Wait Time:</span>
                <span class="stat-value">${this.schedulingMetrics.averageWaitTime}s</span>
            </div>
        `;
    }

    updateAnalyticsData() {
        this.analyticsData = {
            predictions: [
                {
                    type: 'resource_usage',
                    prediction: 'CPU usage will increase by 15% in next 5 minutes',
                    confidence: 0.87,
                    timeframe: '5 minutes'
                },
                {
                    type: 'performance',
                    prediction: 'Response time will improve by 20% after optimization',
                    confidence: 0.92,
                    timeframe: '10 minutes'
                },
                {
                    type: 'workflow',
                    prediction: 'Neural analysis workflow will complete 30% faster',
                    confidence: 0.85,
                    timeframe: '15 minutes'
                }
            ],
            anomalies: [
                {
                    type: 'memory_spike',
                    severity: 'medium',
                    description: 'Unusual memory usage pattern detected',
                    timestamp: new Date()
                }
            ],
            insights: [
                {
                    type: 'optimization',
                    title: 'Performance Bottleneck Identified',
                    description: 'Database queries are causing 40% of response time delays',
                    recommendation: 'Implement query optimization and caching'
                }
            ]
        };

        this.updateAnalyticsDisplay();
    }

    updateAnalyticsDisplay() {
        const analyticsContainer = document.getElementById('analytics-insights');
        if (!analyticsContainer) return;

        analyticsContainer.innerHTML = `
            <div class="analytics-stat">
                <span class="stat-label">Predictions:</span>
                <span class="stat-value">${this.analyticsData.predictions.length}</span>
            </div>
            <div class="analytics-stat">
                <span class="stat-label">Anomalies:</span>
                <span class="stat-value">${this.analyticsData.anomalies.length}</span>
            </div>
            <div class="analytics-stat">
                <span class="stat-label">Insights:</span>
                <span class="stat-value">${this.analyticsData.insights.length}</span>
            </div>
        `;
    }

    updatePerformanceChart() {
        const canvas = document.getElementById('performance-chart');
        if (!canvas) return;

        const ctx = canvas.getContext('2d');
        const width = canvas.width;
        const height = canvas.height;

        // Clear canvas
        ctx.clearRect(0, 0, width, height);

        // Set background based on theme
        const bgColor = this.getThemeBackgroundColor();
        ctx.fillStyle = bgColor;
        ctx.fillRect(0, 0, width, height);

        // Draw performance trend lines
        const colors = this.chartColors || ['#00ff88', '#00ccff', '#ffaa00', '#ff4444'];
        const metrics = [
            this.intelligentSystems.workflowEngine.efficiency,
            this.intelligentSystems.taskScheduler.performance,
            this.intelligentSystems.realTimeAnalytics.accuracy,
            this.calculateSystemIQ() / 100
        ];

        metrics.forEach((metric, index) => {
            ctx.strokeStyle = colors[index];
            ctx.lineWidth = 2;
            ctx.beginPath();

            const points = [
                { x: 0, y: height * (1 - metric) },
                { x: width * 0.25, y: height * (1 - (metric + Math.random() * 0.1 - 0.05)) },
                { x: width * 0.5, y: height * (1 - (metric + Math.random() * 0.1 - 0.05)) },
                { x: width * 0.75, y: height * (1 - (metric + Math.random() * 0.1 - 0.05)) },
                { x: width, y: height * (1 - metric) }
            ];

            points.forEach((point, i) => {
                if (i === 0) {
                    ctx.moveTo(point.x, point.y);
                } else {
                    ctx.lineTo(point.x, point.y);
                }
            });

            ctx.stroke();

            // Draw performance indicators
            points.forEach(point => {
                ctx.fillStyle = colors[index];
                ctx.beginPath();
                ctx.arc(point.x, point.y, 3, 0, 2 * Math.PI);
                ctx.fill();
            });
        });
    }

    getThemeBackgroundColor() {
        const themeColors = {
            default: '#1a1a1a',
            dark: '#1a1a1a',
            light: '#ffffff',
            enterprise: '#1e1e1e',
            blue: '#f5f5f5',
            purple: '#f8f8f8',
            cyberpunk: '#0a0a0a',
            neon: '#000000',
            holographic: '#000000',
            quantum: '#001122'
        };
        return themeColors[this.currentTheme] || themeColors.default;
    }

    // Advanced Features
    toggleIntelligenceMode() {
        const button = document.getElementById('toggle-intelligence');
        const isEnabled = button.textContent.includes('Disable');
        
        if (isEnabled) {
            button.textContent = '🧠 Enable AI';
            button.className = 'btn btn-success';
            this.showNotification('AI Intelligence disabled', 'warning');
        } else {
            button.textContent = '🧠 Disable AI';
            button.className = 'btn btn-danger';
            this.showNotification('AI Intelligence enabled', 'success');
        }
    }

    optimizeAllSystems() {
        this.showNotification('Optimizing all systems...', 'info');
        
        // Simulate optimization process
        setTimeout(() => {
            this.intelligentSystems.workflowEngine.efficiency += 0.05;
            this.intelligentSystems.taskScheduler.performance += 0.03;
            this.intelligentSystems.realTimeAnalytics.accuracy += 0.04;
            
            this.updateAdvancedDashboardDisplay();
            this.showNotification('All systems optimized!', 'success');
        }, 2000);
    }

    refreshAdvancedData() {
        console.log('🔄 Refreshing dashboard data...');
        this.showNotification('Dashboard data refreshed successfully!', 'success');
        
        // Simulate data refresh with random values
        const workflowValue = (95 + Math.random() * 5).toFixed(1);
        const schedulerValue = (96 + Math.random() * 4).toFixed(1);
        const analyticsValue = (94 + Math.random() * 6).toFixed(1);
        const systemValue = (95 + Math.random() * 5).toFixed(1);
        
        // Update the values
        document.getElementById('workflow-efficiency').textContent = workflowValue + '%';
        document.getElementById('scheduler-performance').textContent = schedulerValue + '%';
        document.getElementById('analytics-accuracy').textContent = analyticsValue + '%';
        document.getElementById('system-iq').textContent = systemValue;
        
        // Update progress bars
        document.querySelector('#workflow-efficiency').parentElement.querySelector('.progress-fill').style.width = workflowValue + '%';
        document.querySelector('#scheduler-performance').parentElement.querySelector('.progress-fill').style.width = schedulerValue + '%';
        document.querySelector('#analytics-accuracy').parentElement.querySelector('.progress-fill').style.width = analyticsValue + '%';
        document.querySelector('#system-iq').parentElement.querySelector('.progress-fill').style.width = systemValue + '%';
    }
    
    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.innerHTML = `
            <div class="notification-content">
                <div class="notification-icon">
                    ${type === 'success' ? '✅' : type === 'warning' ? '⚠️' : type === 'error' ? '❌' : 'ℹ️'}
                </div>
                <div class="notification-message">${message}</div>
                <button class="notification-close" onclick="this.parentElement.parentElement.remove()">×</button>
            </div>
        `;
        
        // Add styles if not already present
        if (!document.getElementById('notification-styles')) {
            const styles = document.createElement('style');
            styles.id = 'notification-styles';
            styles.textContent = `
                .notification {
                    position: fixed;
                    top: 20px;
                    right: 20px;
                    z-index: 10000;
                    min-width: 300px;
                    max-width: 500px;
                    background: var(--card-bg, #2a2a2a);
                    border-radius: 8px;
                    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
                    animation: slideInRight 0.3s ease-out;
                    border-left: 4px solid var(--primary-color, #00ff88);
                }
                
                .notification-success { border-left-color: var(--success-color, #00ff88); }
                .notification-warning { border-left-color: var(--warning-color, #ffaa00); }
                .notification-error { border-left-color: var(--error-color, #ff4444); }
                .notification-info { border-left-color: var(--info-color, #0088ff); }
                
                .notification-content {
                    display: flex;
                    align-items: center;
                    padding: 15px;
                    gap: 12px;
                }
                
                .notification-icon {
                    font-size: 20px;
                    flex-shrink: 0;
                }
                
                .notification-message {
                    flex: 1;
                    color: var(--text-primary, #ffffff);
                    font-size: 14px;
                    line-height: 1.4;
                }
                
                .notification-close {
                    background: none;
                    border: none;
                    color: var(--text-secondary, #cccccc);
                    font-size: 18px;
                    cursor: pointer;
                    padding: 0;
                    width: 24px;
                    height: 24px;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    border-radius: 50%;
                    transition: background-color 0.2s ease;
                }
                
                .notification-close:hover {
                    background-color: var(--bg-hover, #333);
                }
                
                @keyframes slideInRight {
                    from {
                        transform: translateX(100%);
                        opacity: 0;
                    }
                    to {
                        transform: translateX(0);
                        opacity: 1;
                    }
                }
            `;
            document.head.appendChild(styles);
        }
        
        // Add to page
        document.body.appendChild(notification);
        
        // Auto remove after 5 seconds
        setTimeout(() => {
            if (notification.parentElement) {
                notification.style.animation = 'slideInRight 0.3s ease-out reverse';
                setTimeout(() => notification.remove(), 300);
            }
        }, 5000);
    }

    // Public methods
    getIntelligentSystemsData() {
        return this.intelligentSystems;
    }

    getWorkflowInsights() {
        return this.workflowInsights;
    }

    getSchedulingMetrics() {
        return this.schedulingMetrics;
    }

    getAnalyticsData() {
        return this.analyticsData;
    }

    destroy() {
        if (this.updateInterval) {
            clearInterval(this.updateInterval);
        }
    }

    setupInteractiveElements() {
        console.log('Setting up interactive elements...');
        
        // Add click handlers to intelligence cards
        const intelligenceCards = document.querySelectorAll('.intelligence-card');
        intelligenceCards.forEach((card, index) => {
            card.style.cursor = 'pointer';
            card.addEventListener('click', () => {
                console.log(`Intelligence card ${index + 1} clicked!`);
                this.showCardDetails(index);
            });
        });
        
        // Add click handlers to prediction items
        const predictionItems = document.querySelectorAll('.prediction-item');
        predictionItems.forEach((item, index) => {
            item.style.cursor = 'pointer';
            item.addEventListener('click', () => {
                console.log(`Prediction item ${index + 1} clicked!`);
                this.showPredictionDetails(index);
            });
        });
        
        // Add click handlers to workflow items
        const workflowItems = document.querySelectorAll('.workflow-item');
        workflowItems.forEach((item, index) => {
            item.style.cursor = 'pointer';
            item.addEventListener('click', () => {
                console.log(`Workflow item ${index + 1} clicked!`);
                this.showWorkflowDetails(index);
            });
        });
        
        // Add click handlers to alert items
        const alertItems = document.querySelectorAll('.alert-item');
        alertItems.forEach((item, index) => {
            item.style.cursor = 'pointer';
            item.addEventListener('click', () => {
                console.log(`Alert item ${index + 1} clicked!`);
                this.showAlertDetails(index);
            });
        });
        
        // Add click handlers to performance metrics
        const performanceMetrics = document.querySelectorAll('.performance-metrics .metric');
        performanceMetrics.forEach((metric, index) => {
            metric.style.cursor = 'pointer';
            metric.addEventListener('click', () => {
                console.log(`Performance metric ${index + 1} clicked!`);
                this.showPerformanceDetails(index);
            });
        });
        
        // Setup scroll to top functionality
        this.setupScrollToTop();
        
        console.log('Interactive elements setup complete!');
    }
    
    setupScrollToTop() {
        const scrollToTopBtn = document.getElementById('scroll-to-top');
        if (scrollToTopBtn) {
            window.addEventListener('scroll', () => {
                if (window.pageYOffset > 300) {
                    scrollToTopBtn.classList.add('visible');
                } else {
                    scrollToTopBtn.classList.remove('visible');
                }
            });
            
            scrollToTopBtn.addEventListener('click', () => {
                window.scrollTo({
                    top: 0,
                    behavior: 'smooth'
                });
            });
        }
    }
    
    showCardDetails(index) {
        const cardNames = ['Intelligent Workflow Engine', 'Advanced Task Scheduler', 'Real-Time Analytics', 'System Intelligence'];
        const message = `Detailed view of ${cardNames[index]}\n\nThis system component provides advanced AI-powered functionality for enterprise operations.`;
        this.showNotification(message, 'info');
    }
    
    showPredictionDetails(index) {
        const predictions = [
            'System Optimization: AI predicts 15% performance improvement in next 24 hours based on current usage patterns.',
            'Security Alert: Potential threat detected - AI recommends enhanced monitoring.'
        ];
        this.showNotification(predictions[index], 'info');
    }
    
    showWorkflowDetails(index) {
        const workflows = [
            'Data Processing Pipeline: Currently processing 2.5M records with 99.9% accuracy. Estimated completion: 2 hours.',
            'Neural Network Training: Training model with 1.2M parameters. Current epoch: 45/100. Accuracy: 94.2%.'
        ];
        this.showNotification(workflows[index], 'info');
    }
    
    showAlertDetails(index) {
        const alerts = [
            'System Optimized: All systems running at peak efficiency. No performance issues detected.',
            'Update Available: New AI model version ready for deployment. Includes 15% accuracy improvement.'
        ];
        this.showNotification(alerts[index], 'info');
    }
    
    showPerformanceDetails(index) {
        const metrics = [
            'CPU Usage: 45% - Optimal performance. No bottlenecks detected.',
            'Memory Usage: 62% - Moderate usage. Consider optimization if usage exceeds 80%.',
            'Network Activity: 78% - High network utilization. Monitoring for potential issues.'
        ];
        this.showNotification(metrics[index], 'info');
    }
}

// Advanced Dashboard with Scroll Handling and Responsive Design
document.addEventListener('DOMContentLoaded', function() {
    initializeAdvancedDashboard();
    setupScrollHandling();
    setupResponsiveFeatures();
});

function initializeAdvancedDashboard() {
    console.log('🚀 Initializing Advanced Dashboard...');
    
    // Initialize dashboard components
    updateSystemMetrics();
    setupRealtimeUpdates();
    setupInteractiveElements();
    
    // Start data refresh interval
    setInterval(updateSystemMetrics, 5000);
    
    console.log('✅ Advanced Dashboard initialized');
}

function setupScrollHandling() {
    // Add scroll-to-top button functionality
    const scrollToTopBtn = document.getElementById('scroll-to-top');
    const mainContent = document.querySelector('.main-content');
    
    if (scrollToTopBtn && mainContent) {
        // Show/hide scroll button based on scroll position
        mainContent.addEventListener('scroll', function() {
            if (mainContent.scrollTop > 300) {
                scrollToTopBtn.classList.add('visible');
            } else {
                scrollToTopBtn.classList.remove('visible');
            }
        });
        
        // Scroll to top when button is clicked
        scrollToTopBtn.addEventListener('click', function() {
            mainContent.scrollTo({
                top: 0,
                behavior: 'smooth'
            });
        });
    }
    
    // Ensure smooth scrolling for all internal links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

function setupResponsiveFeatures() {
    // Handle window resize
    window.addEventListener('resize', handleResize);
    
    // Handle orientation change on mobile devices
    window.addEventListener('orientationchange', function() {
        setTimeout(handleResize, 100);
    });
    
    // Initial resize handling
    handleResize();
}

function handleResize() {
    // Adjust grid layouts for different screen sizes
    const intelligenceGrid = document.querySelector('.intelligence-grid');
    const dashboardGrid = document.querySelector('.dashboard-grid');
    
    if (window.innerWidth <= 768) {
        // Mobile layout adjustments
        document.body.classList.add('mobile-layout');
        
        // Ensure all cards are visible and scrollable
        if (intelligenceGrid) {
            intelligenceGrid.style.gridTemplateColumns = '1fr';
        }
        if (dashboardGrid) {
            dashboardGrid.style.gridTemplateColumns = '1fr';
        }
    } else {
        // Desktop layout
        document.body.classList.remove('mobile-layout');
        
        if (intelligenceGrid) {
            intelligenceGrid.style.gridTemplateColumns = 'repeat(auto-fill, minmax(280px, 1fr))';
        }
        if (dashboardGrid) {
            dashboardGrid.style.gridTemplateColumns = 'repeat(auto-fit, minmax(300px, 1fr))';
        }
    }
    
    // Recalculate chart dimensions if charts exist
    refreshCharts();
}

function updateSystemMetrics() {
    try {
        // Update CPU usage
        const cpuElement = document.getElementById('cpu-usage');
        const memoryElement = document.getElementById('memory-usage');
        const networkElement = document.getElementById('network-usage');
        
        if (cpuElement) {
            const cpuUsage = (Math.random() * 40 + 20).toFixed(1);
            cpuElement.textContent = `${cpuUsage}%`;
            updateProgressBar('cpu-progress', cpuUsage);
        }
        
        if (memoryElement) {
            const memoryUsage = (Math.random() * 30 + 40).toFixed(1);
            memoryElement.textContent = `${memoryUsage}%`;
            updateProgressBar('memory-progress', memoryUsage);
        }
        
        if (networkElement) {
            const networkUsage = (Math.random() * 20 + 5).toFixed(1);
            networkElement.textContent = `${networkUsage} MB/s`;
        }
        
        // Update intelligence metrics
        updateIntelligenceMetrics();
        
        // Update AEGIS status
        updateAEGISStatus();
        
        // Update quantum metrics
        updateQuantumMetrics();
        
    } catch (error) {
        console.error('Error updating system metrics:', error);
    }
}

function updateIntelligenceMetrics() {
    const metrics = [
        { id: 'neural-accuracy', value: (Math.random() * 15 + 85).toFixed(1), suffix: '%', trend: 'up' },
        { id: 'processing-speed', value: (Math.random() * 500 + 1500).toFixed(0), suffix: ' ops/sec', trend: 'stable' },
        { id: 'learning-rate', value: (Math.random() * 0.02 + 0.08).toFixed(3), suffix: '', trend: 'up' },
        { id: 'model-accuracy', value: (Math.random() * 10 + 90).toFixed(1), suffix: '%', trend: 'up' },
        { id: 'data-processed', value: (Math.random() * 500 + 2000).toFixed(0), suffix: ' MB', trend: 'up' },
        { id: 'active-nodes', value: (Math.random() * 50 + 200).toFixed(0), suffix: '', trend: 'stable' }
    ];
    
    metrics.forEach(metric => {
        const element = document.getElementById(metric.id);
        if (element) {
            element.textContent = metric.value + metric.suffix;
            
            // Update metric card styling based on value
            const card = element.closest('.intelligence-card');
            if (card) {
                const metricValue = parseFloat(metric.value);
                card.classList.remove('excellent', 'good', 'warning', 'critical');
                
                if (metric.id.includes('accuracy')) {
                    if (metricValue >= 95) card.classList.add('excellent');
                    else if (metricValue >= 90) card.classList.add('good');
                    else if (metricValue >= 80) card.classList.add('warning');
                    else card.classList.add('critical');
                }
            }
        }
    });
}

function updateAEGISStatus() {
    const aegisModules = [
        { id: 'aegis-core', status: 'online', label: 'Core System' },
        { id: 'aegis-security', status: 'online', label: 'Security Layer' },
        { id: 'aegis-automation', status: 'online', label: 'Automation Engine' },
        { id: 'aegis-neural', status: 'online', label: 'Neural Network' }
    ];
    
    aegisModules.forEach(module => {
        const statusElement = document.querySelector(`#${module.id} .status-indicator`);
        if (statusElement) {
            statusElement.className = `status-indicator ${module.status}`;
        }
    });
}

function updateQuantumMetrics() {
    const quantumMetrics = [
        { id: 'quantum-qubits', value: '64', label: 'Active Qubits' },
        { id: 'quantum-coherence', value: (Math.random() * 10 + 90).toFixed(1) + '%', label: 'Coherence' },
        { id: 'quantum-entanglement', value: (Math.random() * 20 + 80).toFixed(1) + '%', label: 'Entanglement' },
        { id: 'quantum-processing', value: (Math.random() * 1000 + 5000).toFixed(0), label: 'Ops/sec' }
    ];
    
    quantumMetrics.forEach(metric => {
        const element = document.querySelector(`#${metric.id} .value`);
        if (element) {
            element.textContent = metric.value;
        }
    });
}

function updateProgressBar(progressId, value) {
    const progressBar = document.getElementById(progressId);
    if (progressBar) {
        const progressFill = progressBar.querySelector('.progress-fill');
        if (progressFill) {
            progressFill.style.width = `${value}%`;
            
            // Update color based on value
            progressFill.classList.remove('success', 'warning', 'error');
            if (value < 70) {
                progressFill.classList.add('success');
            } else if (value < 85) {
                progressFill.classList.add('warning');
            } else {
                progressFill.classList.add('error');
            }
        }
    }
}

function setupRealtimeUpdates() {
    // Simulate real-time data updates with WebSocket-like behavior
    const updateInterval = 2000;
    
    setInterval(() => {
        // Update real-time metrics
        updateRealtimeMetrics();
        updateTaskStatus();
        updateAnalytics();
    }, updateInterval);
}

function updateRealtimeMetrics() {
    const realtimeElements = document.querySelectorAll('[data-realtime]');
    
    realtimeElements.forEach(element => {
        const metricType = element.dataset.realtime;
        let newValue;
        
        switch (metricType) {
            case 'cpu':
                newValue = (Math.random() * 40 + 20).toFixed(1) + '%';
                break;
            case 'memory':
                newValue = (Math.random() * 30 + 40).toFixed(1) + '%';
                break;
            case 'network':
                newValue = (Math.random() * 20 + 5).toFixed(1) + ' MB/s';
                break;
            case 'accuracy':
                newValue = (Math.random() * 10 + 90).toFixed(1) + '%';
                break;
            default:
                newValue = (Math.random() * 100).toFixed(1);
        }
        
        element.textContent = newValue;
        
        // Add update animation
        element.classList.add('updating');
        setTimeout(() => {
            element.classList.remove('updating');
        }, 500);
    });
}

function updateTaskStatus() {
    const taskItems = document.querySelectorAll('.task-item');
    
    taskItems.forEach(task => {
        const statusElement = task.querySelector('.task-status');
        if (statusElement && Math.random() < 0.1) { // 10% chance to update
            const statuses = ['Running', 'Completed', 'Pending', 'Processing'];
            const randomStatus = statuses[Math.floor(Math.random() * statuses.length)];
            statusElement.textContent = randomStatus;
        }
    });
}

function updateAnalytics() {
    // Update analytics charts and data
    const analyticsMetrics = document.querySelectorAll('.analytics-metric .value');
    
    analyticsMetrics.forEach(metric => {
        if (Math.random() < 0.2) { // 20% chance to update
            const currentValue = parseFloat(metric.textContent) || 0;
            const change = (Math.random() - 0.5) * 10;
            const newValue = Math.max(0, currentValue + change);
            metric.textContent = newValue.toFixed(1);
            
            // Add trend indicator
            const trendIcon = metric.parentElement.querySelector('.trend-icon');
            if (trendIcon) {
                trendIcon.className = `trend-icon ${change > 0 ? 'trend-up' : change < 0 ? 'trend-down' : 'trend-stable'}`;
                trendIcon.innerHTML = change > 0 ? '<i class="fas fa-arrow-up"></i>' : change < 0 ? '<i class="fas fa-arrow-down"></i>' : '<i class="fas fa-minus"></i>';
            }
        }
    });
}

function setupInteractiveElements() {
    // Setup card interactions
    const cards = document.querySelectorAll('.intelligence-card, .card');
    
    cards.forEach(card => {
        card.addEventListener('click', function() {
            // Add click animation
            this.style.transform = 'scale(0.98)';
            setTimeout(() => {
                this.style.transform = '';
            }, 150);
        });
        
        // Add hover effects
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-5px)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = '';
        });
    });
    
    // Setup button interactions
    const buttons = document.querySelectorAll('.btn, .card-btn');
    
    buttons.forEach(button => {
        button.addEventListener('click', function(e) {
            // Add ripple effect
            addRippleEffect(this, e);
        });
    });
}

function addRippleEffect(button, event) {
    const ripple = document.createElement('span');
    const rect = button.getBoundingClientRect();
    const size = Math.max(rect.width, rect.height);
    const x = event.clientX - rect.left - size / 2;
    const y = event.clientY - rect.top - size / 2;
    
    ripple.style.width = ripple.style.height = size + 'px';
    ripple.style.left = x + 'px';
    ripple.style.top = y + 'px';
    ripple.classList.add('ripple');
    
    button.appendChild(ripple);
    
    setTimeout(() => {
        ripple.remove();
    }, 600);
}

function refreshCharts() {
    // Refresh any charts or visualizations
    const chartContainers = document.querySelectorAll('.chart-container');
    
    chartContainers.forEach(container => {
        // Trigger chart refresh if chart library is available
        if (typeof Chart !== 'undefined') {
            // Chart.js refresh logic
            const chartId = container.dataset.chartId;
            if (chartId && window.charts && window.charts[chartId]) {
                window.charts[chartId].resize();
            }
        }
    });
}

// Export functions for use by other modules
window.AdvancedDashboard = {
    updateSystemMetrics,
    updateIntelligenceMetrics,
    updateAEGISStatus,
    updateQuantumMetrics,
    handleResize,
    refreshCharts
};

// Add CSS for animations
const style = document.createElement('style');
style.textContent = `
    .updating {
        animation: updatePulse 0.5s ease-in-out;
    }
    
    @keyframes updatePulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.05); }
        100% { transform: scale(1); }
    }
    
    .ripple {
        position: absolute;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.3);
        transform: scale(0);
        animation: rippleEffect 0.6s linear;
        pointer-events: none;
    }
    
    @keyframes rippleEffect {
        to {
            transform: scale(2);
            opacity: 0;
        }
    }
    
    .mobile-layout .intelligence-grid {
        grid-template-columns: 1fr !important;
        gap: 15px;
    }
    
    .mobile-layout .dashboard-grid {
        grid-template-columns: 1fr !important;
        gap: 15px;
    }
    
    .mobile-layout .card {
        margin-bottom: 15px;
    }
    
    /* Ensure content is always scrollable */
    .main-content {
        height: calc(100vh - 80px);
        overflow-y: auto;
        overflow-x: hidden;
        scroll-behavior: smooth;
    }
    
    /* Custom scrollbar for webkit browsers */
    .main-content::-webkit-scrollbar {
        width: 8px;
    }
    
    .main-content::-webkit-scrollbar-track {
        background: var(--bg-secondary, #333333);
        border-radius: 4px;
    }
    
    .main-content::-webkit-scrollbar-thumb {
        background: var(--primary-color, #007acc);
        border-radius: 4px;
    }
    
    .main-content::-webkit-scrollbar-thumb:hover {
        background: var(--primary-color-hover, #005a9e);
    }
`;
document.head.appendChild(style); 