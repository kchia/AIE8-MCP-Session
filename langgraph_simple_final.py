"""
Simple LangGraph Application with MCP Server Integration
"""

import os
from typing import Dict, Any, List, TypedDict
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.tools import tool

# Load environment variables
load_dotenv()

# Import MCP server functions directly
from server import web_search, roll_dice, text_utils, get_quote

# Define LangChain tools that wrap MCP server functions
@tool
def web_search_tool(query: str) -> str:
    """Search the web for information about the given query"""
    return web_search(query)

@tool
def roll_dice_tool(notation: str, num_rolls: int = 1) -> str:
    """Roll dice with the given notation (e.g., '2d6', '1d20')"""
    return roll_dice(notation, num_rolls)

@tool
def text_utils_tool(text: str, operation: str) -> str:
    """Process text with operations: uppercase, lowercase, reverse, word_count, char_count"""
    return text_utils(text, operation)

@tool
def get_quote_tool() -> str:
    """Get a random dad joke"""
    return get_quote()

# Define the state for our graph
class WorkflowState(TypedDict):
    messages: List[Dict[str, Any]]

def process_user_input(state: WorkflowState) -> WorkflowState:
    """Process user input with LLM and execute appropriate tools"""
    if not state["messages"]:
        return state
    
    # Initialize LLM
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.1,
        api_key=os.getenv("OPENAI_API_KEY")
    )
    
    # Bind tools to LLM
    tools = [web_search_tool, roll_dice_tool, text_utils_tool, get_quote_tool]
    llm_with_tools = llm.bind_tools(tools)
    
    # Convert messages to LangChain format
    messages = []
    for msg in state["messages"]:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            messages.append(AIMessage(content=msg["content"]))
    
    # Get AI response with tool calls
    response = llm_with_tools.invoke(messages)
    
    # Add AI message to state
    state["messages"].append({
        "role": "assistant",
        "content": response.content,
        "tool_calls": getattr(response, 'tool_calls', [])
    })
    
    # Execute tool calls if any
    if hasattr(response, 'tool_calls') and response.tool_calls:
        for tool_call in response.tool_calls:
            tool_result = tool_call["args"]
            tool_name = tool_call["name"]
            
            # Execute the appropriate tool
            if tool_name == "web_search_tool":
                result = web_search_tool.invoke(tool_result)
            elif tool_name == "roll_dice_tool":
                result = roll_dice_tool.invoke(tool_result)
            elif tool_name == "text_utils_tool":
                result = text_utils_tool.invoke(tool_result)
            elif tool_name == "get_quote_tool":
                result = get_quote_tool.invoke(tool_result)
            else:
                result = "Unknown tool"
            
            # Add tool result to state
            state["messages"].append({
                "role": "tool",
                "content": result,
                "tool_call_id": tool_call["id"]
            })
    
    # Generate final response
    final_messages = []
    for msg in state["messages"]:
        if msg["role"] == "user":
            final_messages.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            final_messages.append(AIMessage(content=msg["content"]))
        elif msg["role"] == "tool":
            final_messages.append(AIMessage(content=f"Tool result: {msg['content']}"))
    
    final_response = llm.invoke(final_messages)
    
    # Add final response to state
    state["messages"].append({
        "role": "assistant",
        "content": final_response.content
    })
    
    return state

# Create the workflow
def create_workflow():
    """Create the LangGraph workflow"""
    workflow = StateGraph(WorkflowState)
    workflow.add_node("process_input", process_user_input)
    workflow.add_edge("process_input", END)
    workflow.set_entry_point("process_input")
    return workflow.compile()

def run_examples():
    """Run example interactions"""
    print("🤖 Simple LangGraph MCP Integration")
    print("=" * 40)
    
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ Please set your OPENAI_API_KEY environment variable")
        print("Add this to your .env file: OPENAI_API_KEY=your_api_key_here")
        return
    
    app = create_workflow()
    
    examples = [
        "Search for information about LangGraph and summarize the key points",
        "Roll 2d6 dice and tell me what the total means",
        "Convert 'Hello World' to uppercase and then reverse it",
        "Tell me a joke"
    ]
    
    for example in examples:
        print(f"\n👤 User: {example}")
        
        try:
            initial_state = {
                "messages": [{"role": "user", "content": example}]
            }
            
            result = app.invoke(initial_state)
            final_message = result["messages"][-1]
            print(f"🤖 Assistant: {final_message['content']}")
            print("-" * 40)
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")

def run_interactive():
    """Run interactive mode"""
    print("🤖 Interactive LangGraph MCP Demo")
    print("=" * 40)
    print("Type 'quit' to exit")
    
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ Please set your OPENAI_API_KEY environment variable")
        return
    
    app = create_workflow()
    
    while True:
        user_input = input("\n👤 You: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("👋 Goodbye!")
            break
        
        if not user_input:
            continue
        
        try:
            initial_state = {
                "messages": [{"role": "user", "content": user_input}]
            }
            
            result = app.invoke(initial_state)
            final_message = result["messages"][-1]
            print(f"🤖 Assistant: {final_message['content']}")
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        run_interactive()
    else:
        run_examples()
