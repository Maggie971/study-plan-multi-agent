# formatter.py

from typing import Dict, Any, List


def render_human_readable_plan(plan: Dict[str, Any]) -> str:
    """
    Convert the JSON plan produced by Agent 3 into a human-readable weekly schedule.
    """
    lines: List[str] = []

    week_range = plan.get("week_range", "")
    if week_range:
        lines.append(f"Weekly study plan: {week_range}")
    else:
        lines.append("Weekly study plan")

    lines.append("")  # blank line

    daily_plan = plan.get("daily_plan", {})
    day_order = [
        ("monday", "MONDAY"),
        ("tuesday", "TUESDAY"),
        ("wednesday", "WEDNESDAY"),
        ("thursday", "THURSDAY"),
        ("friday", "FRIDAY"),
        ("saturday", "SATURDAY"),
        ("sunday", "SUNDAY"),
    ]

    for key, title in day_order:
        blocks = daily_plan.get(key, [])
        if not blocks:
            continue

        lines.append(title)
        for block in blocks:
            start = block.get("start", "??:??")
            end = block.get("end", "??:??")
            course = block.get("course", "Unknown course")
            task = block.get("task", "Study")
            lines.append(f"  {start}-{end}: {course} - {task}")
        lines.append("")

    notes = plan.get("notes", {})
    focus = notes.get("focus_this_week", [])
    upcoming = notes.get("upcoming_deadlines", [])
    explanation = notes.get("explanation", "")

    if focus:
        lines.append("Focus courses this week: " + ", ".join(focus))

    if upcoming:
        lines.append("Upcoming deadlines:")
        for item in upcoming:
            course = item.get("course", "Unknown")
            item_type = item.get("type", "task")
            date = item.get("date", "")
            lines.append(f"  - {course} {item_type} due on {date}")

    if explanation:
        lines.append("Explanation: " + explanation)

    return "\n".join(lines)
