import logging

from langchain_core.tools import tool

log = logging.getLogger("agent.tools")

# Вымышленные данные учебного центра. Цены указаны в рублях.
COURSES = {
    "python": {
        "name": "Основы Python", "duration_weeks": 8, "price": 24000,
        "schedule": {"days": "вторник и четверг", "time": "19:00", "format": "онлайн"},
        "description": "Синтаксис Python, функции, структуры данных и итоговый проект.",
    },
    "sql": {
        "name": "Практический SQL", "duration_weeks": 6, "price": 18000,
        "schedule": {"days": "понедельник и среда", "time": "18:30", "format": "онлайн"},
        "description": "Запросы, JOIN, агрегаты и оконные функции.",
    },
    "ml": {
        "name": "Введение в машинное обучение", "duration_weeks": 12, "price": 42000,
        "schedule": {"days": "суббота", "time": "11:00", "format": "онлайн"},
        "description": "Подготовка данных, обучение и оценка моделей.",
    },
}


@tool
def find_course(query: str) -> dict:
    """Найти курс по названию или коду python, sql, ml и получить описание, длительность и цену."""
    log.info("tool=find_course query=%r", query)
    q = query.lower().strip()
    aliases = {"питон": "python", "пайтон": "python", "эс-кью-эль": "sql",
               "машинное обучение": "ml", "машинному обучению": "ml"}
    for alias, code in aliases.items():
        if alias in q:
            return {"code": code, **COURSES[code]}
    matches = [{"code": code, **course} for code, course in COURSES.items()
               if q == code or code in q or q in course["name"].lower()]
    return {"courses": matches, "message": "Курсы найдены" if matches else "Курс не найден"}


@tool
def get_schedule(course_code: str) -> dict:
    """Получить расписание курса по коду python, sql или ml."""
    log.info("tool=get_schedule course_code=%r", course_code)
    code = course_code.strip().lower()
    if code not in COURSES:
        return {"error": "Неизвестный код курса", "available": list(COURSES)}
    return {"course": COURSES[code]["name"], **COURSES[code]["schedule"]}


@tool
def calculate_tuition(course_code: str, students: int = 1, discount_code: str = "") -> dict:
    """Рассчитать стоимость курса по коду, числу учащихся и промокоду STUDENT10 или GROUP15."""
    log.info("tool=calculate_tuition course=%r students=%s discount=%r",
             course_code, students, discount_code)
    code = course_code.strip().lower()
    if code not in COURSES:
        return {"error": "Неизвестный код курса", "available": list(COURSES)}
    if students < 1:
        return {"error": "Число учащихся должно быть положительным"}
    promo = discount_code.strip().upper()
    if promo not in ("", "STUDENT10", "GROUP15"):
        return {"error": "Неизвестный промокод"}
    if promo == "GROUP15" and students < 3:
        return {"error": "GROUP15 доступен для группы от 3 человек"}
    discount = {"": 0, "STUDENT10": 10, "GROUP15": 15}[promo]
    subtotal = COURSES[code]["price"] * students
    return {"course": COURSES[code]["name"], "students": students, "subtotal_rub": subtotal,
            "discount_percent": discount, "total_rub": subtotal * (100 - discount) / 100}


TOOLS = [find_course, get_schedule, calculate_tuition]
