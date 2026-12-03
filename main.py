import json
from typing_extensions import Annotated
import httpx
import asyncio
from fastapi import FastAPI, Query
from pydantic import BaseModel
import uvicorn

from pathlib import Path

NOTES_PATH = Path(__file__).parent / "notes.json"
client = httpx.AsyncClient()
app = FastAPI()

class Note(BaseModel):
    title: str
    content: str

def load_notes() -> list[dict]:
    with open(NOTES_PATH, 'r', encoding='utf-8') as file:
        return json.load(file)

def save_notes(notes: list[dict]) -> None:
    with open(NOTES_PATH, 'w', encoding='utf-8') as file:
        json.dump(notes, file, ensure_ascii=False, indent=4)

@app.post("/notes")
async def create_note(note: Note):
    notes = await asyncio.to_thread(load_notes)
    notes.append(note.model_dump())
    await asyncio.to_thread(save_notes, notes)
    return {"message": "Note created successfully"}

@app.get("/search")
async def search(queries: Annotated[list[str], Query()]):
    notes = await asyncio.to_thread(load_notes)
    lower_queries = [q.lower() for q in queries]
    
    result = [
        note for note in notes
        if any(
            q in note.get('title', '').lower() or q in note.get('content', '').lower()
            for q in lower_queries
        )
    ]
    return result

@app.get("/")
async def root():
    notes = await asyncio.to_thread(load_notes)
    return {"message": "Welcome to the Notes API", "notes": notes}


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8001, reload=True)
    print("Server started at http://127.0.0.1:8001")