"""Real stdio MCP client/server smoke using the official SDK."""
import asyncio
import json
from pathlib import Path
import sys
import tempfile
import unittest

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from knowledge_index import Index
from test_agent_ops import fixture


class MCPIntegration(unittest.IsolatedAsyncioTestCase):
    async def test_real_client_lists_and_calls_safe_tools(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"public").mkdir()
            for name,data in fixture(root).items():
                (root/"public"/name).write_text(json.dumps(data))
            (root/"AGENT_OPS.md").write_text("Verified forecast lock diagnostic evidence.\n")
            Index(root).build()
            before={p.name:p.read_bytes() for p in (root/"public").iterdir()}
            server=StdioServerParameters(
                command=sys.executable,
                args=[str(Path(__file__).with_name("agent_mcp.py")),"--root",str(root),"--max-calls","2"])
            async with asyncio.timeout(20):
                async with stdio_client(server) as (read,write):
                    async with ClientSession(read,write) as session:
                        init=await session.initialize()
                        self.assertTrue(init.protocolVersion)
                        tools=(await session.list_tools()).tools
                        self.assertEqual({t.name for t in tools},{"health_audit","knowledge_status","knowledge_search","knowledge_context","telemetry_history","telemetry_search"})
                        self.assertTrue(all(t.annotations.readOnlyHint for t in tools))
                        result=await session.call_tool("knowledge_search",{"query":"forecast lock","limit":1})
                        self.assertFalse(result.isError)
                        payload=result.structuredContent
                        self.assertTrue(payload["ok"])
                        self.assertEqual(payload["result"][0]["source"],"AGENT_OPS.md")
                        result=await session.call_tool("health_audit",{})
                        self.assertTrue(result.structuredContent["ok"])
                        self.assertEqual(result.structuredContent["usage"]["tool_calls_remaining"],0)
                        result=await session.call_tool("health_audit",{})
                        self.assertEqual(result.structuredContent["error"],"TOOL_BUDGET_EXHAUSTED")
                        forbidden=await session.call_tool("free_feed_probe",{})
                        self.assertTrue(forbidden.isError)
            self.assertEqual(before,{p.name:p.read_bytes() for p in (root/"public").iterdir()})
            self.assertFalse((root/"backend_state"/"agent_ops.sqlite3").exists())


if __name__=="__main__":
    unittest.main()
