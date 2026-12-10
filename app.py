
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date

import database as db
from assistant import teacher_assistant
from smart_classroom import (
    analyze_class,
    get_recommendations,
    get_performance_level
)
from lesson_studio import (
    create_lesson,
    create_quiz,
    create_homework
)

st.set_page_config(
    page_title="EduAI | Smart Teacher",
    page_icon="🎓",
    layout="wide"
)

db.init_db()

# DESIGN

st.markdown("""
<style>
/* Main background */
.stApp {
    background:
        radial-gradient(
            ellipse at 10% 0%,
            #18264a 0%,
            transparent 40%
        ),
        #0b1020;
    color: #f1f5f9;
}

/* Main content */
.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #10182b;
    border-right: 1px solid #26334d;
}

[data-testid="stSidebar"] h1 {
    color: #a78bfa;
}

/* Headings */
h1 {
    font-size: 2.5rem !important;
    font-weight: 800 !important;
    letter-spacing: -1px;
    color: #ffffff !important;
}

h2, h3 {
    color: #e2e8f0 !important;
    font-weight: 700 !important;
}

/* Metric cards */
div[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        #192642,
        #111b31
    );
    padding: 23px;
    border: 1px solid #304264;
    border-radius: 17px;
    box-shadow: 0 8px 25px rgba(0,0,0,.18);
}

div[data-testid="stMetricLabel"] {
    color: #a5b4fc !important;
}

div[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-weight: 800;
}

/* Buttons */
.stButton button,
.stFormSubmitButton button {
    background: linear-gradient(
        100deg,
        #6366f1,
        #8b5cf6
    );
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    min-height: 43px;
    transition: 0.2s;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    background: #7c3aed;
    border: none;
    color: white;
}

/* Inputs */
.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    background: #151f35;
    border-radius: 10px;
}

/* Containers */
div[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: #293957;
    border-radius: 15px;
}

/* Data tables */
div[data-testid="stDataFrame"] {
    border: 1px solid #293957;
    border-radius: 12px;
}

/* Chat messages */
div[data-testid="stChatMessage"] {
    background: #151f35;
    border: 1px solid #2b3b5b;
    border-radius: 15px;
    padding: 14px;
}

/* Dividers */
hr {
    border-color: #293957;
}

/* Captions */
.stCaption {
    color: #94a3b8 !important;
}
</style>
""", unsafe_allow_html=True)



# SIDEBAR
with st.sidebar:
    st.markdown("# 🎓 EduAI")
    st.caption("SMART TEACHER PLATFORM")
    st.divider()

    page = st.radio(
        "НАВИГАЦИЯ",
        [
            "Dashboard",
            "Ученици",
            "Уроци",
            "Оценки",
            "AI асистент",
            "Smart Classroom",
            "AI Lesson Studio"
        ]
    )

    st.divider()
    st.caption("EduAI Smart Teacher")
    st.caption("Образование с технологии")


# DATA
students = db.get_students()
lessons = db.get_lessons()
grades = db.get_grades()

st.title("🎓 EduAI")
st.caption("Интелигентна образователна платформа")


# DASHBOARD
if page == "Dashboard":

    st.header("Добре дошли в EduAI!")
    st.write("Управлявайте своите ученици, уроци и учебни резултати.")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Ученици", len(students))
    c2.metric("Уроци", len(lessons))
    c3.metric("Оценки", len(grades))

    average = (
        sum(row[3] for row in grades) / len(grades)
        if grades else 0
    )

    c4.metric("Среден успех", f"{average:.2f}")

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Последни ученици")

        if students:
            df = pd.DataFrame(
                students,
                columns=["ID", "Име", "Клас", "Имейл"]
            )
            st.dataframe(
                df[["Име", "Клас"]],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Все още няма добавени ученици.")

    with right:
        st.subheader("Последни уроци")

        if lessons:
            df = pd.DataFrame(
                lessons,
                columns=[
                    "ID", "Заглавие", "Предмет",
                    "Клас", "Описание"
                ]
            )
            st.dataframe(
                df[["Заглавие", "Предмет"]],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Все още няма създадени уроци.")

    st.subheader("Анализ на успеха")

    if grades:
        df = pd.DataFrame(
            grades,
            columns=[
                "ID", "Ученик", "Предмет",
                "Оценка", "Дата", "Клас"
            ]
        )

        chart = px.bar(
            df.groupby("Предмет", as_index=False)["Оценка"].mean(),
            x="Предмет",
            y="Оценка",
            color="Предмет",
            title="Среден успех по предмети",
            template="plotly_dark"
        )

        st.plotly_chart(chart, use_container_width=True)
    else:
        st.info("Добавете оценки, за да видите статистиката.")


# STUDENTS
elif page == "Ученици":

    st.header("👥 Управление на учениците")

    with st.expander("➕ Добавяне на ученик", expanded=True):

        with st.form("student_form"):
            name = st.text_input("Име и фамилия")
            class_name = st.selectbox(
                "Клас",
                ["8 клас", "9 клас", "10 клас",
                 "11 клас", "12 клас"]
            )
            email = st.text_input("Имейл (незадължително)")

            submitted = st.form_submit_button("Добави ученик")

            if submitted:
                if name.strip():
                    db.add_student(
                        name.strip(),
                        class_name,
                        email.strip()
                    )
                    st.success("Ученикът е добавен успешно!")
                    st.rerun()
                else:
                    st.error("Въведете име на ученика.")

    st.subheader("Списък с ученици")

    search = st.text_input("🔍 Търсене на ученик")

    filtered = [
        s for s in students
        if search.lower() in s[1].lower()
    ]

    if filtered:
        df = pd.DataFrame(
            filtered,
            columns=["ID", "Име", "Клас", "Имейл"]
        )
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        ids = {f"{s[1]} – {s[2]} (ID: {s[0]})": s[0]
               for s in filtered}

        selected = st.selectbox(
            "Избери ученик за изтриване",
            list(ids.keys())
        )

        if st.button("🗑️ Изтрий ученик"):
            db.delete_student(ids[selected])
            st.success("Ученикът е изтрит.")
            st.rerun()
    else:
        st.info("Няма намерени ученици.")


# LESSONS
elif page == "Уроци":

    st.header("📚 Управление на уроците")

    with st.form("lesson_form"):
        title = st.text_input("Заглавие на урока")
        subject = st.selectbox(
            "Предмет",
            [
                "Български език",
                "Математика",
                "История",
                "География",
                "Информатика",
                "Биология",
                "Физика",
                "Химия",
                "Английски език",
                "Друг"
            ]
        )
        class_name = st.selectbox(
            "Клас",
            ["8 клас", "9 клас", "10 клас",
             "11 клас", "12 клас"],
            key="lesson_class"
        )
        description = st.text_area("Описание на урока")

        submitted = st.form_submit_button("Създай урок")

        if submitted:
            if title.strip():
                db.add_lesson(
                    title.strip(),
                    subject,
                    class_name,
                    description
                )
                st.success("Урокът е създаден!")
                st.rerun()
            else:
                st.error("Въведете заглавие.")

    st.divider()
    st.subheader("Създадени уроци")

    if lessons:
        for lesson in lessons:
            with st.expander(f"📖 {lesson[1]}"):
                st.write("Предмет:", lesson[2])
                st.write("Клас:", lesson[3])
                st.write("Описание:", lesson[4])

                if st.button(
                    "Изтрий урок",
                    key=f"delete_lesson_{lesson[0]}"
                ):
                    db.delete_lesson(lesson[0])
                    st.rerun()
    else:
        st.info("Все още няма уроци.")


# GRADES
elif page == "Оценки":

    st.header("📝 Оценки на учениците")

    if students:

        student_options = {
            f"{s[1]} – {s[2]}": s[0]
            for s in students
        }

        with st.form("grade_form"):

            selected_student = st.selectbox(
                "Ученик",
                list(student_options.keys())
            )

            subject = st.selectbox(
                "Предмет",
                [
                    "Български език",
                    "Математика",
                    "История",
                    "География",
                    "Информатика",
                    "Биология",
                    "Физика",
                    "Химия",
                    "Английски език"
                ]
            )

            grade = st.selectbox(
                "Оценка",
                [2, 3, 4, 5, 6]
            )

            grade_date = st.date_input("Дата", value=date.today())

            submitted = st.form_submit_button("Запази оценката")

            if submitted:
                db.add_grade(
                    student_options[selected_student],
                    subject,
                    grade,
                    str(grade_date)
                )
                st.success("Оценката е запазена!")
                st.rerun()

    else:
        st.warning("Първо добавете ученици.")

    st.divider()
    st.subheader("Всички оценки")

    if grades:
        df = pd.DataFrame(
            grades,
            columns=[
                "ID", "Ученик", "Предмет",
                "Оценка", "Дата", "Клас"
            ]
        )
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Няма въведени оценки.")


# AI ASSISTANT

# AI ASSISTANT
elif page == "AI асистент":

    st.title("🤖 AI Teacher Assistant")

    st.caption(
        "Вашият образователен помощник за въпроси "
        "и създаване на учебни материали."
    )

    tab1, tab2 = st.tabs([
        "💬 Разговор с асистента",
        "✨ Създаване на материали"
    ])

    # CHAT MODE
    with tab1:

        st.subheader("Попитайте EduAI")

        st.write(
            "Задавайте въпроси по учебни предмети "
            "и получавайте енциклопедична информация."
        )

        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []

        if st.button("🗑️ Изчисти разговора"):
            st.session_state.chat_history = []
            st.rerun()

        # Suggested questions
        st.caption("Примерни въпроси:")

        suggestions = [
            "Какво е фотосинтеза?",
            "Какво представлява гравитацията?",
            "Кога започва Втората световна война?"
        ]

        cols = st.columns(3)

        for i, suggestion in enumerate(suggestions):
            with cols[i]:
                if st.button(
                    suggestion,
                    key=f"suggestion_{i}"
                ):
                    st.session_state.chat_history.append({
                        "role": "user",
                        "content": suggestion
                    })

                    from assistant import answer_question

                    answer = answer_question(suggestion)

                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": answer
                    })

                    st.rerun()

        st.divider()

        # Display conversation
        for message in st.session_state.chat_history:

            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # Chat input
        prompt = st.chat_input(
            "Напишете вашия въпрос тук..."
        )

        if prompt:

            st.session_state.chat_history.append({
                "role": "user",
                "content": prompt
            })

            with st.chat_message("user"):
                st.markdown(prompt)

            from assistant import answer_question

            with st.chat_message("assistant"):

                with st.spinner("Търся информация..."):

                    answer = answer_question(prompt)

                    st.markdown(answer)

            st.session_state.chat_history.append({
                "role": "assistant",
                "content": answer
            })

    # MATERIAL GENERATOR
    with tab2:

        st.subheader("Създаване на учебни материали")

        task = st.selectbox(
            "Изберете вид материал",
            [
                "План на урок",
                "Генериране на тест",
                "Домашна работа",
                "Идеи за час"
            ],
            key="material_task"
        )

        question = st.text_area(
            "Тема",
            placeholder="Например: Фотосинтеза",
            key="material_question"
        )

        if st.button(
            "✨ Създай материал",
            use_container_width=True
        ):

            if question.strip():

                result = teacher_assistant(
                    question,
                    task
                )

                st.session_state.material_result = result

            else:
                st.warning("Въведете тема.")

        if "material_result" in st.session_state:

            st.divider()

            st.markdown(
                st.session_state.material_result
            )

            st.download_button(
                "📥 Изтегли материала",
                data=st.session_state.material_result,
                file_name="eduai_material.md",
                mime="text/markdown"
            )


# SMART CLASSROOM
elif page == "Smart Classroom":

    st.header("📊 Smart Classroom")
    st.write("Интелигентен анализ на учебните резултати.")

    analysis = analyze_class(grades)

    if analysis:

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Среден успех",
            f"{analysis['average']:.2f}"
        )

        c2.metric(
            "Ученици с оценки",
            analysis["students_count"]
        )

        c3.metric(
            "Общо оценки",
            analysis["total_grades"]
        )

        st.subheader("Представяне на класа")

        st.info(
            get_performance_level(analysis["average"])
        )

        st.subheader("Среден успех по предмети")

        subject_df = (
            analysis["subject_average"]
            .rename_axis("Предмет")
            .reset_index(name="Среден успех")
        )

        chart = px.bar(
            subject_df,
            x="Предмет",
            y="Среден успех",
            color="Среден успех",
            template="plotly_dark",
            title="Резултати по предмети"
        )

        st.plotly_chart(chart, use_container_width=True)

        st.subheader("Среден успех на учениците")

        student_df = (
            analysis["student_average"]
            .rename_axis("Ученик")
            .reset_index(name="Среден успех")
        )

        st.dataframe(
            student_df,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("💡 Интелигентни препоръки")

        for recommendation in get_recommendations(grades):
            st.info(recommendation)

    else:
        st.info(
            "Добавете оценки, за да активирате анализа."
        )


# AI LESSON STUDIO
elif page == "AI Lesson Studio":

    st.header("✨ AI Lesson Studio")

    st.write(
        "Създавайте учебни планове, тестове и домашни работи."
    )

    mode = st.selectbox(
        "Изберете материал",
        ["План на урок", "Тест", "Домашна работа"]
    )

    topic = st.text_input("Тема")

    if mode == "План на урок":

        subject = st.selectbox(
            "Предмет",
            [
                "Математика",
                "История",
                "Български език",
                "География",
                "Информатика",
                "Биология",
                "Физика",
                "Химия",
                "Английски език"
            ]
        )

        class_name = st.selectbox(
            "Клас",
            ["8 клас", "9 клас", "10 клас",
             "11 клас", "12 клас"]
        )

        duration = st.slider(
            "Продължителност (минути)",
            20, 90, 45
        )

        difficulty = st.selectbox(
            "Трудност",
            ["Лесно", "Средно", "Трудно"]
        )

        if st.button("Създай план"):
            if topic.strip():
                result = create_lesson(
                    topic,
                    subject,
                    class_name,
                    duration,
                    difficulty
                )
                st.session_state["studio_result"] = result
            else:
                st.warning("Въведете тема.")

    elif mode == "Тест":

        if st.button("Създай тест"):
            if topic.strip():
                questions = create_quiz(topic)
                result = "\n".join(
                    f"{i+1}. {q}"
                    for i, q in enumerate(questions)
                )
                st.session_state["studio_result"] = result
            else:
                st.warning("Въведете тема.")

    elif mode == "Домашна работа":

        if st.button("Създай домашна работа"):
            if topic.strip():
                homework = create_homework(topic)
                result = "\n".join(
                    f"{i+1}. {item}"
                    for i, item in enumerate(homework)
                )
                st.session_state["studio_result"] = result
            else:
                st.warning("Въведете тема.")

    if "studio_result" in st.session_state:
        st.divider()
        st.markdown(st.session_state["studio_result"])

        st.download_button(
            "📥 Изтегли материала",
            data=st.session_state["studio_result"],
            file_name="lesson_material.md"
        )


st.divider()

st.caption(
    "EduAI Smart Teacher | Educational Management Platform"
)
