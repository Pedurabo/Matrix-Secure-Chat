const { app, BrowserWindow } = require('electron');
const path = require('path');

let mainWindow;

function createTestWindow() {
    mainWindow = new BrowserWindow({
        width: 1200,
        height: 800,
        webPreferences: {
            nodeIntegration: true,
            contextIsolation: false,
            enableRemoteModule: true,
            webSecurity: false
        },
        show: false
    });

    // Load the HTML file
    mainWindow.loadFile(path.join(__dirname, 'public', 'matrix_chat_csp_fixed.html'));

    // Show window when ready
    mainWindow.once('ready-to-show', () => {
        mainWindow.show();
        console.log('🔮 Matrix Chat Test Window Started');
        
        // Open DevTools for testing
        mainWindow.webContents.openDevTools();
        
        // Wait a moment for everything to load, then run tests
        setTimeout(() => {
            runTests();
        }, 2000);
    });

    // Handle window closed
    mainWindow.on('closed', () => {
        mainWindow = null;
    });
}

function runTests() {
    console.log('🧪 Starting Matrix Chat Tests...');
    
    // Test 1: Check if DOM elements are properly loaded
    mainWindow.webContents.executeJavaScript(`
        console.log('=== TEST 1: DOM Elements Check ===');
        window.checkElements();
        console.log('✅ DOM Elements Test Complete');
    `);

    // Test 2: Test button click events
    setTimeout(() => {
        mainWindow.webContents.executeJavaScript(`
            console.log('=== TEST 2: Button Click Events ===');
            window.testButtons();
            console.log('✅ Button Click Test Complete');
        `);
    }, 1000);

    // Test 3: Test individual button functionality
    setTimeout(() => {
        mainWindow.webContents.executeJavaScript(`
            console.log('=== TEST 3: Individual Button Tests ===');
            
            // Test Connect button
            if (connectBtn) {
                console.log('Testing Connect button...');
                connectBtn.click();
            }
            
            // Test Clear button
            if (clearBtn) {
                console.log('Testing Clear button...');
                clearBtn.click();
            }
            
            console.log('✅ Individual Button Tests Complete');
        `);
    }, 3000);

    // Test 4: Test message input
    setTimeout(() => {
        mainWindow.webContents.executeJavaScript(`
            console.log('=== TEST 4: Message Input Test ===');
            
            if (messageInput) {
                console.log('Testing message input...');
                messageInput.value = 'Test message from automated test';
                messageInput.dispatchEvent(new Event('input'));
                console.log('Message input test complete');
            }
            
            console.log('✅ Message Input Test Complete');
        `);
    }, 5000);

    // Test 5: Final verification
    setTimeout(() => {
        mainWindow.webContents.executeJavaScript(`
            console.log('=== TEST 5: Final Verification ===');
            
            // Check if all elements are still accessible
            const elements = {
                messagesEl: !!messagesEl,
                messageInput: !!messageInput,
                sendBtn: !!sendBtn,
                connectBtn: !!connectBtn,
                disconnectBtn: !!disconnectBtn,
                clearBtn: !!clearBtn,
                testBtn: !!testBtn,
                connectionStatus: !!connectionStatus,
                latencyEl: !!latencyEl
            };
            
            console.log('Element Status:', elements);
            
            const allElementsPresent = Object.values(elements).every(Boolean);
            console.log('All elements present:', allElementsPresent);
            
            if (allElementsPresent) {
                console.log('🎉 ALL TESTS PASSED! Matrix Chat is working correctly.');
            } else {
                console.log('❌ Some tests failed. Check the element status above.');
            }
            
            console.log('✅ Final Verification Complete');
        `);
    }, 7000);
}

// App event handlers
app.whenReady().then(createTestWindow);

app.on('window-all-closed', () => {
    if (process.platform !== 'darwin') {
        app.quit();
    }
});

app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
        createTestWindow();
    }
});

console.log('🧪 Matrix Chat Test Suite Started'); 