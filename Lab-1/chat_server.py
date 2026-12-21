from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
import os, json, httpx

app = FastAPI()
API_KEY = os.getenv("TOKENHARBOR_API_KEY") or os.getenv("DEEPSEEK_API_KEY")
MCP_URL = "http://127.0.0.1:8001"
MODEL = "deepseek-v4.1-flash:free"          # бесплатная модель на TokenHarbor
BASE_URL = "https://tokenharbor.ai/v1/chat/completions"

TOOLS = [
    {"type": "function", "function": {
        "name": "list_md_files",
        "description": "Get list of all .md files",
        "parameters": {"type": "object", "properties": {}}
    }},
    {"type": "function", "function": {
        "name": "read_md_file",
        "description": "Read content of a .md file",
        "parameters": {"type": "object", "properties": {
            "name": {"type": "string", "description": "filename"}
        }, "required": ["name"]}
    }},
    {"type": "function", "function": {
        "name": "create_md_file",
        "description": "Create a new .md file",
        "parameters": {"type": "object", "properties": {
            "name": {"type": "string"},
            "content": {"type": "string"}
        }, "required": ["name", "content"]}
    }}
]

async def call_mcp(name: str, args: dict):
    async with httpx.AsyncClient() as client:
        if name == "list_md_files":
            r = await client.get(f"{MCP_URL}/files")
            return r.json()
        elif name == "read_md_file":
            r = await client.get(f"{MCP_URL}/files/{args.get('name', '')}")
            return r.json()
        elif name == "create_md_file":
            r = await client.post(f"{MCP_URL}/files", json=args)
            return r.json()
    return {"error": "unknown tool"}

async def ask_llm(messages):
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": MODEL,
        "messages": messages,
        "tools": TOOLS,
        "tool_choice": "auto"
    }
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(BASE_URL, headers=headers, json=payload)
        r.raise_for_status()
        return r.json()["choices"][0]["message"]

@app.get("/")
async def root():
    with open("index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(f.read())

@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    history = [{"role": "system", "content": "You are a helpful assistant. You can work with local .md files using tools."}]
    try:
        while True:
            data = await ws.receive_text()
            history.append({"role": "user", "content": data})
            msg = await ask_llm(history)
            history.append(msg)

            while msg.get("tool_calls"):
                for tc in msg["tool_calls"]:
                    fn = tc["function"]["name"]
                    args = json.loads(tc["function"].get("arguments") or "{}")
                    result = await call_mcp(fn, args)
                    history.append({
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "content": json.dumps(result, ensure_ascii=False)
                    })
                msg = await ask_llm(history)
                history.append(msg)

            content = msg.get("content") or "(no text)"
            await ws.send_text(content)
    except WebSocketDisconnect:
        pass

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)