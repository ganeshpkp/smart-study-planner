
import os

from html import escape
from datetime import date


def format_duration(minutes):

    minutes = int(minutes or 0)

    hours, mins = divmod(minutes, 60)

    if hours and mins:
        return f"{hours}h {mins}m"

    if hours:
        return f"{hours}h"

    return f"{mins}m"


def safe(value):

    return escape(
        str(value or ""),
        quote=True
    )


def format_date(value):

    if not value:
        return "Not scheduled"

    return date.fromisoformat(
        str(value)[:10]
    ).strftime("%d %b %Y")


def generate_email_template(plan):

    student_name = plan.get(
        "student_name"
    ) or "Student"

    overview = plan["overview"]

    yesterday = plan["yesterday_overview"]

    frontend_url = os.getenv(
        "FRONTEND_URL",
        "http://localhost:5173"
    ).rstrip("/")

    adherence = yesterday.get(
        "adherence_percentage"
    )

    adherence_text = (
        f"{adherence:.1f}%"
        if adherence is not None
        else "N/A"
    )

    missed_rows = ""

    for item in plan["missed_topics"]:

        missed_rows += f"""
        <tr>
            <td style="padding:12px;
                border-bottom:1px solid #e2e8f0;">
                {safe(item['subject_name'])}
            </td>
            <td style="padding:12px;
                border-bottom:1px solid #e2e8f0;">
                {safe(item['topic_name'])}
                <br>
                <small>
                    {safe(item['session_type']).title()}
                </small>
            </td>
            <td style="padding:12px;
                color:#b45309;">
                {format_duration(
                    item['recommended_minutes']
                )}
            </td>
        </tr>
        """

    if not missed_rows:

        missed_rows = """
        <tr>
            <td colspan="3" style="padding:12px;">
                No specific missed topics identified.
                Check your recorded study activity.
            </td>
        </tr>
        """

    plan_rows = ""

    for index, item in enumerate(
        plan["daily_plan"], start=1
    ):

        label = (
            "Catch-up"
            if item["is_backlog"]
            else "Scheduled"
        )

        plan_rows += f"""
        <tr>
            <td style="padding:12px;">
                {index}
            </td>
            <td style="padding:12px;">
                <strong>
                    {safe(item['topic_name'])}
                </strong>
                <br>
                <small style="color:#64748b;">
                    {safe(item['subject_name'])}
                </small>
                <br>
                <small>
                    {label} |
                    {safe(item['session_type']).title()}
                </small>
            </td>
            <td style="padding:12px;">
                {format_duration(
                    item['duration_minutes']
                )}
            </td>
            <td style="padding:12px;">
                {format_date(item.get('exam_date'))}
            </td>
        </tr>
        """

    if not plan_rows:

        plan_rows = """
        <tr>
            <td colspan="4" style="padding:12px;">
                No study sessions could be allocated
                within today's saved availability.
                Open your planner to review your schedule.
            </td>
        </tr>
        """

    deferred_rows = ""

    for item in plan["deferred_topics"]:

        deferred_rows += f"""
        <li style="margin-bottom:8px;">
            {safe(item['subject_name'])} —
            {safe(item['topic_name'])}:
            {format_duration(
                item['remaining_minutes']
            )}
        </li>
        """

    deferred_section = ""

    if deferred_rows:

        deferred_section = f"""
        <div style="background:#fffbeb;
            padding:18px;
            border-radius:10px;
            margin-top:20px;">

            <h3 style="color:#92400e;">
                Remaining workload
            </h3>

            <p>
                These topics could not fit into
                today's available study time.
            </p>

            <ul>{deferred_rows}</ul>

            <p>
                Review your timetable to reschedule them.
            </p>
        </div>
        """

    subject = (
        "StudyFlow AI | Your catch-up study plan - "
        + format_date(plan["date"])
    )

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <body style="
        margin:0;
        padding:20px;
        background:#f1f5f9;
        font-family:Arial,sans-serif;
        color:#1e293b;
    ">

    <div style="
        max-width:700px;
        margin:auto;
        background:#ffffff;
        border-radius:14px;
        overflow:hidden;
    ">

        <div style="
            background:#4f46e5;
            color:white;
            padding:30px;
        ">
            <h1 style="margin:0;">
                StudyFlow AI
            </h1>

            <p style="margin-bottom:0;">
                Your personalized daily study plan
            </p>
        </div>

        <div style="padding:25px;">

            <h2>
                Good morning, {safe(student_name)}!
            </h2>

            <p>
                Some of your recorded study targets
                from {format_date(plan['previous_date'])}
                were not achieved.
            </p>

            <p>
                Here is a recommended catch-up plan
                based on your academic schedule.
            </p>

            <h3>Yesterday's performance</h3>

            <table width="100%" cellpadding="12"
                style="background:#f8fafc;
                border-radius:10px;">

                <tr>
                    <td>Planned study</td>
                    <td>
                        <strong>
                        {format_duration(
                            yesterday['planned_minutes']
                        )}
                        </strong>
                    </td>
                </tr>

                <tr>
                    <td>Recorded study</td>
                    <td>
                        <strong>
                        {format_duration(
                            yesterday['actual_minutes']
                        )}
                        </strong>
                    </td>
                </tr>

                <tr>
                    <td>Time adherence</td>
                    <td>
                        <strong>{adherence_text}</strong>
                    </td>
                </tr>

                <tr>
                    <td>Study time deficit</td>
                    <td style="color:#b45309;">
                        <strong>
                        {format_duration(
                            yesterday['deficit_minutes']
                        )}
                        </strong>
                    </td>
                </tr>
            </table>

            <h3>Missed study topics</h3>

            <table width="100%" cellspacing="0"
                style="font-size:14px;">

                <tr style="background:#f1f5f9;">
                    <th align="left"
                        style="padding:12px;">
                        Subject
                    </th>
                    <th align="left"
                        style="padding:12px;">
                        Topic
                    </th>
                    <th align="left"
                        style="padding:12px;">
                        Catch-up
                    </th>
                </tr>

                {missed_rows}

            </table>

            <h3>
                Today's plan —
                {format_date(plan['date'])}
            </h3>

            <table width="100%" cellspacing="0"
                style="font-size:14px;">

                <tr style="
                    background:#4f46e5;
                    color:white;
                ">
                    <th style="padding:10px;">#</th>
                    <th align="left"
                        style="padding:10px;">
                        Topic
                    </th>
                    <th align="left"
                        style="padding:10px;">
                        Duration
                    </th>
                    <th align="left"
                        style="padding:10px;">
                        Exam
                    </th>
                </tr>

                {plan_rows}

            </table>

            <div style="
                background:#eef2ff;
                padding:20px;
                border-radius:10px;
                margin-top:20px;
            ">

                <p>
                    Available study time:
                    <strong>
                    {format_duration(
                        overview['available_minutes']
                    )}
                    </strong>
                </p>

                <p>
                    Catch-up time:
                    <strong>
                    {format_duration(
                        overview['catch_up_minutes']
                    )}
                    </strong>
                </p>

                <p>
                    Regular study time:
                    <strong>
                    {format_duration(
                        overview['regular_minutes']
                    )}
                    </strong>
                </p>

                <h2 style="color:#4f46e5;">
                    Total target:
                    {format_duration(
                        overview['scheduled_minutes']
                    )}
                </h2>

            </div>

            {deferred_section}

            <p style="color:#64748b;">
                This plan is a recommendation based
                on your saved timetable and recorded
                study sessions. Update your progress
                if any records are missing.
            </p>

            <div style="
                text-align:center;
                margin:30px 0;
            ">

                <a href="{safe(frontend_url)}/dashboard"
                    style="
                        background:#4f46e5;
                        color:white;
                        padding:15px 24px;
                        text-decoration:none;
                        border-radius:8px;
                        display:inline-block;
                    ">
                    Open Study Dashboard
                </a>

            </div>

            <p>
                Keep making progress,<br>
                <strong>StudyFlow AI</strong>
            </p>

        </div>

        <div style="
            background:#f8fafc;
            padding:20px;
            text-align:center;
            color:#64748b;
            font-size:12px;
        ">

            Automated study notification.

            <br><br>

            <a href="{safe(frontend_url)}/settings">
                Manage email notification preferences
            </a>

        </div>

    </div>
    </body>
    </html>
    """

    # Plain-text alternative for email clients
    # that do not display HTML.

    lines = [
        f"Good morning, {student_name}!",
        "",
        "Yesterday's study performance:",
        (
            "Planned: "
            + format_duration(
                yesterday["planned_minutes"]
            )
        ),
        (
            "Recorded: "
            + format_duration(
                yesterday["actual_minutes"]
            )
        ),
        f"Time adherence: {adherence_text}",
        (
            "Deficit: "
            + format_duration(
                yesterday["deficit_minutes"]
            )
        ),
        "",
        "Missed topics:"
    ]

    for item in plan["missed_topics"]:

        lines.append(
            f"- {item['subject_name']} | "
            f"{item['topic_name']} | "
            f"{format_duration(item['recommended_minutes'])}"
        )

    lines.extend([
        "",
        "Today's recommended study plan:"
    ])

    for item in plan["daily_plan"]:

        lines.append(
            f"- {item['subject_name']} | "
            f"{item['topic_name']} | "
            f"{item['session_type']} | "
            f"{format_duration(item['duration_minutes'])}"
        )

    if not plan["daily_plan"]:

        lines.append(
            "No sessions allocated. "
            "Please review your daily availability."
        )

    lines.extend([
        "",
        "Total study target: "
        + format_duration(
            overview["scheduled_minutes"]
        )
    ])

    if plan["deferred_topics"]:

        lines.extend([
            "",
            "Remaining workload:"
        ])

        for item in plan["deferred_topics"]:

            lines.append(
                f"- {item['subject_name']} | "
                f"{item['topic_name']} | "
                f"{format_duration(item['remaining_minutes'])}"
            )

    lines.extend([
        "",
        f"Dashboard: {frontend_url}/dashboard",
        f"Preferences: {frontend_url}/settings",
        "",
        "Regards,",
        "StudyFlow AI"
    ])

    return {
        "subject": subject,
        "html_content": html_content,
        "text_content": "\n".join(lines)
    }
