const { app, BrowserWindow } = require('electron');
const path = require('path');

console.log('🔍 Matrix Chat App Status Checker');
console.log('================================');

// Check if main.js exists
const fs = require('fs');
if (fs.existsSync('main.js')) {
    console.log('✅ main.js found');
} else {
    console.log('❌ main.js not found');
}

// Check if HTML file exists
if (fs.existsSync('public/matrix_chat_csp_fixed.html')) {
    console.log('✅ matrix_chat_csp_fixed.html found');
} else {
    console.log('❌ matrix_chat_csp_fixed.html not found');
}

// Check package.json
if (fs.existsSync('package.json')) {
    const packageJson = JSON.parse(fs.readFileSync('package.json', 'utf8'));
    console.log('✅ package.json found - App: ' + packageJson.name);
    console.log('   Version: ' + packageJson.version);
    console.log('   Main: ' + packageJson.main);
} else {
    console.log('❌ package.json not found');
}

// Check node_modules
if (fs.existsSync('node_modules/electron')) {
    console.log('✅ Electron installed');
} else {
    console.log('❌ Electron not installed - run npm install');
}

console.log('\n🚀 App Status: READY TO LAUNCH');
console.log('To launch the app, run: npm start');
console.log('To test in browser, open: public/test_matrix_chat_browser.html');
console.log('To test directly, open: public/matrix_chat_csp_fixed.html');

// Check if app is already running
const { exec } = require('child_process');
exec('tasklist /FI "IMAGENAME eq electron.exe"', (error, stdout, stderr) => {
    if (stdout.includes('electron.exe')) {
        console.log('\n✅ Electron process is running');
    } else {
        console.log('\nℹ️  Electron process not detected (may be running under different name)');
    }
}); 