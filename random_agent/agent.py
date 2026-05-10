from google.adk.agents.llm_agent import Agent
from google.adk.tools import google_search

# API KEY should be set in the .env file with the name GOOGLE_API_KEY
# link for setting the API_KEY: https://aistudio.google.com/app/apikey
# if confused, refer to https://adk.dev/get-started/python/#update-your-agent-project

DESCRIPTION = "A helpful assistant to answer questions related to finance"
INSTRUCTION = (
    "Answer user questions to the best of your knowledge. If you don't know the answer, say you don't know. "
    "Make a google search to find the answer and provide a summary of the search results."
)

# To use Claude 3.5 Sonnet from Anthropic through OpenRouter
# model = LiteLlm(
#     model="openrouter/anthropic/claude-3-5-sonnet",
#     api_key=os.getenv("OPENROUTER_API_KEY"),
# )

# Create a root agent
root_agent = Agent(
    model="gemini-2.5-flash",
    name="root_agent",
    description=DESCRIPTION,
    instruction=INSTRUCTION,
    tools=[google_search],
)
