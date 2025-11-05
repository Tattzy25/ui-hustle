# 🎨 UI Gallery MCP Hub Setup

## 📋 Overview

This is a **FREE • NO AUTHENTICATION • OPEN ACCESS** MCP hub that connects to multiple UI registries and provides a central gallery for other MCP clients to access UI components.

## 🚀 Quick Start

### 1. Install Python Dependencies

```bash
# Create virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\\Scripts\\activate

# Install requirements
pip install -r requirements.txt
```

### 2. Start the UI Gallery Hub Server

```bash
# Option A: Simple MCP client (console mode)
python start_gallery_hub.py

# Option B: HTTP Server (for other MCP clients to connect)
python gallery_server.py
```

### 3. Connect Other MCP Clients

Once the server is running on `http://localhost:8000`, other MCP clients can connect using:

- **Claude Code**: Add MCP server URL in settings
- **Cursor IDE**: Configure MCP connections
- **VS Code**: Use MCP extension
- **Any MCP client**: Connect to `http://localhost:8000`

## 📊 Available Registries

Your hub includes connections to **22 UI registries**:

- `@shadcn` - Official shadcn/ui components
- `@animate-ui` - Animation-focused UI components
- `@blocks` - Block-based UI components
- `@aceternity` - Modern Aceternity UI components
- `@motion-primitives` - Motion and animation primitives
- `@creative-tim` - Creative Tim UI components
- `@cult-ui` - Cult UI components
- `@hooks` - React hooks collection
- `@scrollxui` - Scroll-based UI components
- ...and 13 more registries!

## 🔧 API Endpoints

When running the HTTP server:

- `GET /` - Hub information
- `GET /registries` - List all available registries
- `GET /components` - List all components (optionally filter by registry)
- `GET /search?q=query` - Search components across all registries
- `GET /component/{registry}/{component}` - Get specific component
- `GET /health` - Health check

## 🎯 Usage Examples

### For MCP Clients:

1. **Connect to the hub** using MCP server URL: `http://localhost:8000`
2. **Discover available tools** using MCP protocol
3. **Call UI component tools** directly

### For Developers:

```python
# Example: Get a button component
import requests

response = requests.get("http://localhost:8000/component/@shadcn/button")
button_component = response.json()

# Example: Search for modal components
response = requests.get("http://localhost:8000/search?q=modal")
modal_components = response.json()
```

## 🌟 Features

- ✅ **Free Access** - No payment required
- ✅ **No Authentication** - Open for everyone
- ✅ **Multiple Registries** - 22+ UI registries connected
- ✅ **Component Search** - Search across all registries
- ✅ **HTTP API** - Standard MCP protocol
- ✅ **CORS Enabled** - Works with any client
- ✅ **Health Monitoring** - Built-in health checks

## 🛠️ Configuration

The hub automatically connects to all registries defined in your `components.json`. To add more registries:

1. Edit `components.json` and add registry URLs
2. Restart the hub server
3. The hub will automatically connect to new registries

## 🔍 Troubleshooting

### Common Issues:

1. **Registry connection failed** - The registry server might be down
2. **Python dependencies missing** - Run `pip install -r requirements.txt`
3. **Port 8000 in use** - Change port in `gallery_server.py`

### Logs:

The hub provides detailed logs showing:
- Which registries connected successfully
- How many components are available
- Search and component retrieval operations

## 📞 Support

This is a community project! Feel free to:
- Report issues with specific registries
- Suggest new registry connections
- Contribute improvements

## 🎉 Welcome to Your UI Gallery!

Your MCP hub is now ready to serve UI components to the world! 🚀