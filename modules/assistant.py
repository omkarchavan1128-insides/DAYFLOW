
from datetime import date, datetime
from zoneinfo import ZoneInfo


def current_ist_time():
    """Return the current date and time in India Standard Time."""
    return datetime.now(ZoneInfo("Asia/Kolkata"))


# ==========================================
# 1. DYNAMIC GREETING
# ==========================================

def generate_greeting():

    hour = current_ist_time().hour

    if hour < 12:
        return "Good Morning", "🌅"

    elif hour < 17:
        return "Good Afternoon", "☀️"

    elif hour < 21:
        return "Good Evening", "🌆"

    else:
        return "Good Night", "🌙"


# ==========================================
# 2. DAILY AI BRIEFING
# ==========================================

def generate_daily_brief(tasks, events):

    today = str(current_ist_time().date())

    pending = [
        task for task in tasks
        if task[5] == "Pending"
    ]

    today_tasks = [
        task for task in pending
        if task[3] == today
    ]

    overdue = [
        task for task in pending
        if task[3] < today
    ]

    today_events = [
        event for event in events
        if event[2] == today
    ]

    messages = []

    messages.append(
        f"You have {len(pending)} pending tasks."
    )

    messages.append(
        f"{len(today_tasks)} tasks are due today."
    )

    messages.append(
        f"{len(overdue)} tasks are overdue."
    )

    messages.append(
        f"You have {len(today_events)} events today."
    )

    if overdue:

        messages.append(
            "Recommendation: Start by reviewing your overdue tasks."
        )

    elif today_tasks:

        messages.append(
            "Recommendation: Focus on your highest-priority tasks first."
        )

    else:

        messages.append(
            "Your schedule is clear. Consider planning ahead."
        )

    return messages


# ==========================================
# 3. DAYFLOW CHATBOT
# ==========================================

def chatbot_response(question, tasks, events):

    q = question.lower().strip()

    # Greeting
    if any(word in q for word in ["hello", "hi", "hey"]):

        return (
            "Hello! 👋 I'm DAYFLOW, your personal "
            "productivity assistant. How can I help you today?"
        )

    # Task management
    if "task" in q or "todo" in q:

        pending = [
            task for task in tasks
            if task[5] == "Pending"
        ]

        if not pending:

            return "You currently have no pending tasks. Great work!"

        result = "📋 Your Pending Tasks:\n\n"

        for task in pending[:10]:

            result += (
                f"• {task[1]} | "
                f"{task[4]} Priority | "
                f"Due: {task[3]}\n"
            )

        return result

    # Overdue tasks
    if "overdue" in q:

        overdue = [
            task for task in tasks
            if task[5] == "Pending"
            and task[3] < str(current_ist_time().date())
        ]

        if not overdue:
            return "You have no overdue tasks. Excellent!"

        result = "🚨 Overdue Tasks:\n\n"

        for task in overdue:

            result += f"• {task[1]} | Due: {task[3]}\n"

        return result

    # Calendar and meetings
    if any(word in q for word in ["event", "meeting", "calendar", "schedule"]):

        today_events = [
            event for event in events
            if event[2] == str(current_ist_time().date())
        ]

        if not today_events:

            return "📅 You have no events scheduled today."

        result = "📅 Today's Schedule:\n\n"

        for event in today_events:

            result += (
                f"• {event[1]} "
                f"at {event[3]}\n"
            )

        return result

    # Current date
    if any(word in q for word in ["time", "date", "today"]):

        return (
            "📅 Today is "
            + current_ist_time().strftime("%A, %d %B %Y")
        )

    # High priority tasks
    if any(word in q for word in ["priority", "important", "urgent"]):

        important = [
            task for task in tasks
            if task[5] == "Pending"
            and task[4] in ["High", "Critical"]
        ]

        if not important:

            return "You have no high-priority pending tasks."

        result = "🔥 Important Tasks:\n\n"

        for task in important:

            result += (
                f"• {task[1]} "
                f"({task[4]} Priority)\n"
            )

        return result

    # Completed tasks
    if "completed" in q or "finished" in q:

        completed = [
            task for task in tasks
            if task[5] == "Completed"
        ]

        return (
            f"✅ You have completed "
            f"{len(completed)} tasks."
        )

    # Productivity
    if "productivity" in q or "progress" in q:

        total = len(tasks)

        completed = sum(
            task[5] == "Completed"
            for task in tasks
        )

        if total == 0:
            return "Start creating tasks to track your productivity."

        percentage = (completed / total) * 100

        return (
            f"📊 Your productivity overview:\n\n"
            f"Total Tasks: {total}\n"
            f"Completed: {completed}\n"
            f"Progress: {percentage:.1f}%"
        )

    # Default response
    return (
        "I'm DAYFLOW, your personal productivity assistant. 🤖\n\n"
        "You can ask me:\n"
        "• Show my tasks\n"
        "• What is overdue?\n"
        "• Show today's meetings\n"
        "• What are my important tasks?\n"
        "• How many tasks have I completed?\n"
        "• Show my productivity progress"
    )
