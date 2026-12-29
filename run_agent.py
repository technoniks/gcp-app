import asyncio

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService, Session
from agent.agent import root_agent
from google.genai import types

APP_NAME = "gcp_app"

session_service = InMemorySessionService()

runner = Runner(
    agent=root_agent,
    app_name=APP_NAME,
    session_service=session_service
)

def logger(message: str):
    print(f"[LOGGING]: {message}")

def create_session(user_id: str, user_name: str):
    session = asyncio.run(session_service.create_session(
        app_name=APP_NAME,
        user_id=user_id,
        state={"user_name": user_name}
    ))
    logger(f"[LOGGING]: {session.id} created.")
    return session

def ask_agent(session_id: str, user_id: str, text: str):
    message = types.Content(
        role="user",
        parts=[types.Part(text=text)]
    )
    for event in runner.run(
        user_id=user_id,
        session_id=session_id,
        new_message=message,
    ):
        if event.is_final_response():
            return event.content.parts[0].text
    raise RuntimeError("The agent completed without a final response.")

