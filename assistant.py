

import json
import urllib.parse
import urllib.request


def answer_question(question):
    """Търси образователна информация в българската Wikipedia."""

    question = question.strip()

    if not question:
        return "Моля, напишете въпрос."

    search_url = (
        "https://bg.wikipedia.org/w/api.php?"
        + urllib.parse.urlencode({
            "action": "query",
            "list": "search",
            "srsearch": question,
            "format": "json",
            "utf8": 1
        })
    )

    try:
        request = urllib.request.Request(
            search_url,
            headers={"User-Agent": "EduAI-SmartTeacher/1.0"}
        )

        with urllib.request.urlopen(request, timeout=12) as response:
            data = json.loads(response.read().decode("utf-8"))

        results = data.get("query", {}).get("search", [])

        if not results:
            return (
                "Не открих подходяща информация в българската "
                "енциклопедия. Опитайте с по-конкретен въпрос."
            )

        title = results[0]["title"]

        summary_url = (
            "https://bg.wikipedia.org/api/rest_v1/page/summary/"
            + urllib.parse.quote(title.replace(" ", "_"))
        )

        request = urllib.request.Request(
            summary_url,
            headers={"User-Agent": "EduAI-SmartTeacher/1.0"}
        )

        with urllib.request.urlopen(request, timeout=12) as response:
            summary = json.loads(response.read().decode("utf-8"))

        extract = summary.get("extract", "")

        if not extract:
            return "Не успях да намеря достатъчно информация."

        return (
            f"### {summary.get('title', title)}\n\n"
            f"{extract}\n\n"
            f"**Източник:** [Wikipedia]({summary.get('content_urls', {}).get('desktop', {}).get('page', 'https://bg.wikipedia.org/')})\n\n"
            "Информацията е енциклопедична. Проверете я и с учебния материал."
        )

    except Exception:
        return (
            "В момента не успях да се свържа с информационния източник. "
            "Проверете интернет връзката и опитайте отново."
        )


def teacher_assistant(question, task_type):
    question = question.strip()

    if not question:
        return "Моля, въведете тема."

    if task_type == "План на урок":
        return f"""
# План на урок: {question}

### Цели
- Усвояване на нови знания.
- Разбиране на основните понятия.
- Прилагане на наученото.

### Въведение
Представяне на темата и въвеждащи въпроси.

### Основна част
- Обяснение на новия материал.
- Основни понятия.
- Практически примери.
- Дискусия.

### Практическа задача
Задача, свързана с {question}.

### Обобщение
Повторение на основните знания.

### Домашна работа
Кратко обобщение по темата.
"""

    elif task_type == "Генериране на тест":
        questions = [
            f"Какво представлява {question}?",
            "Кои са основните характеристики?",
            "Кои са най-важните понятия?",
            "Дайте практически пример.",
            "Обяснете темата със свои думи."
        ]

        return "# Тест\n\n" + "\n".join(
            f"{i}. {q}" for i, q in enumerate(questions, 1)
        )

    elif task_type == "Домашна работа":
        return f"""
# Домашна работа: {question}

1. Прочетете учебния материал.
2. Запишете пет основни понятия.
3. Отговорете на три въпроса.
4. Дайте пример от реалния живот.
5. Направете кратко обобщение.
"""

    elif task_type == "Идеи за час":
        return f"""
# Идеи за час: {question}

1. Започнете с интересен въпрос.
2. Организирайте групова дискусия.
3. Подгответе практическа задача.
4. Направете кратка викторина.
5. Завършете с обобщение.
"""

    return answer_question(question)

