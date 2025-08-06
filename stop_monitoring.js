// Stop Monitoring Script
// Run this script to stop all AEGIS monitoring tasks

const { app, BrowserWindow, ipcMain } = require('electron');

console.log('🛑 Stopping all AEGIS monitoring tasks...');

// Clear all intervals immediately
if (global.clearAllIntervals) {
    global.clearAllIntervals();
    console.log('✅ All intervals cleared');
}

// Stop all monitoring tasks
if (global.taskManager) {
    global.taskManager.stopTask('aegis-security-monitor');
    global.taskManager.stopTask('aegis-optimization-monitor');
    global.taskManager.stopTask('aegis-neural-monitor');
    console.log('✅ All monitoring tasks stopped');
}

console.log('🎉 System monitoring stopped successfully');
console.log('💡 To restart monitoring, use the application interface or restart the app'); 