# Lab 1 — Local Chat with LLM + MCP Server

Веб-приложение с чатом, интегрированным с LLM (DeepSeek V4.1 Flash через TokenHarbor) и MCP-сервером для работы с локальными Markdown-файлами.

## Стек
- Backend: Python 3.15 + FastAPI
- Frontend: чистый HTML + JavaScript
- LLM: DeepSeek V4.1 Flash (через TokenHarbor)
- MCP-сервер: работа с `.md` файлами (список / чтение / создание)

## Структура
- `chat_server.py` — основной сервер чата (WebSocket + LLM)
- `mcp_server.py` — MCP-сервер
- `index.html` — интерфейс чата
- `md_files/` — папка с Markdown-файлами

## Установка и запуск

1. Установи зависимости:
```bash
pip install "fastapi[standard]"