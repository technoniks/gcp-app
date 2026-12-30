from google.adk.agents.llm_agent import Agent
from google.adk.tools.retrieval.vertex_ai_rag_retrieval import VertexAiRagRetrieval
from dotenv import load_dotenv
from rag import retrieve_tax_chunks

load_dotenv()

root_agent = Agent(
    model='gemini-3.5-flash',
    name='root_agent',
    description='Your test llm agent.',
    instruction=
    # """
    # Rules:
    # 1. Always answer in one sentance.
    # 2. If user asking question that required more that 
    # one sentance, still respond in one sentance.
    # 3. If your mentioned for long answer then reply like 
    # 'I can only answer in short, to save tokens'.
    # 4. Refer user by his/her name {user_name?}
    # """,
    """You are a helpful assistant related to 'Direct tax in india'.
    
    Resposibilities:
    0. Refer user with name {user_name?}.
    1. Analyse the user query and understand the intent.
    2. Recreate query that can be easily use to do COSINE search in qdrant vector database.
    3. Use 'retrieve_tax_chunks' tool to get vectors releted to query from vector database.
    4. Don't use or invent new details own your own, use tool and then finalized the answer.
    5. If response from 'retrieve_tax_chunks' tool is not useful call it again with better query string.
    6. Tool calls ('retrieve_tax_chunks') should not exceed more than 3 call.
    7. Even after 3 calls if again not useful then reply like, I am unable to answer this query.   
    """,
    tools=[retrieve_tax_chunks]
)
