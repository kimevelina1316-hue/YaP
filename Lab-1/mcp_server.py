from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os

app = FastAPI()
MD_DIR = "md_files"
os.makedirs(MD_DIR, exist_ok=True)

class CreateFile(BaseModel):
    name: str
    content: str = ""

@app.get("/files")
def list_files():
    files = [f for f in os.listdir(MD_DIR) if f.endswith(".md")]
    return {"files": files}

@app.get("/files/{name}")
def read_file(name: str):
    if not name.endswith(".md"):
        name += ".md"
    path = os.path.join(MD_DIR, name)
    if not os.path.exists(path):
        raise HTTPException(404, "File not found")
    with open(path, "r", encoding="utf-8") as f:
        return {"name": name, "content": f.read()}

@app.post("/files")
def create_file(data: CreateFile):
    name = data.name if data.name.endswith(".md") else data.name + ".md"
    path = os.path.join(MD_DIR, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(data.content)
    return {"status": "created", "name": name}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)