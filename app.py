
import streamlit as st
import pandas as pd
import plotly.express as px
import joblib

from pathlib import Path
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from modules import tasks
from modules import calendar as calendar_module
from modules import assistant
from modules import research
from modules import decision


# ==========================================================
# 1. PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="DAYFLOW | AI Life Management",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "productivity_model.pkl"


# ==========================================================
# 2. AUTOMATIC TIME-BASED THEME
# ==========================================================

current_time = datetime.now(ZoneInfo("Asia/Kolkata"))
current_hour = current_time.hour

# Yellow: 5 AM to 4:59 PM
# Blue: 5 PM to 4:59 AM

if 5 <= current_hour < 17:

    theme_name = "Pastel Yellow"

    BG_START = "#fff9e8"
    BG_END = "#fff1c2"
    SIDEBAR = "#fff3c9"
    CARD = "#fffdf4"
    BORDER = "#f0e2b8"
    TEXT = "#493b20"
    HEADING = "#604719"
    ACCENT = "#d99a20"
    ACCENT_HOVER = "#c98915"
    HERO_START = "#fff0ad"
    HERO_MIDDLE = "#ffe49a"
    HERO_END = "#fff5d6"
    MUTED = "#806b42"
    METRIC = "#bd8618"

else:

    theme_name = "Sky Blue"

    BG_START = "#edf6ff"
    BG_END = "#dceeff"
    SIDEBAR = "#e5f1ff"
    CARD = "#f8fcff"
    BORDER = "#cbdff3"
    TEXT = "#263c55"
    HEADING = "#24476b"
    ACCENT = "#4d9de0"
    ACCENT_HOVER = "#287fc5"
    HERO_START = "#d6eaff"
    HERO_MIDDLE = "#c4e1ff"
    HERO_END = "#edf7ff"
    MUTED = "#5c7692"
    METRIC = "#347fbd"


CUSTOM_CSS = f"""
<style>

.stApp {{
    background: linear-gradient(
        135deg,
        {BG_START},
        {BG_END}
    );
    color: {TEXT};
}}

[data-testid="stHeader"] {{
    background: transparent;
}}

[data-testid="stSidebar"] {{
    background: {SIDEBAR};
    border-right: 1px solid {BORDER};
}}

[data-testid="stSidebar"] * {{
    color: {TEXT};
}}

h1, h2, h3 {{
    color: {HEADING};
}}

.hero {{
    padding: 25px 30px;
    border-radius: 20px;
    background: linear-gradient(
        120deg,
        {HERO_START},
        {HERO_MIDDLE},
        {HERO_END}
    );
    border: 1px solid {BORDER};
    margin-bottom: 20px;
    box-shadow: 0 5px 20px rgba(80, 110, 150, 0.08);
}}

.hero h1 {{
    font-size: 32px;
    color: {HEADING};
    font-weight: 800;
}}

.hero p {{
    color: {MUTED};
    font-size: 15px;
}}

div[data-testid="stMetric"] {{
    background: {CARD};
    padding: 17px;
    border-radius: 16px;
    border: 1px solid {BORDER};
    box-shadow: 0 4px 15px rgba(80, 110, 150, 0.05);
}}

div[data-testid="stMetricValue"] {{
    color: {METRIC};
    font-weight: 800;
}}

div[data-testid="stMetricLabel"] {{
    color: {MUTED};
}}

.stButton > button {{
    border-radius: 11px;
    border: 1px solid {BORDER};
    background: {ACCENT};
    color: white;
    font-weight: 700;
    transition: 0.2s ease;
}}

.stButton > button:hover {{
    background: {ACCENT_HOVER};
    color: white;
    border-color: {ACCENT_HOVER};
    transform: translateY(-1px);
}}

.stTextInput input,
.stTextArea textarea,
.stDateInput input,
.stTimeInput input,
.stSelectbox div[data-baseweb="select"] {{
    background: {CARD};
    color: {TEXT};
    border-radius: 10px;
    border: 1px solid {BORDER};
}}

div[data-testid="stChatMessage"] {{
    background: {CARD};
    border-radius: 15px;
    border: 1px solid {BORDER};
}}

[data-testid="stVerticalBlockBorderWrapper"] {{
    background: {CARD};
    border-radius: 15px;
    border: 1px solid {BORDER};
}}

.stImage img {{
    border-radius: 15px;
}}

.block-container {{
    padding-top: 1.5rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}}

hr {{
    border-color: {BORDER};
}}

.stProgress > div > div > div > div {{
    background: {ACCENT};
}}

</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ==========================================================
# 3. IMAGE LIBRARY
# ==========================================================

IMAGES = {

    "workspace": (
        "https://images.unsplash.com/photo-1498050108023-c5249f4df085"
        "?auto=format&fit=crop&w=900&q=75"
    ),

    "planning": (
        "https://images.unsplash.com/photo-1484480974693-6ca0a78fb36b"
        "?auto=format&fit=crop&w=700&q=75"
    ),

    "teamwork": (
        "https://images.unsplash.com/photo-1521737711867-e3b97375f902"
        "?auto=format&fit=crop&w=700&q=75"
    ),

    "calendar": (
        "https://images.unsplash.com/photo-1506784983877-45594efa4cbe"
        "?auto=format&fit=crop&w=700&q=75"
    ),

    "research": (
        "https://images.unsplash.com/photo-1456324504439-367cee3b3c32"
        "?auto=format&fit=crop&w=700&q=75"
    ),

    "analytics": (
        "https://images.unsplash.com/photo-1551288049-bebda4e38f71"
        "?auto=format&fit=crop&w=700&q=75"
    )
}


# ==========================================================
# 4. IMAGE DISPLAY HELPER
# ==========================================================

def show_image(image_name, caption=None, width=400):

    try:

        st.image(
            IMAGES[image_name],
            caption=caption,
            width=width
        )

    except Exception:

        st.info("Image is currently unavailable.")


# ==========================================================
# 5. MACHINE LEARNING MODEL
# ==========================================================

@st.cache_resource
def load_ml_model(path):

    if path.exists():
        return joblib.load(path)

    return None


try:

    model = load_ml_model(MODEL_PATH)

except Exception as error:

    model = None
    st.sidebar.error(f"Model loading error: {error}")


# ==========================================================
# 6. NAVIGATION FUNCTION
# ==========================================================

def navigate_to(target_page):

    st.session_state["pending_navigation"] = target_page


# ==========================================================
# 7. SIDEBAR NAVIGATION
# ==========================================================

pages = [
    "🏠 Home",
    "📋 My Tasks",
    "📅 Calendar",
    "🔔 Reminders",
    "📧 Emails",
    "🤖 AI Assistant",
    "📚 Research Brief",
    "⚖️ Decision Lab",
    "📊 Analytics"
]

if "pending_navigation" in st.session_state:

    st.session_state["nav_radio"] = (
        st.session_state.pop("pending_navigation")
    )

if "nav_radio" not in st.session_state:

    st.session_state["nav_radio"] = "🏠 Home"


st.sidebar.markdown(
    """
    <div style="text-align:center;padding:12px 5px;">
        <div style="font-size:42px;">🧠</div>
        <h1 style="margin:0;">DAYFLOW</h1>
        <p>Plan • Focus • Achieve</p>
    </div>
    """,
    unsafe_allow_html=True
)

st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION",
    pages,
    key="nav_radio"
)

st.sidebar.divider()

st.sidebar.markdown("### ⚙️ SYSTEM STATUS")

if model is not None:
    st.sidebar.success("🟢 ML Model Active")
else:
    st.sidebar.warning("🟠 ML Model Not Loaded")

today = current_time.date()
today_string = str(today)

st.sidebar.markdown(
    f"""
    <div style="
        background:{HERO_START};
        padding:14px;
        border-radius:14px;
        margin-top:12px;">
        <b>📅 Today</b><br>
        {today.strftime("%A, %d %B %Y")}
    </div>
    """,
    unsafe_allow_html=True
)

st.sidebar.markdown(
    f"**🎨 Active Theme:** {theme_name}"
)

st.sidebar.divider()

st.sidebar.caption("DAYFLOW AI Workspace")
st.sidebar.caption("Designed & Developed by OMKAR")
st.sidebar.caption("Python • Streamlit • Machine Learning")


# ==========================================================
# 8. HOME DASHBOARD
# ==========================================================

if page == "🏠 Home":

    greeting, emoji = assistant.generate_greeting()

    st.markdown(
        f"""
        <div class="hero">
            <h1>{emoji} {greeting}!</h1>
            <p>Welcome to DAYFLOW — your personal AI workspace.</p>
            <h3>
                Plan. Organize. Achieve.
            </h3>
        </div>
        """,
        unsafe_allow_html=True
    )

    image_col, empty_col = st.columns([1, 1])

    with image_col:

        show_image(
            "workspace",
            "Your personal productivity workspace",
            width=420
        )

    st.divider()

    stats = tasks.get_task_statistics()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("📋 Total Tasks", stats["total"])
    col2.metric("✅ Completed", stats["completed"])
    col3.metric("⏳ Pending", stats["pending"])
    col4.metric("🚨 Overdue", stats["overdue"])

    st.divider()

    left, right = st.columns(2)

    all_tasks = tasks.get_tasks()
    all_events = calendar_module.get_events()

    with left:

        st.subheader("📋 Today's Tasks")

        today_tasks = [
            t for t in all_tasks
            if t[3] == today_string and t[5] == "Pending"
        ]

        if today_tasks:

            for task in today_tasks:

                st.markdown(
                    f"""
                    <div style="
                        background:{CARD};
                        padding:12px;
                        margin-bottom:8px;
                        border-radius:12px;
                        border:1px solid {BORDER};">
                        <b>{task[1]}</b><br>
                        <span style="color:{MUTED};">
                            Priority: {task[4]}
                        </span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        else:

            st.info("No pending tasks due today.")

    with right:

        st.subheader("📅 Today's Events")

        today_events = [
            e for e in all_events
            if e[2] == today_string
        ]

        if today_events:

            for event in today_events:

                st.markdown(
                    f"""
                    <div style="
                        background:{CARD};
                        padding:12px;
                        margin-bottom:8px;
                        border-radius:12px;
                        border:1px solid {BORDER};">
                        <b>{event[1]}</b><br>
                        <span style="color:{MUTED};">
                            🕒 {event[3]}
                        </span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        else:

            st.info("No events scheduled today.")

    st.divider()

    st.subheader("🧠 DAYFLOW Daily Intelligence")

    briefing = assistant.generate_daily_brief(
        all_tasks,
        all_events
    )

    for message in briefing:
        st.write("✨", message)

    st.divider()

    st.subheader("⚡ Quick Actions")

    q1, q2, q3 = st.columns(3)

    with q1:

        st.markdown("### ➕ Create Task")
        st.caption("Organize your activities.")

        st.button(
            "Open Task Manager",
            key="quick_task",
            use_container_width=True,
            on_click=navigate_to,
            args=("📋 My Tasks",)
        )

    with q2:

        st.markdown("### 📅 Add Event")
        st.caption("Plan your meetings.")

        st.button(
            "Open Calendar",
            key="quick_calendar",
            use_container_width=True,
            on_click=navigate_to,
            args=("📅 Calendar",)
        )

    with q3:

        st.markdown("### 🤖 AI Assistant")
        st.caption("Get productivity assistance.")

        st.button(
            "Open Assistant",
            key="quick_assistant",
            use_container_width=True,
            on_click=navigate_to,
            args=("🤖 AI Assistant",)
        )

    st.divider()

    st.subheader("🌟 Stay Motivated")

    motivation_col, motivation_text = st.columns([1, 2])

    with motivation_col:

        show_image("planning", width=260)

    with motivation_text:

        st.markdown("### Small steps create big achievements.")

        st.write(
            "Stay consistent, complete your tasks, "
            "and make progress every day."
        )


# ==========================================================
# 9. MY TASKS
# ==========================================================

elif page == "📋 My Tasks":

    st.title("📋 Task Management")

    st.caption(
        "Create, organize and manage your daily activities."
    )

    image_col, text_col = st.columns([1, 2])

    with image_col:

        show_image(
            "planning",
            "Organize your work",
            width=300
        )

    with text_col:

        st.markdown("### Your productivity starts here.")

        st.write(
            "Create tasks, set deadlines, select priorities "
            "and track your progress."
        )

    st.divider()

    st.subheader("➕ Create New Task")

    with st.form("create_task_form"):

        task_title = st.text_input("Task Title")

        task_description = st.text_area(
            "Task Description"
        )

        c1, c2 = st.columns(2)

        with c1:

            due_date = st.date_input(
                "Due Date",
                value=today
            )

        with c2:

            priority = st.selectbox(
                "Priority",
                ["Low", "Medium", "High", "Critical"]
            )

        submit_task = st.form_submit_button(
            "Create Task",
            use_container_width=True
        )

        if submit_task:

            if not task_title.strip():

                st.error("Please enter a task title.")

            else:

                tasks.add_task(
                    task_title,
                    task_description,
                    due_date,
                    priority
                )

                st.success("Task created successfully!")

                st.rerun()

    st.divider()

    st.subheader("📌 Your Tasks")

    all_tasks = tasks.get_tasks()

    if not all_tasks:

        st.info("No tasks created yet.")

    else:

        for task in all_tasks:

            task_id = task[0]
            title = task[1]
            description = task[2]
            task_due = task[3]
            task_priority = task[4]
            task_status = task[5]

            with st.container(border=True):

                c1, c2, c3 = st.columns([5, 2, 2])

                with c1:

                    if task_status == "Completed":
                        st.markdown(f"~~**{title}**~~")
                    else:
                        st.markdown(f"**{title}**")

                    if description:
                        st.caption(description)

                    st.caption(f"📅 Due: {task_due}")

                with c2:

                    st.write(f"Priority: {task_priority}")

                    if task_status == "Completed":
                        st.success("Completed")
                    else:
                        st.warning("Pending")

                with c3:

                    if task_status != "Completed":

                        if st.button(
                            "✅ Complete",
                            key=f"complete_{task_id}"
                        ):

                            tasks.complete_task(task_id)
                            st.rerun()

                    if st.button(
                        "🗑️ Delete",
                        key=f"delete_{task_id}"
                    ):

                        tasks.delete_task(task_id)
                        st.rerun()

    st.divider()

    st.subheader("🧠 AI Task Duration Estimator")

    st.caption(
        "Estimate the completion time using your trained "
        "machine learning model."
    )

    if model is not None:

        priority_value = st.selectbox(
            "Task Priority",
            ["Low", "Medium", "High", "Critical"],
            key="ml_priority"
        )

        priority_mapping = {
            "Low": 1,
            "Medium": 2,
            "High": 3,
            "Critical": 4
        }

        description_words = st.number_input(
            "Estimated Description Length (words)",
            min_value=1,
            max_value=1000,
            value=30,
            key="ml_description_words"
        )

        deadline = st.number_input(
            "Days Until Deadline",
            min_value=0,
            max_value=365,
            value=3,
            key="ml_deadline"
        )

        complexity = st.slider(
            "Task Complexity",
            1,
            10,
            5,
            key="ml_complexity"
        )

        if st.button(
            "🚀 Predict Task Duration",
            use_container_width=True
        ):

            features = [[
                priority_mapping[priority_value],
                description_words,
                deadline,
                complexity
            ]]

            predicted_hours = float(
                model.predict(features)[0]
            )

            predicted_hours = max(0.5, predicted_hours)

            st.success(
                f"Estimated completion time: "
                f"{predicted_hours:.1f} hours"
            )

            st.info(
                "Experimental estimate based on synthetic training data."
            )

    else:

        st.warning(
            "ML model not found. Train your model first."
        )

        st.code(
            "python models/train_model.py",
            language="bash"
        )


# ==========================================================
# 10. CALENDAR
# ==========================================================

elif page == "📅 Calendar":

    st.title("📅 Smart Calendar")

    st.caption(
        "Manage your meetings, events and daily schedule."
    )

    image_col, text_col = st.columns([1, 2])

    with image_col:
        show_image("calendar", width=300)

    with text_col:

        st.markdown("### Organize your schedule.")

        st.write(
            "Keep track of important meetings, "
            "events and appointments."
        )

    st.divider()

    st.subheader("➕ Add New Event")

    with st.form("event_form"):

        event_title = st.text_input("Event Title")

        event_date = st.date_input(
            "Event Date",
            value=today,
            key="event_date"
        )

        event_time = st.time_input("Event Time")

        event_description = st.text_area(
            "Event Description"
        )

        submit_event = st.form_submit_button(
            "Save Event",
            use_container_width=True
        )

        if submit_event:

            if not event_title.strip():

                st.error("Enter an event title.")

            else:

                calendar_module.add_event(
                    event_title,
                    event_date,
                    event_time,
                    event_description
                )

                st.success("Event added successfully!")

                st.rerun()

    st.divider()

    st.subheader("📌 Your Events")

    all_events = calendar_module.get_events()

    if all_events:

        for event in all_events:

            with st.container(border=True):

                c1, c2 = st.columns([5, 1])

                with c1:

                    st.markdown(f"**{event[1]}**")

                    st.write(
                        f"📅 {event[2]} | 🕒 {event[3]}"
                    )

                    if event[4]:
                        st.caption(event[4])

                with c2:

                    if st.button(
                        "🗑️ Delete",
                        key=f"delete_event_{event[0]}"
                    ):

                        calendar_module.delete_event(event[0])
                        st.rerun()

    else:

        st.info("No events added yet.")


# ==========================================================
# 11. REMINDERS
# ==========================================================

elif page == "🔔 Reminders":

    st.title("🔔 Smart Reminders")

    st.caption(
        "Keep track of important deadlines."
    )

    all_tasks = tasks.get_tasks()

    overdue = [
        t for t in all_tasks
        if t[5] == "Pending" and t[3] < today_string
    ]

    due_today = [
        t for t in all_tasks
        if t[5] == "Pending" and t[3] == today_string
    ]

    upcoming = [
        t for t in all_tasks
        if t[5] == "Pending"
        and today_string < t[3] <= str(today + timedelta(days=7))
    ]

    c1, c2, c3 = st.columns(3)

    c1.metric("🚨 Overdue", len(overdue))
    c2.metric("📌 Due Today", len(due_today))
    c3.metric("🗓️ Next 7 Days", len(upcoming))

    st.divider()

    st.subheader("🚨 Overdue Tasks")

    if overdue:

        for t in overdue:
            st.error(f"**{t[1]}** — Due: {t[3]}")

    else:
        st.success("No overdue tasks.")

    st.subheader("📌 Due Today")

    if due_today:

        for t in due_today:
            st.warning(f"**{t[1]}** — {t[4]} Priority")

    else:
        st.info("No tasks due today.")

    st.subheader("🗓️ Upcoming Tasks")

    if upcoming:

        for t in upcoming:
            st.write(f"• {t[1]} — Due: {t[3]}")

    else:
        st.info("No upcoming tasks.")


# ==========================================================
# 12. EMAILS
# ==========================================================

elif page == "📧 Emails":

    st.title("📧 Email Workspace")

    image_col, text_col = st.columns([1, 2])

    with image_col:
        show_image("teamwork", width=300)

    with text_col:

        st.markdown("### Your smart email workspace.")

        st.write(
            "A dedicated space for future Gmail integration "
            "and AI-powered email management."
        )

    st.info(
        "Gmail integration is not connected yet."
    )

    st.subheader("🚀 Planned Features")

    st.write("📩 Gmail account connection")
    st.write("📬 Inbox overview")
    st.write("🧠 AI email summarization")
    st.write("⭐ Priority email detection")
    st.write("✍️ Smart reply suggestions")

    st.warning(
        "No real emails are currently being fetched or sent."
    )


# ==========================================================
# 13. AI ASSISTANT
# ==========================================================

elif page == "🤖 AI Assistant":

    st.title("🤖 DAYFLOW AI Assistant")

    st.caption(
        "Your personal productivity assistant."
    )

    image_col, text_col = st.columns([1, 2])

    with image_col:
        show_image("workspace", width=300)

    with text_col:

        st.markdown("### How can I help you today?")

        st.write(
            "Ask about pending tasks, overdue work, "
            "calendar events and productivity."
        )

    st.divider()

    if "chat_history" not in st.session_state:

        st.session_state.chat_history = [
            {
                "role": "assistant",
                "content": (
                    "Hello! 👋 I'm DAYFLOW. "
                    "Ask me about your tasks, calendar or productivity."
                )
            }
        ]

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

    user_question = st.chat_input(
        "Ask DAYFLOW anything..."
    )

    if user_question:

        st.session_state.chat_history.append({
            "role": "user",
            "content": user_question
        })

        response = assistant.chatbot_response(
            user_question,
            tasks.get_tasks(),
            calendar_module.get_events()
        )

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": response
        })

        st.rerun()

    if st.button("🗑️ Clear Chat"):

        st.session_state.chat_history = []

        st.rerun()


# ==========================================================
# 14. RESEARCH BRIEF
# ==========================================================

elif page == "📚 Research Brief":

    st.title("📚 AI Research Intelligence")

    st.caption(
        "Extract summaries and keywords from research documents."
    )

    image_col, text_col = st.columns([1, 2])

    with image_col:
        show_image("research", width=300)

    with text_col:

        st.markdown("### Turn lengthy content into useful insights.")

        st.write(
            "Paste research content to extract a summary, "
            "keywords and document statistics."
        )

    st.divider()

    topic = st.text_input(
        "Research Topic",
        placeholder="Enter your research topic"
    )

    document_text = st.text_area(
        "Paste Research Content",
        height=250,
        placeholder="Paste your research paper or article here..."
    )

    if st.button(
        "🧠 Generate Research Brief",
        use_container_width=True
    ):

        if not document_text.strip():

            st.error("Please enter research content.")

        else:

            result = research.generate_research_brief(
                topic,
                document_text
            )

            st.divider()

            st.subheader("📄 Research Summary")

            st.write(result["summary"])

            c1, c2 = st.columns(2)

            c1.metric(
                "Word Count",
                result["word_count"]
            )

            c2.metric(
                "Character Count",
                result["character_count"]
            )

            st.subheader("🔑 Extracted Keywords")

            keywords = [
                word for word, count in result["keywords"]
            ]

            st.write(", ".join(keywords))


# ==========================================================
# 15. DECISION LAB
# ==========================================================

elif page == "⚖️ Decision Lab":

    st.title("⚖️ AI Decision Lab")

    st.caption(
        "Compare two options using weighted criteria."
    )

    option_a_name = st.text_input(
        "Option A Name",
        value="Option A"
    )

    option_b_name = st.text_input(
        "Option B Name",
        value="Option B"
    )

    st.divider()

    st.subheader("Rate Each Option")

    criteria = [
        "Cost",
        "Quality",
        "Time",
        "Convenience",
        "Long-term Value"
    ]

    option_a = {}
    option_b = {}
    weights = {}

    for criterion in criteria:

        st.markdown(f"### {criterion}")

        c1, c2, c3 = st.columns(3)

        with c1:

            option_a[criterion] = st.slider(
                f"{option_a_name} Rating",
                1,
                10,
                7,
                key=f"a_{criterion}"
            )

        with c2:

            option_b[criterion] = st.slider(
                f"{option_b_name} Rating",
                1,
                10,
                7,
                key=f"b_{criterion}"
            )

        with c3:

            weights[criterion] = st.slider(
                "Importance",
                1,
                10,
                5,
                key=f"w_{criterion}"
            )

    if st.button(
        "⚖️ Compare Options",
        use_container_width=True
    ):

        result = decision.weighted_comparison(
            option_a,
            option_b,
            weights
        )

        c1, c2 = st.columns(2)

        c1.metric(
            option_a_name,
            f"{result['score_a']}/10"
        )

        c2.metric(
            option_b_name,
            f"{result['score_b']}/10"
        )

        if result["winner"] == "Option A":

            st.success(
                f"Recommended: {option_a_name}"
            )

        elif result["winner"] == "Option B":

            st.success(
                f"Recommended: {option_b_name}"
            )

        else:

            st.info("Both options have equal scores.")


# ==========================================================
# 16. ANALYTICS
# ==========================================================

elif page == "📊 Analytics":

    st.title("📊 Productivity Analytics")

    st.caption(
        "Understand your productivity through data."
    )

    image_col, text_col = st.columns([1, 2])

    with image_col:
        show_image("analytics", width=300)

    with text_col:

        st.markdown("### Your productivity at a glance.")

        st.write(
            "Analyze task completion, priorities and "
            "your overall progress."
        )

    all_tasks = tasks.get_tasks()

    stats = tasks.get_task_statistics()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Tasks", stats["total"])
    c2.metric("Completed", stats["completed"])
    c3.metric("Pending", stats["pending"])
    c4.metric("Overdue", stats["overdue"])

    st.divider()

    if all_tasks:

        df = pd.DataFrame(
            all_tasks,
            columns=[
                "ID",
                "Title",
                "Description",
                "Due Date",
                "Priority",
                "Status",
                "Created At"
            ]
        )

        left, right = st.columns(2)

        with left:

            st.subheader("📊 Task Status")

            status_counts = (
                df["Status"]
                .value_counts()
                .reset_index()
            )

            status_counts.columns = [
                "Status",
                "Count"
            ]

            fig = px.pie(
                status_counts,
                names="Status",
                values="Count",
                hole=0.55,
                title="Completed vs Pending",
                color_discrete_sequence=[
                    "#e9b93f",
                    "#45bd91"
                ]
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with right:

            st.subheader("🎯 Priority Distribution")

            priority_counts = (
                df["Priority"]
                .value_counts()
                .reset_index()
            )

            priority_counts.columns = [
                "Priority",
                "Count"
            ]

            fig = px.bar(
                priority_counts,
                x="Priority",
                y="Count",
                title="Tasks by Priority",
                color="Priority",
                color_discrete_sequence=px.colors.qualitative.Pastel
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        st.divider()

        st.subheader("📋 Complete Task Dataset")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        completion_rate = (
            stats["completed"] / stats["total"] * 100
            if stats["total"] > 0 else 0
        )

        st.subheader("🎯 Overall Completion Rate")

        st.progress(int(completion_rate))

        st.write(
            f"**{completion_rate:.1f}%** of your tasks are completed."
        )

    else:

        st.info(
            "Create some tasks to unlock productivity analytics."
        )


# ==========================================================
# 17. FOOTER
# ==========================================================

st.divider()

st.markdown(
    f"""
    <div style="text-align:center;padding:15px;">
        <h3>🧠 DAYFLOW</h3>
        <p style="color:{MUTED};">
            Plan • Focus • Achieve
        </p>
        <p style="color:{MUTED};font-size:12px;">
            AI-Powered Life Management Workspace
            <br>
            Active Theme: {theme_name}
        </p>
    </div>
    """,
    unsafe_allow_html=True
)
