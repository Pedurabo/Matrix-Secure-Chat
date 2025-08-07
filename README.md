# 🔮 Matrix Secure Chat

A secure, real-time chat application with Matrix-style interface built with Electron and WebSocket technology.

![Matrix Chat](https://img.shields.io/badge/Matrix-Chat-green?style=for-the-badge&logo=matrix)
![Electron](https://img.shields.io/badge/Electron-28.0.0-blue?style=for-the-badge&logo=electron)
![Node.js](https://img.shields.io/badge/Node.js-18+-green?style=for-the-badge&logo=node.js)
![WebSocket](https://img.shields.io/badge/WebSocket-Real--time-orange?style=for-the-badge)

## 🌟 Features

- **🔐 Secure Communication** - End-to-end encrypted messaging
- **🎨 Matrix-Style Interface** - Classic green terminal aesthetic with matrix rain effect
- **💻 Desktop Application** - Cross-platform Electron app
- **🌐 Real-time Messaging** - WebSocket-based instant communication
- **🤖 AI Integration** - Automated responses and chat assistance
- **📱 Multi-client Support** - Multiple users can connect simultaneously
- **🔧 CI/CD Pipeline** - Automated testing and deployment
- **📊 Connection Monitoring** - Real-time connection status and latency tracking

## 🚀 Quick Start

### Prerequisites

- Node.js 18+ 
- npm or yarn
- Git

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

## 🏗️ Architecture

### Components

- **Electron App** (`main.js`) - Desktop application main process
- **WebSocket Server** (`websocket_server.js`) - Real-time communication server
- **Matrix Interface** (`public/matrix_chat_csp_fixed.html`) - User interface
- **CI/CD Pipeline** (`.github/workflows/ci-cd-pipeline.yml`) - Automated testing and deployment

### Technology Stack

- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Backend**: Node.js, WebSocket (ws)
- **Desktop**: Electron
- **Testing**: Jest, ESLint, Prettier
- **CI/CD**: GitHub Actions

## 📁 Project Structure

```
Matrix-Secure-Chat/
├── public/                          # Frontend assets
│   ├── matrix_chat_csp_fixed.html   # Main chat interface
│   └── test_matrix_chat_browser.html # Browser test interface
├── tests/                           # Test suite
│   ├── integration.test.js          # WebSocket integration tests
│   └── setup.js                     # Test configuration
├── .github/workflows/               # CI/CD pipeline
│   └── ci-cd-pipeline.yml          # GitHub Actions workflow
├── main.js                          # Electron main process
├── websocket_server.js              # WebSocket server
├── package.json                     # Project configuration
├── jest.config.js                   # Jest test configuration
└── README.md                        # Project documentation
```

## 🧪 Testing

### Run All Tests
```bash
npm test
```

### Run Specific Test Types
```bash
npm run test:integration    # Integration tests
npm run test:performance    # Performance tests
npm run test:coverage       # Test coverage report
```

### Code Quality
```bash
npm run lint               # ESLint code checking
npm run format             # Prettier code formatting
npm run audit              # Security audit
```

## 🔧 Development

### Development Mode
```bash
npm run dev
```

### Build Application
```bash
npm run build
```

### Package for Distribution
```bash
npm run dist
```

## 🌐 WebSocket Server

The WebSocket server provides real-time communication capabilities:

- **Port**: 8081
- **Protocol**: WebSocket (ws://)
- **Features**:
  - Multi-client support
  - Message broadcasting
  - AI response generation
  - Connection monitoring
  - Ping/pong health checks

### Server Endpoints

- `ws://localhost:8081` - WebSocket connection
- `http://localhost:8081` - HTTP status endpoint

## 🔐 Security Features

- **Content Security Policy** - XSS protection
- **Input Validation** - Message sanitization
- **Connection Encryption** - Secure WebSocket connections
- **Error Handling** - Graceful error management
- **Security Scanning** - Automated vulnerability detection

## 📊 CI/CD Pipeline

The project includes a comprehensive CI/CD pipeline with:

### Stages
1. **Quality Assurance** - Code linting and formatting
2. **Unit Testing** - Automated test execution
3. **Integration Testing** - WebSocket and API testing
4. **Security Scanning** - Vulnerability assessment
5. **Performance Testing** - Load and stress testing
6. **Build & Package** - Multi-platform builds
7. **Deployment** - Automated deployment to environments

### Triggers
- Push to `main` branch
- Pull requests
- Release creation

## 🎮 Usage

### Desktop Application

1. **Connect** - Click "Connect" to establish WebSocket connection
2. **Send Messages** - Type in the input field and press Enter or click "Send"
3. **Clear Chat** - Click "Clear" to remove all messages
4. **Test Connection** - Click "Test" to send a ping message
5. **Disconnect** - Click "Disconnect" to close the connection

### Browser Testing

Open `public/test_matrix_chat_browser.html` in your browser for web-based testing.

## 🔧 Configuration

### Environment Variables

- `PORT` - WebSocket server port (default: 8081)
- `NODE_ENV` - Environment mode (development/production)

### Customization

- **Matrix Rain Effect** - Modify `initializeMatrixRain()` in the HTML file
- **Color Scheme** - Update CSS variables in the stylesheet
- **Server Settings** - Configure WebSocket server in `websocket_server.js`

## 🐛 Troubleshooting

### Common Issues

1. **Connection Failed**
   - Ensure WebSocket server is running
   - Check port 8081 is available
   - Verify firewall settings

2. **Electron App Won't Start**
   - Check Node.js version (18+ required)
   - Reinstall dependencies: `npm install`
   - Clear Electron cache

3. **Tests Failing**
   - Ensure WebSocket server is running
   - Check test environment setup
   - Verify Jest configuration

### Debug Mode

Enable debug logging by setting `NODE_ENV=development` before starting the application.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes
4. Run tests: `npm test`
5. Commit your changes: `git commit -m 'Add feature'`
6. Push to the branch: `git push origin feature-name`
7. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Matrix movie aesthetic inspiration
- Electron team for the desktop framework
- WebSocket community for real-time communication standards
- GitHub Actions for CI/CD automation

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/Pedurabo/Matrix-Secure-Chat/issues)
- **Discussions**: [GitHub Discussions](https://github.com/Pedurabo/Matrix-Secure-Chat/discussions)
- **Wiki**: [Project Wiki](https://github.com/Pedurabo/Matrix-Secure-Chat/wiki)

---

**🔮 Welcome to the Matrix... The chat is calling.** 