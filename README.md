# PJ1 — Chip Manual AI Agent | 晶片手冊智慧代理

A multi-step AI agent built directly with the OpenAI Python SDK and Responses API, with a LangChain comparison example. All chip models, specifications and page numbers in this repository are fictional teaching data, not real hardware documentation.

## Architecture

```mermaid
flowchart TD
    A[User question] --> B[Context budget and history]
    B --> C[OpenAI Responses API]
    C --> D{Function calls?}
    D -->|Yes| E[Validate and dispatch tools]
    E --> F[Manual lookup or calculation]
    F --> G[Return results with call IDs]
    G --> C
    D -->|No| H[Answer and source references]
    H --> I[Save completed conversation turn]
```

## Features

- Direct OpenAI SDK integration; no agent framework required for the advanced version.
- Multiple function tools and iterative tool calling with call IDs.
- Strict JSON schemas, tool allowlist and argument validation.
- Multi-turn conversation history; eviction of old complete turns.
- Configurable input payload budget, output token budget, tool-call and iteration limits.
- Actual API-reported input token usage monitoring per request.
- Stateless API requests with reasoning items preserved within each tool-call chain.
- Request timeouts, limited retries and error handling.
- Seven offline unit tests with mocked API responses.

The input budget is measured in serialized UTF-8 bytes, not exact model context tokens. History is in memory and is lost on exit. This is an educational prototype, not a production RAG system.

## Quick start

Python 3.10+ is required. Set OPENAI_API_KEY securely as an environment variable or GitHub Codespaces secret. Never commit credentials. Optionally set OPENAI_MODEL to a Responses API model available to your account that supports the tool and reasoning options used here.

```bash
python -m pip install -r requirements.txt
python advanced_agent.py
```

Example interactive questions:

- DEMO-01 晶片重置後需要等待多久？請附頁碼。
- 如果獨立重置三次，累計等待時間是多少？
- 有哪些晶片型號可查詢？

Expected example: DEMO-01 requires 10 ms per reset (page 2); three independent resets require 30 ms of cumulative waiting. The actual model's tool choices may vary. Type /reset to clear history or exit to quit.

## Tests

```bash
python -m unittest -v test_advanced_agent
```

These tests require no API key and cover dispatch, invalid arguments, multi-step orchestration, conversation history, context eviction, execution limits and incomplete responses. Live API behavior must be verified separately with a valid key and compatible model.

## Files

- [advanced_agent.py](advanced_agent.py): multi-step agent, tool registry, context management and CLI.
- [test_advanced_agent.py](test_advanced_agent.py): offline tests.
- [openai_sdk_demo.py](openai_sdk_demo.py): original single-tool OpenAI SDK example.
- [langchain_demo.py](langchain_demo.py): original LangChain comparison.

---

## 原本的入門範例（保留）

用兩支 Python 程式回答同一題：「A100 晶片重置後，要等多久？」兩支程式都呼叫 `search_manual()`，從 Python 字典取得一段模擬手冊原文。型號、數值和頁碼都只是教學資料。

- [OpenAI SDK 版](openai_sdk_demo.py) 展示如何讀取模型要求的函式參數、執行工具，以及使用 `call_id` 將原文送回模型。
- [LangChain 版](langchain_demo.py) 展示如何將同一支函式註冊為工具，由框架處理模型和工具間的往返。

## 如何執行

使用 Python 3.10 以上版本，在本機環境設定 `OPENAI_API_KEY`。兩版都會呼叫 OpenAI API，需有對應模型的存取權限。如果使用其他支援工具呼叫的 OpenAI 模型，請同步修改兩支程式頂端的 `MODEL`，LangChain 版保留 `openai:` 前綴。

```sh
python -m pip install openai "langchain[openai]>=1,<2"
python openai_sdk_demo.py
python langchain_demo.py
```

依照範例資料，回答應包含「至少 10 毫秒」和「第 12 頁」。
