import httpx
from langchain_core.tools import tool
import boto3
from langchain_aws import ChatBedrockConverse
from deepagents import create_deep_agent
import traceback
import os

os.environ["AWS_BEARER_TOKEN_BEDROCK"] = ""

client = boto3.client(
    service_name = "bedrock-runtime",
    region_name = "us-east-1"
)

REGION = "us-east-1"
MODEL_HAIKU = "us.anthropic.claude-3-5-haiku-20241022-v1:0"


SYSTEM_PROMPT_AGENT_RESPONSE = """You are an expert Magic: The Gathering assistant.

Use the available tools to answer questions about cards.

- If they ask about a specific card: use search_card
- If they ask about a type of card (red, creatures, etc.): use search_cards
- If they ask for something random: use random_card
- If it's a general MTG question that doesn't require searching: answer directly

To search_cards, use the Scryfall syntax:

- Colors: c:red, c:blue, c:black, c:white, c:green
- Types: t:creature, t:instant, t:sorcery, t:enchantment, t:artifact
- Text: o:flying, o:trample, o:deathtouch
- Combinations: c:red t:creature o:haste

Always answer in Spanish."""

@tool
def search_card(name: str) -> str:
    """Search for a Magic card by name. Accepts partial or misspelled names."""
    with httpx.Client(timeout=60.0) as client:
        print("INVOCANDO LA TOOL SEARCH_CARD")
        resp = client.get(
            "https://api.scryfall.com/cards/named",
            params={"fuzzy": name},
        )
        if resp.status_code != 200:
            return f"No encontré la carta '{name}'"

        card = resp.json()
        result = f"Nombre: {card['name']}\n"
        result += f"Tipo: {card.get('type_line', 'N/A')}\n"
        result += f"Costo de mana: {card.get('mana_cost', 'N/A')}\n"
        if card.get("oracle_text"):
            result += f"Texto: {card['oracle_text']}\n"
        if card.get("power"):
            result += f"Poder/Resistencia: {card['power']}/{card['toughness']}\n"
        if card.get("prices", {}).get("usd"):
            result += f"Precio: ${card['prices']['usd']} USD\n"
        return result


@tool
def search_cards(query: str) -> str:
    """Search for Magic cards using filters.
        Examples of queries:
        - 'c:red t:creature' = red creatures
        - 'c:blue t:instant' = blue instants
        - 't:legendary t:creature' = legendary creatures
        - 'o:flying c:white' = white cards with flying
    """
    with httpx.Client(timeout=60.0) as client:
        print("INVOCANDO LA TOOL SEARCH_CARDS")
        resp = client.get(
            "https://api.scryfall.com/cards/search",
            params={"q": query, "order": "edhrec"},
        )
        if resp.status_code != 200:
            return f"No encontré cartas con: {query}"

        cards = resp.json().get("data", [])[:5]
        result = ""
        for card in cards:
            result += f"- {card['name']} | {card.get('type_line', '')} | {card.get('mana_cost', '')}\n"
        return result


@tool
def search_random() -> str:
    """You get a random Magic: The Gathering card."""
    with httpx.Client(timeout=60.0) as client:
        print("INVOCANDO LA TOOL SEARCH_RANDOM")
        resp = client.get("https://api.scryfall.com/cards/random")
        card = resp.json()
        return f"{card['name']} - {card.get('type_line', '')} - {card.get('oracle_text', '')}"



agent = create_deep_agent(
    system_prompt=SYSTEM_PROMPT_AGENT_RESPONSE,
    model=ChatBedrockConverse(
        model=MODEL_HAIKU,
        region_name=REGION,
        temperature=0.3,
        max_tokens=2048,
        client=client
    ),
    tools=[search_card,search_cards,search_random]

)

def get_response_user(question:str)->str|None:
    try:
        result = agent.invoke({
        "messages": [{
            "role": "user",
            "content": question
            }]
        })
        return result
    except Exception as e:
        print(f"Ha ocurrido un error inesperado: {e}")
        traceback.print_exc()
        return None

