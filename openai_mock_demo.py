
import json

from openai_sdk_demo import search_manual

QUESTION = "A100 晶片重置後，要等多久？請附頁碼。"


def main():

    # Step 1：使用者提出問題
    print("【1. 使用者問題】")
    print(QUESTION)

    # Step 2：模擬 AI 模型提出工具呼叫要求
    mock_call = {
        "type": "function_call",
        "name": "search_manual",
        "call_id": "call_001",
        "arguments": json.dumps({"chip": "A100"})
    }

    print("\n【2. 模擬 AI 工具呼叫】")
    print(json.dumps(mock_call, ensure_ascii=False, indent=4))

    # Step 3：解析 AI 提供的參數
    args = json.loads(mock_call["arguments"])

    print("\n【3. 解析工具參數】")
    print(args)

    # Step 4：執行原始手冊搜尋函式
    passage = search_manual(chip=args["chip"])

    print("\n【4. 執行工具並取得原文】")
    print(passage)

    # Step 5：建立工具回傳結果
    tool_output = {
        "type": "function_call_output",
        "call_id": mock_call["call_id"],
        "output": passage
    }

    print("\n【5. 將工具結果送回模擬模型】")
    print(json.dumps(tool_output, ensure_ascii=False, indent=4))

    # Step 6：模擬 AI 整理最終回答
    final_answer = f"手冊查詢結果：{tool_output['output']}"

    print("\n【6. 最終回答】")
    print(final_answer)


if __name__ == "__main__":
    main()
