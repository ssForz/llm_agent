"""Локальная демонстрационная модель. Сетевых обращений не выполняет."""
import json
import uuid

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver

from agent.graph import build_graph


class DemoModel:
    def bind_tools(self, tools):
        return self

    def invoke(self, messages):
        if isinstance(messages[-1], ToolMessage):
            return AIMessage(content="Результат инструмента: " + messages[-1].content)
        question = next(m.content for m in reversed(messages) if isinstance(m, HumanMessage)).lower()
        history = " ".join(str(m.content).lower() for m in messages if isinstance(m, HumanMessage))
        code = next((c for c in ("python", "sql", "ml") if c in question), None)
        if code is None:
            code = next((c for c in ("python", "sql", "ml") if c in history), "python")
        if "сто" in question:
            name, args = "calculate_tuition", {"course_code": code, "students": 3,
                                               "discount_code": "GROUP15"}
        elif "когда" in question or "расписание" in question:
            name, args = "get_schedule", {"course_code": code}
        else:
            name, args = "find_course", {"query": code}
        return AIMessage(content="", tool_calls=[{"name": name, "args": args,
                                                  "id": str(uuid.uuid4()), "type": "tool_call"}])


def run_demo():
    from agent.cli import DEMO, turn
    graph = build_graph(DemoModel(), InMemorySaver())
    print("Локальная демонстрация с подставной моделью. Внешних запросов нет.")
    for question in DEMO:
        print(f"\nПользователь: {question}")
        print("Агент:", turn(graph, question, "offline-demo"))
