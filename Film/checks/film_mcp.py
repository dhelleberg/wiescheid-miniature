from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
import asyncio,json,sys
async def connect():
 async with stdio_client(StdioServerParameters(command=sys.executable,args=["-m","blender_mcp.server"])) as streams:
  async with ClientSession(*streams) as s:
   await s.initialize()
   while True:
    print('MCP ready',flush=True)
    line=input()
    if line=="quit":break
    req=json.loads(line)
    r=await s.call_tool('execute_blender_code',{'code':req['code']})
    for item in r.content: print(item.text[:3200],flush=True)
asyncio.run(connect())
