import uuid
from typing import Dict, List, Optional

import openai
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

load_dotenv()

from agents import CAMI  # noqa: E402


app = FastAPI(title="CAMI Counselor API")


class StartSessionRequest(BaseModel):
    goal: str = Field(..., examples=["reducing alcohol consumption"])
    behavior: str = Field(..., examples=["drinking alcohol"])
    model: str = Field("gpt-4o", examples=["gpt-4o"])


class StartSessionResponse(BaseModel):
    session_id: str
    message: str


class ChatRequest(BaseModel):
    message: str = Field(..., examples=["I do not think drinking is a problem."])


class ChatResponse(BaseModel):
    session_id: str
    response: str
    history: List[str]


sessions: Dict[str, CAMI] = {}


def strip_speaker_prefix(text: str, speaker: str) -> str:
    prefix = f"{speaker}:"
    if text.strip().lower().startswith(prefix.lower()):
        return text.strip()
    return f"{prefix} {text.strip()}"


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/sessions", response_model=StartSessionResponse)
def start_session(request: StartSessionRequest) -> StartSessionResponse:
    session_id = str(uuid.uuid4())
    sessions[session_id] = CAMI(
        goal=request.goal,
        behavior=request.behavior,
        model=request.model,
    )
    return StartSessionResponse(
        session_id=session_id,
        message="Counselor: Hello. How are you?",
    )


@app.post("/sessions/{session_id}/chat", response_model=ChatResponse)
def chat(session_id: str, request: ChatRequest) -> ChatResponse:
    counselor: Optional[CAMI] = sessions.get(session_id)
    if counselor is None:
        raise HTTPException(status_code=404, detail="Unknown session_id")

    client_message = strip_speaker_prefix(request.message, "Client")
    counselor.receive(client_message)
    try:
        response = counselor.reply()
    except openai.AuthenticationError as exc:
        raise HTTPException(
            status_code=401,
            detail="OpenAI authentication failed. Check OPENAI_API_KEY and restart the server.",
        ) from exc
    except openai.APIStatusError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=f"OpenAI API error: {exc.message}",
        ) from exc
    except openai.OpenAIError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"OpenAI request failed: {exc}",
        ) from exc

    return ChatResponse(
        session_id=session_id,
        response=response,
        history=counselor.conversation,
    )


@app.delete("/sessions/{session_id}")
def end_session(session_id: str) -> dict:
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Unknown session_id")
    del sessions[session_id]
    return {"status": "deleted", "session_id": session_id}
