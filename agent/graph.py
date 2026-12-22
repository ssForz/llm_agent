from langchain_core.messages import SystemMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from agent.tools import TOOLS

SYSTEM = """Ты консультант учебного центра. Отвечай кратко по-русски.
Для фактов о курсах вызывай find_course, для расписания get_schedule,
для расчёта стоимости calculate_tuition. Коды курсов python, sql, ml.
Если пользователь ссылается на предыдущий курс, учитывай историю.
Используй результаты инструментов. При нехватке данных уточни вопрос.
Не придумывай расписание, цены и скидки. Промокоды STUDENT10 и GROUP15."""


def build_graph(model, checkpointer):
    """Создаёт цикл модель → инструменты → модель с сохранением состояния."""
    bound_model = model.bind_tools(TOOLS)

    def call_model(state: MessagesState):
        response = bound_model.invoke([SystemMessage(content=SYSTEM), *state["messages"]])
        return {"messages": [response]}

    graph = StateGraph(MessagesState)
    graph.add_node("assistant", call_model)
    graph.add_node("tools", ToolNode(TOOLS))
    graph.add_edge(START, "assistant")
    graph.add_conditional_edges("assistant", tools_condition, {"tools": "tools", END: END})
    graph.add_edge("tools", "assistant")
    return graph.compile(checkpointer=checkpointer)
