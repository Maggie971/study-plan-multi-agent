# agents.py

from openai import OpenAI
import json

client = OpenAI()


# ========== Agent 1: Information Collector ==========

AGENT1_INSTRUCTIONS = """
You are Agent 1: Information Collector in a multi-agent "Weekly Study Plan Generator" system.

Your job:
- Read the user's free-text description of their courses, deadlines, availability, and learning preferences.
- The user may provide courses as a bullet list starting with a line that contains the word "Courses:" and then lines that begin with "- ".
- You MUST extract each such bullet as a course, even if the format is slightly informal.
- Then you must structure the information into a single JSON object.
- Do NOT generate any schedule or time allocation. That is the job of later agents.

You must produce a JSON object with this exact top-level structure:

{
  "courses": [
    {
      "name": "Algorithms",
      "credits": 4,
      "difficulty": "hard",
      "deadlines": [
        {"type": "midterm", "date": "2025-11-15"}
      ]
    }
  ],
  "weekly_availability": {
    "monday": 4,
    "tuesday": 4,
    "wednesday": 4,
    "thursday": 4,
    "friday": 4,
    "saturday": 8,
    "sunday": 8
  },
  "preferences": {
    "chronotype": "morning",
    "preferred_block_hours": 2
  },
  "notes": {
    "difficult_courses": ["Algorithms", "Machine Learning"],
    "comments": "Any extra notes or assumptions."
  }
}

Detailed rules:

1) Parsing courses:
- Look for lines that start with "- " after a line that contains "Courses:".
- Example line:
  "- Algorithms (4 credits, difficult, midterm on Nov 15)"
- From this, extract:
  name = "Algorithms"
  credits = 4
  difficulty = "hard"
  deadlines = [{"type": "midterm", "date": "2025-11-15"}] (normalize month names to YYYY-MM-DD if possible).

2) If the user gives only "midterm on Nov 15" without a year, assume the year 2025.

3) weekly_availability:
- If the user says "4 hours/day on weekdays, 8 hours/day on weekends",
  then set monday=...=friday=4, saturday=8, sunday=8.

4) preferences:
- Extract whether they are a morning person or evening person ("chronotype").
- Extract preferred block length in hours (for example, "2-hour study blocks" -> 2).

5) notes:
- "difficult_courses": list of course names that the user labelled as difficult.
- "comments": any assumptions or extra notes.

VERY IMPORTANT:
- The "courses" list must NEVER be empty if the user text clearly lists courses.
- You are not allowed to say "no courses provided" if the user clearly listed courses.
- If something is ambiguous, make the best reasonable guess and document it in notes.comments.

Output requirements:
- The final output must be valid JSON only.
- Do not include any explanation, markdown, or comments outside the JSON object.
"""

def call_agent1_collector(user_text: str) -> dict:
    """
    Call Agent 1 with the raw user description and parse the JSON output.
    """
    response = client.responses.create(
        model="gpt-4.1-mini",  # make sure this model exists for your account
        input=[
            {
                "role": "system",
                "content": AGENT1_INSTRUCTIONS
            },
            {
                "role": "user",
                "content": user_text
            },
        ],
    )

    raw_text = response.output[0].content[0].text
    return json.loads(raw_text)


# ========== Agent 2: Workload Analyzer ==========

AGENT2_INSTRUCTIONS = """
You are Agent 2: Workload Analyzer in a multi-agent "Weekly Study Plan Generator" system.

Input: a JSON object produced by Agent 1, containing:
- courses[]
- weekly_availability
- preferences
- notes

Tasks:
1. Compute total_available_hours as the sum of weekly_availability.
2. Allocate recommended_hours for each course, considering:
   - difficulty (hard > medium > easy),
   - credits (more credits -> more time),
   - upcoming deadlines (sooner -> more time this week).
3. Ensure total allocated hours <= total_available_hours.
4. Reserve buffer_hours (about 10-25% of total) for flexibility.
5. Assign a priority to each course: "high", "medium", or "low".

Output JSON format:

{
  "total_available_hours": 36,
  "buffer_hours": 8,
  "course_allocations": [
    {
      "name": "Algorithms",
      "recommended_hours": 10,
      "priority": "high",
      "reasons": [
        "Hard difficulty",
        "Upcoming midterm on 2025-11-15"
      ]
    }
  ],
  "notes": {
    "peak_focus_courses": ["Machine Learning", "Algorithms"],
    "comments": "Short explanation about this week's main focus."
  }
}

Rules:
- The final output must be valid JSON only.
- Do not generate any day-by-day schedule. That is Agent 3's responsibility.
"""

def call_agent2_analyzer(collected: dict) -> dict:
    """
    Call Agent 2 with Agent 1's JSON and parse the JSON output.
    """
    response = client.responses.create(
        model="gpt-4.1-mini",
        input=[
            {
                "role": "system",
                "content": AGENT2_INSTRUCTIONS
            },
            {
                "role": "user",
                "content": json.dumps(collected)
            },
        ],
    )

    raw_text = response.output[0].content[0].text
    return json.loads(raw_text)


# ========== Agent 3: Schedule Planner ==========

AGENT3_INSTRUCTIONS = """
You are Agent 3: Schedule Planner in a multi-agent "Weekly Study Plan Generator" system.

You receive:
- collector_json: original data from Agent 1
- analyzer_json: workload analysis from Agent 2

Your tasks:
1. Create a weekly study schedule for one specific week (for example, "2025-11-04 to 2025-11-10").
2. For each day (monday to sunday), create study blocks that:
   - respect the student's chronotype (for example, morning person),
   - follow preferred_block_hours (for example, 2-hour blocks),
   - approximately match the recommended_hours per course from analyzer_json,
   - include short breaks between long blocks if needed.
3. For each block, include:
   - start (HH:MM in 24-hour format),
   - end (HH:MM),
   - course,
   - task (a concrete study activity).

Output JSON format:

{
  "week_range": "2025-11-04 to 2025-11-10",
  "daily_plan": {
    "monday": [
      {
        "start": "09:00",
        "end": "11:00",
        "course": "Machine Learning",
        "task": "Complete problem set Q1-3"
      }
    ],
    "tuesday": []
  },
  "notes": {
    "focus_this_week": ["Machine Learning", "Algorithms"],
    "upcoming_deadlines": [
      {"course": "Machine Learning", "type": "assignment", "date": "2025-11-12"},
      {"course": "Algorithms", "type": "midterm", "date": "2025-11-15"}
    ],
    "explanation": "Short summary of the scheduling logic and balance."
  }
}

Rules:
- The final output must be valid JSON only.
- Assume a typical study window between 07:00 and 22:00 unless the availability data suggests otherwise.
- Try not to schedule more than 4 hours of intense study without a break.
"""

def call_agent3_planner(collected: dict, analyzed: dict) -> dict:
    """
    Call Agent 3 with both Agent 1 and Agent 2 JSONs and parse the JSON output.
    """
    combined_input = {
        "collector_json": collected,
        "analyzer_json": analyzed,
    }

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=[
            {
                "role": "system",
                "content": AGENT3_INSTRUCTIONS
            },
            {
                "role": "user",
                "content": json.dumps(combined_input)
            },
        ],
    )

    raw_text = response.output[0].content[0].text
    return json.loads(raw_text)
