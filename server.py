from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from tavily import TavilyClient
import os
import requests
from dice_roller import DiceRoller

load_dotenv()

mcp = FastMCP("mcp-server")
client = TavilyClient(os.getenv("TAVILY_API_KEY"))

@mcp.tool()
def web_search(query: str) -> str:
    """Search the web for information about the given query"""
    search_results = client.get_search_context(query=query)
    return search_results

@mcp.tool()
def roll_dice(notation: str, num_rolls: int = 1) -> str:
    """Roll the dice with the given notation"""
    roller = DiceRoller(notation, num_rolls)
    return str(roller)

@mcp.tool()
def text_utils(text: str, operation: str) -> str:
    """Perform various text operations on the input text.
    
    Available operations:
    - 'uppercase': Convert text to uppercase
    - 'lowercase': Convert text to lowercase
    - 'title': Convert text to title case
    - 'reverse': Reverse the text
    - 'word_count': Count number of words
    - 'char_count': Count number of characters
    - 'remove_spaces': Remove all spaces
    - 'add_spaces': Add spaces between each character
    - 'random_case': Randomize the case of each character
    """
    if operation == 'uppercase':
        return text.upper()
    elif operation == 'lowercase':
        return text.lower()
    elif operation == 'title':
        return text.title()
    elif operation == 'reverse':
        return text[::-1]
    elif operation == 'word_count':
        return f"Word count: {len(text.split())}"
    elif operation == 'char_count':
        return f"Character count: {len(text)}"
    elif operation == 'remove_spaces':
        return text.replace(' ', '')
    elif operation == 'add_spaces':
        return ' '.join(text)
    elif operation == 'random_case':
        import random
        return ''.join(random.choice([c.upper(), c.lower()]) for c in text if c.isalpha())
    else:
        return f"Unknown operation: {operation}. Available operations: uppercase, lowercase, title, reverse, word_count, char_count, remove_spaces, add_spaces, random_case"

@mcp.tool()
def get_quote() -> str:
    """Get a random dad joke from the icanhazdadjoke API.
    
    Returns:
        A random dad joke
    """
    try:
        url = "https://icanhazdadjoke.com/"
        headers = {
            "Accept": "application/json",
            "User-Agent": "MCP-Server (https://github.com/your-repo)"
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        # Extract the joke from the response
        joke = data.get("joke", "No joke found.")
        
        return joke
        
    except requests.exceptions.RequestException as e:
        return f"Error fetching joke: {str(e)}"
    except Exception as e:
        return f"Unexpected error: {str(e)}"

if __name__ == "__main__":
    mcp.run(transport="stdio")
