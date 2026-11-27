"""直接用 OpenAI SDK 示範一次工具呼叫。"""

import json

from openai import OpenAI

MODEL = "gpt-5.5"
QUESTION = "A100 晶片重置後，要等多久？請附頁碼。"


def search_manual(chip: str) -> str:
    """依晶片型號查詢教學用的模擬手冊。"""
    manual = {"A100": "第 12 頁：重置後至少等待 10 毫秒。"}
    return manual.get(chip, "查無此型號")


def main() -> None:
    client = OpenAI()
    tool = {
        "type": "function",
        "name": "search_manual",
        "description": search_manual.__doc__,
        "parameters": {
            "type": "object",
            "properties": {"chip": {"type": "string"}},
            "required": ["chip"],
            "additionalProperties": False,
        },
    }

    # 第一次呼叫模型，由模型讀取問題並決定傳給工具的參數。
    first = client.responses.create(
        model=MODEL,
        input=QUESTION,
        tools=[tool],
        tool_choice="required",
        parallel_tool_calls=False,
    )
    call = next(item for item in first.output if item.type == "function_call")
    args = json.loads(call.arguments)
    passage = search_manual(chip=args["chip"])

    # 將查到的原文送回模型。call_id 用來對應上一步的工具要求。
    final = client.responses.create(
        model=MODEL,
        previous_response_id=first.id,
        input=[{
            "type": "function_call_output",
            "call_id": call.call_id,
            "output": passage,
        }],
    )
    print(final.output_text)


if __name__ == "__main__":
    main()
