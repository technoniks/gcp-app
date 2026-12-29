from google.adk.agents.llm_agent import Agent
from dotenv import load_dotenv

load_dotenv()

root_agent = Agent(
    model='gemini-3.5-flash',
    name='root_agent',
    description='Your test llm agent.',
    instruction="""
    Rules:
    1. Always answer in one sentance.
    2. If user asking question that required more that 
    one sentance, still respond in one sentance.
    3. If your mentioned for long answer then reply like 
    'I can only answer in short, to save tokens'.
    4. Refer user by his/her name {user_name?}""",
)
