# chatbot.py

from src.agents import (
    call_agent1_collector,
    call_agent2_analyzer,
    call_agent3_planner,
)
from formatter import render_human_readable_plan


def run_chatbot_once() -> None:
    """
    Simple command-line chatbot that orchestrates the three agents:
    1) Collector
    2) Analyzer
    3) Planner
    This version reads multi-line user input until a line containing only 'END'.
    """
    print("Multi-Agent Study Plan Chatbot")
    print("--------------------------------")
    print("Please describe your courses, credits, difficulty, deadlines,")
    print("available study hours per day, and study preferences.")
    print("You can paste multiple lines. When you are done, type 'END' on a new line.")
    print("")
    print("Example input:")
    print("Courses:")
    print("- Algorithms (4 credits, difficult, midterm on Nov 15)")
    print("- Database Systems (3 credits, medium, project due Nov 20)")
    print("- Machine Learning (3 credits, difficult, assignment due Nov 12)")
    print("- Software Engineering (3 credits, easy, no immediate deadlines)")
    print("")
    print("Available time: 4 hours/day on weekdays, 8 hours/day on weekends.")
    print("Preferences: Morning person, prefers 2-hour study blocks.")
    print("")
    print("Now type your description (finish with a line containing only 'END'):")

    # Read multi-line input
    lines = []
    while True:
        line = input()
        if line.strip().upper() == "END":
            break
        lines.append(line)

    user_text = "\n".join(lines)

    # 1) Agent 1: collect and structure data
    collected = call_agent1_collector(user_text)
    print("\n[DEBUG] Agent 1 collected JSON:")
    print(collected)

    # 2) Agent 2: analyze workload and allocate hours
    analyzed = call_agent2_analyzer(collected)
    print("\n[DEBUG] Agent 2 analyzed JSON:")
    print(analyzed)

    # 3) Agent 3: generate detailed weekly schedule
    plan = call_agent3_planner(collected, analyzed)

    # 4) Render the final plan as readable text
    readable = render_human_readable_plan(plan)

    print("\nGenerated weekly study plan:\n")
    print(readable)


if __name__ == "__main__":
    run_chatbot_once()
