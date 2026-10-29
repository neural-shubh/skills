from langchain_core.messages import ToolMessage
from langchain_ollama import ChatOllama
from langchain_mcp_adapters.client import MultiServerMCPClient

import asyncio
import json

SERVER = {
    "research-project-copilot": {
        "transport": "stdio",
        "command": r"C:\Projects\Research Copilot\venv\Scripts\python.exe",
        "args": [
            "-m",
            "research_copilot.main",
        ],
        "cwd": r"C:\Projects\Research Copilot\src",
    }
}

async def main():

    client = MultiServerMCPClient()
    tools = await client.get_tools()

    named_tools = {}
    for tool in tools:
        named_tools[tools.name] = tool

    llm = ChatOllama(model="llama3.2:3b")
    llm_with_tools = llm.bind_tools(tools)

    prompt = (
         "List all the research projects registered in my local "
         "Search for experiments in my Person Re-ID project "
         "Compare experiment 1 and experiment 2 from my Person Re-ID project"
    )
    response = await llm_with_tools.ainvoke(prompt)

    if not getattr(response, "tool_calls", None):
        return ("\nLLM response:", response.content)

    tool_messages = []
    for tc in response.tool_calls:
        selected_tools = tc["name"]
        selected_tools_args = tc.get("args") or {}
        selected_tools_id = tc["id"]

        result = await named_tools[selected_tools].ainvoke(selected_tools_args)
        tool_messages.append(ToolMessage(tool_call_id=selected_tools_id, content=json.dumps(result)))

    final_response = await llm_with_tools.ainvoke([prompt, response, *tool_messages])
    print(f"Final response: {final_response.content}")


if __name__ == "__main__":
    asyncio.run(main())