
import pandas as pd


def analyze_class(grades):
    if not grades:
        return None

    df = pd.DataFrame(
        grades,
        columns=[
            "ID",
            "Ученик",
            "Предмет",
            "Оценка",
            "Дата",
            "Клас"
        ]
    )

    average = df["Оценка"].mean()

    subject_average = (
        df.groupby("Предмет")["Оценка"]
        .mean()
        .round(2)
    )

    student_average = (
        df.groupby("Ученик")["Оценка"]
        .mean()
        .round(2)
    )

    return {
        "average": round(average, 2),
        "subject_average": subject_average,
        "student_average": student_average,
        "total_grades": len(df),
        "students_count": df["Ученик"].nunique()
    }


def get_recommendations(grades):
    if not grades:
        return ["Все още няма въведени оценки за анализ."]

    df = pd.DataFrame(
        grades,
        columns=[
            "ID",
            "Ученик",
            "Предмет",
            "Оценка",
            "Дата",
            "Клас"
        ]
    )

    recommendations = []

    average = df["Оценка"].mean()

    if average >= 5.50:
        recommendations.append(
            "Класът показва много добри резултати. "
            "Може да се предложат по-предизвикателни задачи."
        )
    elif average >= 4.00:
        recommendations.append(
            "Резултатите са добри. "
            "Продължете с упражнения и затвърждаване."
        )
    else:
        recommendations.append(
            "Препоръчва се допълнително обяснение "
            "на основните учебни теми."
        )

    subject_average = df.groupby("Предмет")["Оценка"].mean()

    for subject, value in subject_average.items():
        if value < 3.50:
            recommendations.append(
                f"По предмет {subject} има нужда от "
                "допълнителни упражнения."
            )

    student_average = df.groupby("Ученик")["Оценка"].mean()

    for student, value in student_average.items():
        if value < 3.50:
            recommendations.append(
                f"{student} може да има нужда от "
                "индивидуална подкрепа."
            )

    return recommendations


def get_performance_level(average):
    if average >= 5.50:
        return "Отлично представяне"
    elif average >= 4.50:
        return "Много добро представяне"
    elif average >= 3.50:
        return "Добро представяне"
    elif average >= 3.00:
        return "Задоволително представяне"
    else:
        return "Необходимо е допълнително обучение"
