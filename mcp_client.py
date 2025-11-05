#!/usr/bin/env python3
"""
MCP Client for UI Gallery Hub
A central hub that connects to multiple UI MCP servers and provides
a gallery of UI components for other clients to connect to.
"""

import asyncio
import json
import sys
from typing import Dict, List, Any, Optional
from fastmcp import Client
from fastmcp.transports import StreamableHttpTransport


class UIGalleryMCPClient:
    """MCP Client that serves as a UI Gallery Hub for multiple UI registries."""
    
    def __init__(self):
        self.clients: Dict[str, Client] = {}
        self.registry_configs = {
            # Core UI Registries
            "@shadcn": {
                "url": "http://localhost:8000/mcp",
                "description": "Official shadcn/ui components"
            },
            "@animate-ui": {
                "url": "https://animate-ui.com/mcp",
                "description": "Animation-focused UI components"
            },
            "@blocks": {
                "url": "https://blocks.so/mcp",
                "description": "Block-based UI components"
            },
            "@aceternity": {
                "url": "https://ui.aceternity.com/mcp",
                "description": "Modern Aceternity UI components"
            },
            "@motion-primitives": {
                "url": "https://motion-primitives.com/mcp",
                "description": "Motion and animation primitives"
            },
            # Add more registries from your components.json
            "@creative-tim": {
                "url": "https://www.creative-tim.com/ui/mcp",
                "description": "Creative Tim UI components"
            },
            "@cult-ui": {
                "url": "https://cult-ui.com/mcp",
                "description": "Cult UI components"
            },
            "@hooks": {
                "url": "https://shadcn-hooks.vercel.app/mcp",
                "description": "React hooks collection"
            },
            "@scrollxui": {
                "url": "https://www.scrollxui.dev/mcp",
                "description": "Scroll-based UI components"
            }
        }
    
    async def connect_to_registry(self, registry_name: str, registry_url: str) -> bool:
        """Connect to a specific UI registry MCP server."""
        try:
            transport = StreamableHttpTransport(registry_url)
            client = Client(transport=transport)
            await client.connect()
            self.clients[registry_name] = client
            print(f"✅ Connected to {registry_name} at {registry_url}")
            return True
        except Exception as e:
            print(f"❌ Failed to connect to {registry_name}: {e}")
            return False
    
    async def connect_to_all_registries(self):
        """Connect to all configured UI registries."""
        print("🚀 Connecting to UI registries...")
        
        tasks = []
        for registry_name, config in self.registry_configs.items():
            tasks.append(self.connect_to_registry(registry_name, config["url"]))
        
        results = await asyncio.gather(*tasks)
        successful = sum(results)
        
        print(f"\n📊 Connection Summary:")
        print(f"   Total registries: {len(self.registry_configs)}")
        print(f"   Successful connections: {successful}")
        print(f"   Failed connections: {len(self.registry_configs) - successful}")
    
    async def list_available_tools(self, registry_name: str) -> List[Dict[str, Any]]:
        """List all available tools from a specific registry."""
        if registry_name not in self.clients:
            return []
        
        try:
            client = self.clients[registry_name]
            tools = await client.list_tools()
            return tools
        except Exception as e:
            print(f"❌ Failed to list tools from {registry_name}: {e}")
            return []
    
    async def get_registry_info(self, registry_name: str) -> Dict[str, Any]:
        """Get information about a specific registry."""
        if registry_name not in self.clients:
            return {"error": "Not connected to registry"}
        
        try:
            client = self.clients[registry_name]
            # Try to get registry info using standard MCP methods
            info = {
                "name": registry_name,
                "description": self.registry_configs.get(registry_name, {}).get("description", ""),
                "connected": True,
                "tools_available": len(await self.list_available_tools(registry_name))
            }
            return info
        except Exception as e:
            return {"error": str(e)}
    
    async def get_ui_component(self, registry_name: str, component_name: str, 
                              variant: str = "default", style: str = "default") -> Dict[str, Any]:
        """Get a specific UI component from a registry."""
        if registry_name not in self.clients:
            return {"error": "Registry not connected"}
        
        try:
            client = self.clients[registry_name]
            
            # Try different tool naming patterns
            tool_name = f"get_{component_name}"
            if hasattr(client, tool_name):
                result = await getattr(client, tool_name)(variant=variant, style=style)
                return result
            
            # Fallback to generic component call
            result = await client.call_tool("get_component", {
                "name": component_name,
                "variant": variant,
                "style": style
            })
            return result
            
        except Exception as e:
            return {"error": f"Failed to get component: {e}"}
    
    async def search_components(self, query: str, 
                               registries: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """Search for UI components across all registries."""
        if registries is None:
            registries = list(self.clients.keys())
        
        results = []
        
        for registry_name in registries:
            if registry_name not in self.clients:
                continue
            
            try:
                client = self.clients[registry_name]
                
                # Try search tool
                search_result = await client.call_tool("search_components", {
                    "query": query,
                    "limit": 10
                })
                
                if search_result and not search_result.get("error"):
                    for item in search_result.get("results", []):
                        item["registry"] = registry_name
                        results.append(item)
                        
            except Exception as e:
                # Registry might not support search, continue to next
                continue
        
        return results
    
    async def get_gallery_overview(self) -> Dict[str, Any]:
        """Get an overview of all available UI components in the gallery."""
        overview = {
            "total_registries": len(self.registry_configs),
            "connected_registries": len(self.clients),
            "registries": [],
            "total_components": 0
        }
        
        for registry_name in self.clients.keys():
            registry_info = await self.get_registry_info(registry_name)
            tools = await self.list_available_tools(registry_name)
            
            registry_data = {
                "name": registry_name,
                "description": self.registry_configs[registry_name]["description"],
                "tools_count": len(tools),
                "components": []
            }
            
            # Extract component names from tools
            for tool in tools:
                if tool.get("name", "").startswith("get_"):
                    component_name = tool["name"][4:]  # Remove "get_" prefix
                    registry_data["components"].append(component_name)
            
            overview["registries"].append(registry_data)
            overview["total_components"] += len(registry_data["components"])
        
        return overview
    
    async def close_connections(self):
        """Close all MCP connections."""
        for client in self.clients.values():
            await client.close()
        print("🔌 All MCP connections closed")


async def main():
    """Main function to demonstrate the MCP client."""
    
    # Create MCP client instance
    ui_client = UIGalleryMCPClient()
    
    try:
        # Connect to all registries
        await ui_client.connect_to_all_registries()
        
        # Get gallery overview
        print("\n🎨 Getting gallery overview...")
        overview = await ui_client.get_gallery_overview()
        
        print(f"\n📊 UI Gallery Overview:")
        print(f"   Total Registries: {overview['total_registries']}")
        print(f"   Connected Registries: {overview['connected_registries']}")
        print(f"   Total Components: {overview['total_components']}")
        
        print(f"\n🏪 Available Registries:")
        for registry in overview["registries"]:
            print(f"   📦 {registry['name']}: {registry['description']}")
            print(f"      Components: {len(registry['components'])} available")
            if registry['components']:
                print(f"      Sample: {', '.join(registry['components'][:3])}...")
        
        # Example: Search for button components
        print(f"\n🔍 Searching for 'button' components...")
        button_results = await ui_client.search_components("button")
        
        if button_results:
            print(f"   Found {len(button_results)} button components:")
            for result in button_results[:5]:  # Show first 5
                print(f"   • {result.get('name', 'Unknown')} ({result.get('registry', 'Unknown')})")
        else:
            print("   No button components found")
        
        print(f"\n🎯 UI Gallery Hub is ready!")
        print(f"   Other clients can connect to this hub to access:")
        print(f"   • {overview['total_components']}+ UI components")
        print(f"   • {overview['connected_registries']} UI registries")
        print(f"   • No authentication required")
        print(f"   • Free access for all")
        
        # Keep the connection open for demonstration
        print(f"\n⏳ Press Ctrl+C to exit...")
        await asyncio.sleep(3600)  # Keep running for 1 hour
        
    except KeyboardInterrupt:
        print("\n👋 Shutting down UI Gallery Hub...")
    finally:
        await ui_client.close_connections()


if __name__ == "__main__":
    # Run the MCP client
    asyncio.run(main())