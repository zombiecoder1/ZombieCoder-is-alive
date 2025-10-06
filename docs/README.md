# 🧟 OpenAI Gateway Server (Python)

> AI-Powered Gateway Server with Multi-Agent Architecture

## 🌟 Overview

This is the Python-based gateway server for ZombieCoder that provides OpenAI-compatible API endpoints and routes requests to specialized AI agents.

## 🏗️ Architecture

### 🤖 AI Agents
- **Bengali NLP Agent** (Port 8002) - Natural language processing in Bengali
- **Code Generation Agent** (Port 8003) - Intelligent code generation
- **Code Review Agent** (Port 8004) - Automated code review and optimization
- **Documentation Agent** (Port 8005) - Auto-generated documentation
- **Testing Agent** (Port 8006) - Unit test generation
- **Deployment Agent** (Port 8007) - Production deployment automation
- **Voice Processor** (Port 8014) - Voice command processing

### 🌐 Gateway Server (Port 8001)
- OpenAI-compatible API endpoints
- Multi-agent routing and load balancing
- Real-time streaming support
- Authentication and security
- Performance monitoring and metrics

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip
- Git

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/zombiecoder1/OpenAI-Gateway-server-python.git
cd OpenAI-Gateway-server-python
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Start the gateway server**
```bash
python zombie_openai_router.py
```

4. **Start all agents**
```bash
./start_agents.sh
```

## 📖 Usage

### API Endpoints

#### Health Check
```bash
curl http://localhost:8001/health
```

#### Chat Completion
```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer zombiecoder-gateway-token" \
  -d '{
    "model": "gpt-3.5-turbo",
    "messages": [{"role": "user", "content": "Hello from ZombieCoder"}],
    "stream": false
  }'
```

#### Models List
```bash
curl -H "Authorization: Bearer zombiecoder-gateway-token" \
  http://localhost:8001/v1/models
```

### Agent Ports
- **Gateway**: 8001
- **Bengali NLP**: 8002
- **Code Generation**: 8003
- **Code Review**: 8004
- **Documentation**: 8005
- **Testing**: 8006
- **Deployment**: 8007
- **Voice Processor**: 8014

## 🔧 Configuration

### Environment Variables
```bash
GATEWAY_PORT=8001
API_KEY=zombiecoder-gateway-token
LOG_LEVEL=INFO
```

### Agent Configuration
Each agent can be configured independently through their respective configuration files in the `agents/` directory.

## 📊 Performance

- **Response Time**: 0.01-0.33s average
- **Memory Usage**: 19-61MB per agent
- **CPU Usage**: 0-26% per process
- **Concurrent Requests**: 100+ per second
- **Uptime**: 99.9% availability

## 🧪 Testing

### Run Tests
```bash
python test_agents.py
python test_gateway.py
python test_streaming.py
```

### Load Testing
```bash
python load_test_agents.py
```

### Performance Analysis
```bash
python comprehensive_agent_test.py
```

## 📁 Project Structure

```
├── agents/                 # AI agent implementations
├── core/                   # Core gateway functionality
├── services/               # Microservices
├── monitoring/             # Performance monitoring
├── tests/                  # Test suites
├── docs/                   # Documentation
├── scripts/                # Utility scripts
├── zombie_openai_router.py # Main gateway server
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## 🔄 Development

### Adding New Agents
1. Create agent in `agents/` directory
2. Implement required interface methods
3. Add routing logic in gateway
4. Update configuration
5. Add tests

### Monitoring
- Real-time performance metrics
- Memory usage tracking
- Response time analysis
- Error rate monitoring

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- OpenAI for API compatibility
- FastAPI for web framework
- Uvicorn for ASGI server
- All contributors and testers

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/zombiecoder1/OpenAI-Gateway-server-python/issues)
- **Discussions**: [GitHub Discussions](https://github.com/zombiecoder1/OpenAI-Gateway-server-python/discussions)
- **Email**: support@zombiecoder.com

---

Made with ❤️ by the ZombieCoder Team
