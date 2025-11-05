#!/usr/bin/env python3
"""
Startup script for UI Gallery MCP Hub
This script starts the MCP client that serves as a central hub for UI components.
"""

import asyncio
import sys
from mcp_client import UIGalleryMCPClient


async def run_gallery_hub():
    """Run the UI Gallery MCP Hub."""
    
    print("🌟" + "="*60)
    print("🌟            UI GALLERY MCP HUB")
    print("🌟            FREE • NO AUTH • OPEN ACCESS")
    print("🌟" + "="*60)
    print()
    
    # Create and start the MCP client
    ui_client = UIGalleryMCPClient()
    
    try:
        # Connect to all UI registries
        print("🔌 Connecting to UI registries...")
        await ui_client.connect_to_all_registries()
        
        # Get gallery overview
        print("\n📊 Generating gallery overview...")
        overview = await ui_client.get_gallery_overview()
        
        print("\n🎨" + "-"*50)
        print("🎨 GALLERY OVERVIEW")
        print("🎨" + "-"*50)
        print(f"📦 Total Registries: {overview['total_registries']}")
        print(f"✅ Connected: {overview['connected_registries']}")
        print(f"🧩 Total Components: {overview['total_components']}")
        
        print("\n🏪 AVAILABLE REGISTRIES:")
        for i, registry in enumerate(overview['registries'], 1):
            print(f"{i:2d}. 📦 {registry['name']}")
            print(f"    {registry['description']}")
            print(f"    Components: {registry['tools_count']}")
        
        print("\n🔗 CONNECTION INFO:")
        print("   Host: localhost:8000 (default)")
        print("   Protocol: HTTP")
        print("   Authentication: None")
        print("   Access: Free for all")
        
        print("\n🚀 USAGE:")
        print("   Other MCP clients can connect to this hub to access:")
        print("   • All registered UI components")
        print("   • Component search across all registries")
        print("   • Registry discovery and browsing")
        
        print("\n💡 EXAMPLE CLIENTS:")
        print("   • Claude Code")
        print("   • Cursor IDE")
        print("   • VS Code with MCP extension")
        print("   • Any MCP-compatible client")
        
        print("\n⏳ Hub is running. Press Ctrl+C to shutdown...")
        
        # Keep the hub running
        while True:
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down UI Gallery Hub...")
    except Exception as e:
        print(f"\n❌ Error: {e}")
    finally:
        await ui_client.close_connections()
        print("✅ UI Gallery Hub shutdown complete")


if __name__ == "__main__":
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    
    # Run the gallery hub
    try:
        asyncio.run(run_gallery_hub())
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"\n💥 Unexpected error: {e}")
        sys.exit(1)