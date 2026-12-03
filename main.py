import json
import httpx
import asyncio
from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

from pathlib import Path

NOTES_PATH = Path(__file__).parent / "notes.json"
client = httpx.AsyncClient()
app = FastAPI()

class Note(BaseModel):
    title: str
    content: str

@app.post("/notes")
async def create_note(note: Note):
    with open(NOTES_PATH, 'r') as file:
        notes = await asyncio.get_event_loop().run_in_executor(None, json.load, file)
    notes.append(note.model_dump())
    with open(NOTES_PATH, 'w') as file:
        await asyncio.get_event_loop().run_in_executor(None, json.dump, notes, file)
    return {"message": "Note created successfully"}

@app.get("/search")
async def search(query: str):
    with open(NOTES_PATH, 'r') as file:
        notes = await asyncio.get_event_loop().run_in_executor(None, json.load, file)
    result = []
    for note in notes:
        if query.lower() in note['title'].lower() or query.lower() in note['content'].lower():
            result.append(note)
    return result

@app.get("/")
async def root():
    with open(NOTES_PATH, 'r') as file:
        notes = await asyncio.get_event_loop().run_in_executor(None, json.load, file)
    return {"message": "Welcome to the Notes API", "notes": notes}


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8001, reload=True)
    print("Server started at http://127.0.0.1:8001")