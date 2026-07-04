"""
1.完成大模型的基本调用
2.在作业1的基础上增加提示词和输出解析器
3.完成会话记忆本地存储，要求只保留最近20条
4.完成工具调用
"""

import os
import json
from datetime import datetime
from pathlib import Path

#作业1
from langchain_openai import ChatOpenAI

chatLLM = ChatOpenAI(
    api_key="sk-2d647075281343b4aef0ac69a87a1cb3",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    model="qwen3.7-plus",
    temperature=0.7
)


def job1_basic_call():
    """
    作业1
    """
    print("\n" + "=" * 50)
    print("【作业1】")
    print("=" * 50)

    question = "你好啊，你是谁？"
    response = chatLLM.invoke(question)
    print(f"用户：{question}")
    print(f"助手：{response.content}")


# 作业2

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser


def job2_prompt_and_parser():

    print("\n" + "=" * 50)
    print("【作业2】")
    print("=" * 50)

    prompt = ChatPromptTemplate.from_messages([
        ("system",
         "你是一个专业的文本分析助手。请分析用户输入的情感倾向，并用JSON格式输出。格式：{{'sentiment': '正面/负面/中性', 'keywords': ['关键词1', '关键词2'], 'summary': '一句话总结'}}"),
        ("human", "{input}")
    ])

    output_parser = StrOutputParser()
    chain = prompt | chatLLM | output_parser
    user_input = "今天天气真好，阳光明媚，心情特别愉快！"
    result = chain.invoke({"input": user_input})

    print(f"用户：{user_input}")
    print(f"分析结果：{result}")

    try:
        import re
        json_match = re.search(r'\{.*\}', result, re.DOTALL)
        if json_match:
            parsed = json.loads(json_match.group())
            print(f"\n 解析后的结构化数据：")
            print(f"   情感倾向：{parsed.get('sentiment', 'N/A')}")
            print(f"   关键词：{', '.join(parsed.get('keywords', []))}")
            print(f"   摘要：{parsed.get('summary', 'N/A')}")
    except:
        pass


#作业3

from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage
from langchain_core.runnables.history import RunnableWithMessageHistory

MEMORY_DIR = Path(__file__).parent / "chat_memory"
MEMORY_DIR.mkdir(exist_ok=True)
MAX_MEMORY_SIZE = 20


class WindowedFileChatMessageHistory(BaseChatMessageHistory):
    def __init__(self, file_path: Path, max_size: int = MAX_MEMORY_SIZE):
        self.file_path = file_path
        self.max_size = max_size
        self._messages = self._load_messages()

    def _load_messages(self) -> list:
        if self.file_path.exists():
            try:
                with open(self.file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                messages = []
                for msg in data:
                    if msg["type"] == "human":
                        messages.append(HumanMessage(content=msg["content"]))
                    elif msg["type"] == "ai":
                        messages.append(AIMessage(content=msg["content"]))
                print(f"已加载 {len(messages)} 条历史记录")
                return messages
            except Exception as e:
                print(f"加载历史记录失败: {e}")
                return []
        print("首次使用，创建新的记忆文件")
        return []

    def _save_messages(self):
        data = []
        for m in self._messages:
            msg_type = "human" if isinstance(m, HumanMessage) else "ai"
            data.append({"type": msg_type, "content": m.content})
        try:
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存历史记录失败: {e}")

    @property
    def messages(self):
        return self._messages

    def add_message(self, message):
        self._messages.append(message)
        if len(self._messages) > self.max_size:
            removed = len(self._messages) - self.max_size
            self._messages = self._messages[-self.max_size:]
            print(f"已移除最早的 {removed} 条记录，保留最近 {self.max_size} 条")
        self._save_messages()

    def clear(self):
        self._messages = []
        self._save_messages()
        print("🗑已清空所有历史记录")


store = {}


def get_session_history(session_id: str) -> WindowedFileChatMessageHistory:
    if session_id not in store:
        session_file = MEMORY_DIR / f"{session_id}.json"
        store[session_id] = WindowedFileChatMessageHistory(session_file)
    return store[session_id]


def job3_memory_storage():
    """
    作业3
    """
    print("\n" + "=" * 50)
    print("【作业3】")
    print("=" * 50)

    prompt = ChatPromptTemplate.from_messages([
        ("system", "你是一个友好的AI助手，请记住之前的对话内容，保持上下文连贯。"),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{input}")
    ])

    chain = prompt | chatLLM | StrOutputParser()

    chain_with_memory = RunnableWithMessageHistory(
        chain,
        get_session_history,
        input_messages_key="input",
        history_messages_key="chat_history"
    )

    session_id = "test_session"

    questions = [
        "你好，我叫小明，我今年20岁。",
        "我刚才说我叫什么名字？",
        "我多大了？"
    ]

    for q in questions:
        print(f"\n用户：{q}")
        response = chain_with_memory.invoke(
            {"input": q},
            config={"configurable": {"session_id": session_id}}
        )
        print(f"助手：{response}")

    history = get_session_history(session_id)
    print(f"\n当前记忆条数：{len(history.messages)}/{MAX_MEMORY_SIZE}")


#作业4

from langchain_core.tools import tool

@tool
def get_current_time() -> str:
    """获取当前日期和时间"""
    now = datetime.now()
    return f"当前时间：{now.strftime('%Y年%m月%d日 %H:%M:%S')}"


@tool
def calculate(expression: str) -> str:
    """
    计算数学表达式
    Args:
        expression: 数学表达式字符串，如 "2 + 3 * 4"
    """
    try:
        allowed_chars = set('0123456789+-*/()%. ')
        if not all(c in allowed_chars for c in expression):
            return "错误：表达式包含不允许的字符"
        result = eval(expression)
        return f"计算结果：{expression} = {result}"
    except Exception as e:
        return f"计算错误：{str(e)}"

@tool
def search_info(query: str) -> str:
    """
    搜索信息（模拟）
    Args:
        query: 搜索关键词
    """
    mock_results = {
        "天气": "☀今天天气晴朗，温度 25-32°C，适合外出活动。",
        "新闻": "今日要闻：AI 技术发展迅速，各大公司竞相推出新产品。",
        "python": "Python 是一种高级编程语言，以其简洁易读的语法著称。",
        "langchain": "LangChain 是一个用于开发由语言模型驱动的应用程序的框架。"
    }
    for key, value in mock_results.items():
        if key in query.lower():
            return value
    return f"关于 '{query}' 的搜索结果：暂无相关信息，请稍后再试。"


def job4_tools():
    """
    作业4：工具调用
    """
    print("\n" + "=" * 50)
    print("【作业4】工具调用")
    print("=" * 50)

    tools = [get_current_time, calculate, search_info]

    llm_with_tools = chatLLM.bind_tools(tools)

    def execute_tool(tool_call):
        """执行工具调用"""
        tool_name = tool_call["name"]
        tool_args = tool_call["args"]
        for t in tools:
            if t.name == tool_name:
                result = t.invoke(tool_args)
                return result
        return f"工具 '{tool_name}' 未找到"

    test_queries = [
        "现在几点了？",
        "帮我计算 25 * 4 + 10 等于多少？",
        "今天天气怎么样？",
        "什么是 Python？"
    ]

    for query in test_queries:
        print(f"\n用户：{query}")

        messages = [
            SystemMessage(
                content="你是一个智能助手，可以使用工具来帮助用户。当用户需要计算、查询时间或搜索信息时，请调用相应的工具。"),
            HumanMessage(content=query)
        ]

        response = llm_with_tools.invoke(messages)

        if hasattr(response, 'tool_calls') and response.tool_calls:
            print(f"调用工具：{', '.join(tc['name'] for tc in response.tool_calls)}")

            messages.append(response)

            for tc in response.tool_calls:
                tool_result = execute_tool(tc)
                print(f"   结果：{tool_result}")

                messages.append(ToolMessage(
                    content=str(tool_result),
                    tool_call_id=tc["id"]
                ))

            final_response = chatLLM.invoke(messages)
            print(f"助手：{final_response.content}")
        else:
            print(f"助手：{response.content}")

def main():
    print("=" * 60)
    print("      作业1-4")
    print("=" * 60)
    job1_basic_call()
    job2_prompt_and_parser()
    job3_memory_storage()
    job4_tools()

    print("\n" + "=" * 60)
    print("完成")
    print("=" * 60)

    print(f"\n记忆文件存储在：{MEMORY_DIR}")

def interactive_mode():
    print("=" * 60)
    print("      LangChain 智能助手（交互模式）")
    print("      功能：对话 + 记忆 + 工具调用")
    print("=" * 60)
    print("提示：")
    print("   - 输入 'clear' 清空历史记录")
    print("   - 输入 'quit' 退出程序")
    print("   - 支持：时间查询、计算、搜索")
    print("=" * 60)
    tools = [get_current_time, calculate, search_info]
    llm_with_tools = chatLLM.bind_tools(tools)

    def execute_tool(tool_call):
        tool_name = tool_call["name"]
        tool_args = tool_call["args"]
        for t in tools:
            if t.name == tool_name:
                return t.invoke(tool_args)
        return f"工具 '{tool_name}' 未找到"

    session_id = "interactive_session"

    while True:
        try:
            user_input = input("\n你：").strip()

            if not user_input:
                continue

            if user_input.lower() == "quit":
                print("再见！")
                break

            if user_input.lower() == "clear":
                history = get_session_history(session_id)
                history.clear()
                print("历史记录已清空！")
                continue
            history = get_session_history(session_id)
            messages = [
                SystemMessage(content="你是一个智能助手，名叫小智。请用中文回答用户的问题。你可以使用工具来帮助用户。")
            ]
            messages.extend(history.messages)
            messages.append(HumanMessage(content=user_input))
            response = llm_with_tools.invoke(messages)
            if hasattr(response, 'tool_calls') and response.tool_calls:
                print(f"调用工具：{', '.join(tc['name'] for tc in response.tool_calls)}")

                messages.append(response)

                for tc in response.tool_calls:
                    tool_result = execute_tool(tc)
                    print(f"   结果：{tool_result}")
                    messages.append(ToolMessage(
                        content=str(tool_result),
                        tool_call_id=tc["id"]
                    ))

                final_response = chatLLM.invoke(messages)
                final_answer = final_response.content
            else:
                final_answer = response.content

            history.add_message(HumanMessage(content=user_input))
            history.add_message(AIMessage(content=final_answer))

            print(f"助手：{final_answer}")

        except KeyboardInterrupt:
            print("\n再见！")
            break
        except Exception as e:
            print(f"错误：{e}")
            import traceback
            traceback.print_exc()
if __name__ == "__main__":
    print("\n请选择启动模式：")
    print("  1. 演示模式（自动运行所有作业）")
    print("  2. 交互模式（手动对话）")
    choice = input("请输入选择（1/2）：").strip()

    if choice == "2":
        interactive_mode()
    else:
        main()