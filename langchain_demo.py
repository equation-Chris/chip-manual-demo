"""用 LangChain 執行同一個查手冊流程。"""

from langchain.agents import create_agent

MODEL = "openai:gpt-5.5"
QUESTION = "A100 晶片重置後，要等多久？請附頁碼。"


def search_manual(chip: str) -> str:
    """依晶片型號查詢教學用的模擬手冊。"""
    manual = {"A100": "第 12 頁：重置後至少等待 10 毫秒。"}
    return manual.get(chip, "查無此型號")


def main() -> None:
    agent = create_agent(
        model=MODEL,
        tools=[search_manual],
        system_prompt="回答前先查手冊，再依原文回答並附頁碼。",
    )

    # 模型提出工具要求時，框架執行函式，將結果送回模型。
    result = agent.invoke({
        "messages": [{"role": "user", "content": QUESTION}],
    })
    print(result["messages"][-1].text)


if __name__ == "__main__":
    main()
