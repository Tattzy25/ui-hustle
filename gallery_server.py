#!/usr/bin/env python3
"""
HTTP Server for UI Gallery MCP Hub
Exposes the MCP client as an HTTP server for other clients to connect to.
"""

import asyncio
import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from mcp_client import UIGalleryMCPClient


# Create FastAPI app
app = FastAPI(
    title="UI Gallery MCP Hub",
    description="Central hub for UI components from multiple registries - FREE • NO AUTH",
    version="1.0.0"
)

# Enable CORS for all origins (since it's free and open)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods
    allow_headers=["*"],  # Allow all headers
)

# Global MCP client instance
ui_client = None


@app.on_event("startup")
async def startup_event():
    """Initialize the MCP client when server starts."""
    global ui_client
    ui_client = UIGalleryMCPClient()
    await ui_client.connect_to_all_registries()
    print("✅ UI Gallery MCP Hub initialized and connected to registries")


@app.on_event("shutdown")
async def shutdown_event():
    """Clean up MCP connections when server stops."""
    if ui_client:
        await ui_client.close_connections()
        print("✅ UI Gallery MCP Hub connections closed")


@app.get("/")
async def root():
    """Root endpoint with hub information."""
    return {
        "message": "Welcome to UI Gallery MCP Hub",
        "description": "Free central hub for UI components from multiple registries",
        "version": "1.0.0",
        "access": "Free - No authentication required",
        "endpoints": {
            "registries": "/registries",
            "components": "/components",
            "search": "/search?q={query}",
            "component": "/component/{registry}/{component}"
        }
    }


@app.get("/registries")
async def list_registries():
    """List all available UI registries."""
    if not ui_client:
        raise HTTPException(status_code=503, detail="Hub not initialized")
    
    overview = await ui_client.get_gallery_overview()
    return {
        "total_registries": overview["total_registries"],
        "connected_registries": overview["connected_registries"],
        "registries": overview["registries"]
    }


@app.get("/components")
async def list_components(registry: str = None):
    """List all components, optionally filtered by registry."""
    if not ui_client:
        raise HTTPException(status_code=503, detail="Hub not initialized")
    
    if registry:
        # Get components from specific registry
        if registry not in ui_client.clients:
            raise HTTPException(status_code=404, detail=f"Registry '{registry}' not found")
        
        tools = await ui_client.list_available_tools(registry)
        components = []
        for tool in tools:
            if tool.get("name", "").startswith("get_"):
                components.append({
                    "name": tool["name"][4:],  # Remove "get_" prefix
                    "registry": registry,
                    "description": tool.get("description", "")
                })
        
        return {
            "registry": registry,
            "components": components,
            "count": len(components)
        }
    else:
        # Get all components from all registries
        all_components = []
        for reg_name in ui_client.clients.keys():
            tools = await ui_client.list_available_tools(reg_name)
            for tool in tools:
                if tool.get("name", "").startswith("get_"):
                    all_components.append({
                        "name": tool["name"][4:],
                        "registry": reg_name,
                        "description": tool.get("description", "")
                    })
        
        return {
            "total_components": len(all_components),
            "components": all_components
        }


@app.get("/search")
async def search_components(q: str, limit: int = 20):
    """Search for components across all registries."""
    if not ui_client:
        raise HTTPException(status_code=503, detail="Hub not initialized")
    
    if not q or len(q.strip()) < 2:
        raise HTTPException(status_code=400, detail="Search query must be at least 2 characters")
    
    results = await ui_client.search_components(q.strip())
    
    return {
        "query": q,
        "results": results[:limit],
        "total_results": len(results),
        "limit": limit
    }


@app.get("/component/{registry}/{component}")
async def get_component(registry: str, component: str, variant: str = "default", style: str = "default"):
    """Get a specific UI component from a registry."""
    if not ui_client:
        raise HTTPException(status_code=503, detail="Hub not initialized")
    
    if registry not in ui_client.clients:
        raise HTTPException(status_code=404, detail=f"Registry '{registry}' not found")
    
    result = await ui_client.get_ui_component(registry, component, variant, style)
    
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    
    return {
        "component": component,
        "registry": registry,
        "variant": variant,
        "style": style,
        "data": result
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    if not ui_client:
        return {"status": "down", "message": "Hub not initialized"}
    
    return {
        "status": "healthy",
        "connected_registries": len(ui_client.clients),
        "total_registries": len(ui_client.registry_configs),
        "uptime": "running"
    }


if __name__ == "__main__":
    import uvicorn
    
    print("🌟" + "="*70)
    print("🌟                UI GALLERY MCP HUB SERVER")
    print("🌟                FREE • NO AUTH • OPEN ACCESS")
    print("🌟" + "="*70)
    print()
    print("🚀 Starting server on http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🔗 Other MCP clients can connect to this endpoint")
    print()
    
    uvicorn.run(app, host="0.0.0.0", port=8000)