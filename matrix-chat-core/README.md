# 🔮 Matrix Secure Chat - Core Application

A secure, real-time chat application with Matrix-style interface built with Electron and WebSocket technology.

![Matrix Chat](https://img.shields.io/badge/Matrix-Chat-green?style=for-the-badge&logo=matrix)
![Electron](https://img.shields.io/badge/Electron-28.0.0-blue?style=for-the-badge&logo=electron)
![Node.js](https://img.shields.io/badge/Node.js-18+-green?style=for-the-badge&logo=node.js)
![WebSocket](https://img.shields.io/badge/WebSocket-Real--time-orange?style=for-the-badge)

## 🌟 Features

- **🔐 Secure Communication** - Real-time encrypted messaging
- **🎨 Matrix-Style Interface** - Classic green terminal aesthetic with matrix rain effect
- **💻 Desktop Application** - Cross-platform Electron app
- **🌐 Real-time Messaging** - WebSocket-based instant communication
- **🤖 AI Integration** - Automated responses and chat assistance
- **📱 Multi-client Support** - Multiple users can connect simultaneously

## 🚀 Quick Start

### Prerequisites

- Node.js 18+ 
- npm or yarn

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Pedurabo/Matrix-Secure-Chat.git
   cd Matrix-Secure-Chat
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start the WebSocket server**
   ```bash
   node websocket_server.js
   ```

4. **Launch the desktop application**
   ```bash
   npm start
   ```

## 📁 Core Files

```
Matrix-Secure-Chat/
├── main.js                    # Electron main process
├── websocket_server.js        # WebSocket server
├── package.json               # Project configuration
├── public/
│   └── matrix_chat.html       # Matrix chat interface
├── tests/
│   ├── integration.test.js    # Integration tests
│   └── setup.js               # Test setup
└── README.md                  # This file
```

## 🎮 Usage

1. **Connect** - Click "Connect" to establish WebSocket connection
2. **Send Messages** - Type in the input field and press Enter or click "Send"
3. **Clear Chat** - Click "Clear" to remove all messages
4. **Test Connection** - Click "Test" to send a ping message
5. **Disconnect** - Click "Disconnect" to close the connection

## 🔧 Development

### Development Mode
```bash
npm run dev
```

### Run Tests
```bash
npm test
```

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/Pedurabo/Matrix-Secure-Chat/issues)
- **Repository**: [Matrix Secure Chat](https://github.com/Pedurabo/Matrix-Secure-Chat)

---

**🔮 Welcome to the Matrix... The chat is calling.** 