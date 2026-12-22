import tempfile
import unittest
from pathlib import Path

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.checkpoint.sqlite import SqliteSaver

from agent.graph import build_graph
from agent.tools import calculate_tuition, find_course, get_schedule


class FakeModel:
    """Детерминированная модель для проверки графа без API."""

    def bind_tools(self, tools):
        return self

    def invoke(self, messages):
        if isinstance(messages[-1], ToolMessage):
            return AIMessage(content="Готово: " + messages[-1].content)
        return AIMessage(content="", tool_calls=[{
            "name": "get_schedule", "args": {"course_code": "python"},
            "id": "test-call", "type": "tool_call",
        }])


class AgentTests(unittest.TestCase):
    def test_tools(self):
        self.assertEqual(find_course.invoke({"query": "python"})["courses"][0]["price"], 24000)
        self.assertEqual(get_schedule.invoke({"course_code": "sql"})["time"], "18:30")
        result = calculate_tuition.invoke({"course_code": "python", "students": 3,
                                           "discount_code": "GROUP15"})
        self.assertEqual(result["total_rub"], 61200)
        self.assertIn("error", get_schedule.invoke({"course_code": "unknown"}))
        self.assertIn("error", calculate_tuition.invoke({"course_code": "python",
                                                         "discount_code": "GROUP15"}))

    def test_graph_and_persistent_memory(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "checkpoints.sqlite")
            config = {"configurable": {"thread_id": "test-session"}}
            with SqliteSaver.from_conn_string(path) as saver:
                graph = build_graph(FakeModel(), saver)
                state = graph.invoke({"messages": [HumanMessage(content="Расписание?")]}, config)
                self.assertIn("19:00", state["messages"][-1].content)
            with SqliteSaver.from_conn_string(path) as saver:
                graph = build_graph(FakeModel(), saver)
                messages = graph.get_state(config).values["messages"]
                self.assertEqual(messages[0].content, "Расписание?")
                self.assertEqual(len(messages), 4)
                other = graph.get_state({"configurable": {"thread_id": "other"}})
                self.assertFalse(other.values)


if __name__ == "__main__":
    unittest.main()
