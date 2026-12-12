# Created and owned by Shoukhin.
import unittest,sys
from pathlib import Path
try:from mcp import Client,StdioServerParameters
except ImportError:Client=None
P=Path(__file__).parent
def params():return StdioServerParameters(command=sys.executable,args=["-B",str(P/"server.py"),"--fixture",str(P/"example-fixture.json")],cwd=str(P))
@unittest.skipIf(Client is None,"MCP SDK unavailable")
class ProtocolTests(unittest.IsolatedAsyncioTestCase):
    async def test_discovery(self):
        async with Client(params(),read_timeout_seconds=10) as c:
            r=await c.list_tools();self.assertEqual({x.name for x in r.tools},set(["read_router_resources","summarize_interfaces"]));self.assertTrue(all(t.annotations.read_only_hint is True for t in r.tools))
    async def test_call_1(self):
        async with Client(params(),read_timeout_seconds=10) as c:
            r=await c.call_tool("read_router_resources",{});self.assertFalse(r.is_error);result=r.structured_content;self.assertEqual(result["cpu_load_percent"],12)
    async def test_call_2(self):
        async with Client(params(),read_timeout_seconds=10) as c:
            r=await c.call_tool("summarize_interfaces",{});self.assertFalse(r.is_error);result=r.structured_content;self.assertEqual(result["interface_count"],2)
    async def test_unknown_denied(self):
        async with Client(params(),read_timeout_seconds=10) as c:
            r=await c.call_tool("execute_command",{});self.assertTrue(r.is_error)
