import asyncio
import json
from langchain_mcp_adapters.client import MultiServerMCPClient
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import ToolMessage

load_dotenv()  # Load environment variables from .env file


SERVERS = {
    "math":{
        "transport": "stdio",
        "command": "C:/Users/TQU2KOR/AppData/Local/Programs/Python/Python311/Scripts/uv.EXE",
        "args":[
            "run",
            "fastmcp",
            "run",
            "C:\\_MyPC\\MCP\\expence-tracker-mcp\\main.py",
        ]
    },
    "expence_tracker": {
        "transport": "stdio",
        "command": "C:/Users/TQU2KOR/AppData/Local/Programs/Python/Python311/Scripts/uv.EXE",
        "args":[
            "run",
            "fastmcp",
            "run",
            "C:\_MyPC\MCP\expence-tracker-mcp\expence.py",
        ]
    },
    
    "webz-news-search": {
      "transport": "http",
      "url": "https://news-search-mcp.webz.io/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_WEBZ_TOKEN"
      }
    }
}

async def main():
    client = MultiServerMCPClient(SERVERS)
    print("Starting MultiServerMCPClient...")
    tools = await client.get_tools()
    named_tools = {tool.name: tool for tool in tools}
    llm = ChatOpenAI(model_name="gpt-4o")

    llm_with_tool = llm.bind_tools(tools)
    
    prompt = ""

    messages = [
        ("user", prompt)
    ]
    

    while True:
        response = await llm_with_tool.ainvoke(messages)
        messages.append(response)

        if not response.tool_calls:
            print("No tool calls were made. Exiting.")
            print(response.content)
            break

        for tool_call in response.tool_calls:
            
            selected_tool = tool_call['name']
            selected_tool_args = tool_call['args']
            selected_tool_id = tool_call['id']
            
            tool_result = await named_tools[selected_tool].ainvoke(selected_tool_args)
            messages.append(ToolMessage(
                tool_call_id=selected_tool_id,
                content = json.dumps(tool_result,)
            ))



        print(f"Tool Call: {selected_tool} with args: {selected_tool_args}")
        print(f"Tool Result: {tool_result}")
        print(f"Final Response: {response.content}")
if __name__ == "__main__":
    # Run the main function in the asyncio event loop
    asyncio.run(main())
