import argparse
import logging
import sys
import uuid

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.sqlite import SqliteSaver

from agent.config import load_settings
from agent.graph import build_graph

log = logging.getLogger("agent")

DEMO = [
    "Расскажи о курсе Python.",
    "Когда проходят занятия по нему?",
    "Сколько будут стоить три места на этом курсе с GROUP15?",
    "Какое расписание у SQL?",
]


def make_model(settings):
    return ChatOpenAI(
        model=f"gpt://{settings.folder_id}/{settings.model}",
        api_key=settings.api_key,
        base_url="https://ai.api.cloud.yandex.net/v1",
        default_headers={"OpenAI-Project": settings.folder_id},
        temperature=0,
        timeout=120,
        max_retries=1,
    )


def turn(graph, question, session, handler=None):
    config = {"configurable": {"thread_id": session}, "recursion_limit": 16,
              "run_name": "course-consultant",
              "metadata": {"langfuse_session_id": session}}
    if handler:
        config["callbacks"] = [handler]
    answer = ""
    for update in graph.stream({"messages": [HumanMessage(content=question)]},
                               config=config, stream_mode="updates"):
        for node, state in update.items():
            for message in state.get("messages", []):
                if isinstance(message, AIMessage):
                    for call in message.tool_calls:
                        log.info("agent selected tool=%s args=%s", call["name"], call["args"])
                    if not message.tool_calls and message.content:
                        answer = message.content
                elif isinstance(message, ToolMessage):
                    log.info("tool result name=%s content=%s", message.name, message.content)
    if handler and handler.last_trace_id:
        log.info("Langfuse trace_id=%s", handler.last_trace_id)
    return answer


def main():
    parser = argparse.ArgumentParser(description="Агент-консультант учебного центра")
    parser.add_argument("--demo", action="store_true", help="Запустить четыре учебных запроса")
    parser.add_argument("--offline-demo", action="store_true", help="Локальное демо без API")
    parser.add_argument("--session", default=None, help="ID диалога для продолжения")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    # HTTP-клиент может писать адреса запросов на уровне INFO.
    for name in ("httpx", "httpcore", "openai"):
        logging.getLogger(name).setLevel(logging.WARNING)
    if args.offline_demo:
        from agent.offline import run_demo
        run_demo()
        return 0
    try:
        settings = load_settings()
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 2
    handler = None
    if settings.tracing:
        from langfuse.langchain import CallbackHandler
        handler = CallbackHandler()
    else:
        log.warning("Langfuse не настроен. Трассы доступны только в консоли.")
    session = args.session or str(uuid.uuid4())
    print(f"ID диалога: {session}")
    settings.db_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with SqliteSaver.from_conn_string(str(settings.db_path)) as saver:
            graph = build_graph(make_model(settings), saver)
            if args.demo:
                for question in DEMO:
                    print(f"\nПользователь: {question}")
                    print(f"Агент: {turn(graph, question, session, handler)}")
            else:
                print("Введите вопрос или exit для выхода.")
                while True:
                    try:
                        question = input("Вы: ").strip()
                    except (EOFError, KeyboardInterrupt):
                        break
                    if question.lower() in {"exit", "выход"}:
                        break
                    if question:
                        print(f"Агент: {turn(graph, question, session, handler)}")
    finally:
        if handler:
            from langfuse import get_client
            get_client().flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
