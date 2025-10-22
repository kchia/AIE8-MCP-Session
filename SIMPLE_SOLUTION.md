# Activity #2: Simple LangGraph MCP Solution

## Overview

This is the **simplest consolidated solution** for Activity #2, demonstrating LangGraph integration with your MCP server using an API key.

## Project Structure

```
AIE8-MCP-Session/
├── langgraph_simple_final.py    # Main LangGraph application
├── setup_env.py                 # Environment setup helper
├── server.py                    # MCP server (Activity #1)
├── dice_roller.py              # Basic dice rolling utility
├── dice_roller_numpy.py        # Advanced NumPy dice roller
├── test_server.py              # Test script for MCP server
├── pyproject.toml              # Dependencies
├── README.md                   # Main documentation
├── SIMPLE_SOLUTION.md          # This file
└── uv.lock                     # Lock file
```

## Quick Start

### 1. Set up environment

```bash
uv run python setup_env.py
```

### 2. Add your API key to .env file

Edit the `.env` file and replace `your_openai_api_key_here` with your actual OpenAI API key.

### 3. Run the application

```bash
# Run examples
uv run python langgraph_simple_final.py

# Run interactive mode
uv run python langgraph_simple_final.py --interactive
```

## What it does

The application demonstrates:

- **LangGraph workflow** with a single processing node
- **MCP tool integration** - All 4 tools from your server:
  - Web search (Tavily API)
  - Dice rolling
  - Text processing
  - Dad jokes
- **LLM-powered responses** using OpenAI GPT-4o-mini
- **Automatic tool selection** based on user input

## Example Usage

```
👤 User: Search for information about LangGraph and summarize the key points
🤖 Assistant: [LLM processes the request, calls web search tool, and provides a summary]

👤 User: Roll 2d6 dice and tell me what the total means
🤖 Assistant: [LLM calls dice tool and interprets the result]

👤 User: Convert 'Hello World' to uppercase and then reverse it
🤖 Assistant: [LLM calls text processing tool and explains the result]

👤 User: Tell me a joke
🤖 Assistant: [LLM calls the joke tool and presents the result]
```

## Architecture

```
User Input → LangGraph Workflow → LLM + Tools → Response
```

- **Single Node**: One processing node that handles everything
- **Tool Binding**: MCP functions wrapped as LangChain tools
- **State Management**: Simple TypedDict for message history
- **Error Handling**: Graceful fallbacks for all operations

## Key Features

✅ **Simple**: Single file, minimal complexity  
✅ **Complete**: All MCP tools integrated  
✅ **Interactive**: Both example and interactive modes  
✅ **Robust**: Error handling and validation  
✅ **Type Safe**: TypedDict for state management  
✅ **Clean**: Only essential files, no clutter

## Additional Files Added Back

- **`test_server.py`** - Comprehensive testing for MCP server functions
- **`dice_roller_numpy.py`** - Advanced dice rolling with NumPy for better performance

## Files Removed

- All complex implementations and test files
- Documentation files for complex approaches
- Unused utility files
- Cache directories

This is the **simplest possible solution** that demonstrates LangGraph + MCP integration with API key usage, plus essential testing and advanced utilities.
