# 晶片手冊問答：OpenAI SDK 與 LangChain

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
