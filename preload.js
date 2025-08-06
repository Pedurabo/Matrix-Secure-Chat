/**
 * Preload Script for Task Manager Window
 * Enables secure IPC communication between renderer and main process
 */

const { contextBridge, ipcRenderer } = require('electron');

// Expose protected methods that allow the renderer process to use
// the ipcRenderer without exposing the entire object
contextBridge.exposeInMainWorld('electronAPI', {
  // Window controls
  minimize: () => ipcRenderer.invoke('window-minimize'),
  maximize: () => ipcRenderer.invoke('window-maximize'),
  close: () => ipcRenderer.invoke('window-close'),
  
  // Task manager API
  getTasks: () => ipcRenderer.invoke('task-manager-get-tasks'),
  startTask: (taskId) => ipcRenderer.invoke('task-manager-start-task', taskId),
  pauseTask: (taskId) => ipcRenderer.invoke('task-manager-pause-task', taskId),
  resumeTask: (taskId) => ipcRenderer.invoke('task-manager-resume-task', taskId),
  stopTask: (taskId) => ipcRenderer.invoke('task-manager-stop-task', taskId),
  getTaskStatus: (taskId) => ipcRenderer.invoke('task-manager-get-task-status', taskId),
  getOverview: () => ipcRenderer.invoke('task-manager-get-overview'),
  getPerformanceMetrics: () => ipcRenderer.invoke('task-manager-get-performance-metrics'),
  
  // Listen for task updates
  onTaskUpdate: (callback) => ipcRenderer.on('task-update', callback),
  onSystemUpdate: (callback) => ipcRenderer.on('system-update', callback),
  
  // Remove listeners
  removeAllListeners: (channel) => ipcRenderer.removeAllListeners(channel)
});

// Add window control IPC handlers
ipcRenderer.handle('window-minimize', () => {
  // This will be handled by the main process
});

ipcRenderer.handle('window-maximize', () => {
  // This will be handled by the main process
});

ipcRenderer.handle('window-close', () => {
  // This will be handled by the main process
});

console.log('🔌 Preload script loaded for Task Manager'); 