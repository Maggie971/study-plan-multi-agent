## Multi-Agent Study Plan Generator

**CSYE 7374 — Extra Credit Assignment (Fall 2025)**  
**Student: Meizi Yang**

### Overview

This project implements a simple multi-agent system using the OpenAI API.
The system generates a weekly study schedule from student course information, deadlines, availability, and learning preferences.

The assignment allows agents to communicate either **through workflows** or **API handoffs**.
This implementation uses **API handoffs**, where agents exchange JSON objects programmatically, and the three agents themselves are defined in the OpenAI Agent Builder UI.

---

## Agent Architecture

### Agent 1 — Information Collector

- Extracts structured information from raw student input.
- Produces JSON containing courses, credits, difficulty, deadlines, weekly availability, and study preferences.
- No scheduling is done here.

### Agent 2 — Workload Analyzer

- Consumes Agent 1 JSON.
- Computes total available study hours.
- Allocates recommended hours per course based on difficulty, deadlines, and credit weight.
- Outputs time allocation JSON.

### Agent 3 — Schedule Planner

- Consumes Agent 1 JSON + Agent 2 JSON.
- Generates a detailed weekly plan (Monday–Sunday) with time blocks and tasks.
- Respects chronotype and study-block preferences.

### Orchestrator (chatbot.py)

- Receives user input.
- Calls Agent 1 → Agent 2 → Agent 3 in sequence.
- Formats the final plan for display.

---

## Workflow Diagram

```text
User Input
      ↓
Agent 1 — Information Collector
      ↓ JSON
Agent 2 — Workload Analyzer
      ↓ JSON
Agent 3 — Schedule Planner
      ↓
Final Weekly Study Plan (natural language)
````

---

## Files Included

```text
src/agents.py      # Wrapper calls to the three agents and their prompts
src/chatbot.py     # Orchestrator and multi-line user input interface
src/formatter.py   # Converts JSON plan into human-readable output
requirements.txt   # Python dependencies
report/StudyPlan_Report.pdf          # Two-page write-up
report/screenshots/                  # Agent configuration and execution screenshots
```

---

## Running the System

All commands below assume you are in the repository root.

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Set API key

```bash
export OPENAI_API_KEY="your-key-here"
```

(Use `set OPENAI_API_KEY=your-key-here` on Windows.)

### 3. Run the chatbot from the `src` directory

```bash
cd src
python chatbot.py
```

### 4. Enter multi-line input, then type `END`

Example:

```text
Courses:
- Algorithms (4 credits, difficult, midterm on Nov 15)
- Database Systems (3 credits, medium, project due Nov 20)
- Machine Learning (3 credits, difficult, assignment due Nov 12)
- Software Engineering (3 credits, easy, no immediate deadlines)

Available time: 4 hours/day on weekdays, 8 hours/day on weekends.
Preferences: Morning person, prefers 2-hour study blocks.
END
```

The orchestrator will then call the three agents in sequence and print a weekly study plan.

---

## Notes on Agent Builder

The three agents (Information Collector, Workload Analyzer, Schedule Planner) are defined using the OpenAI Agent Builder UI.

This repository uses a Python orchestrator (`chatbot.py`) to call those agents via the OpenAI API and to pass JSON outputs between them, following the assignment’s allowance:

> “Agents may pass tasks to one another through workflows **or API handoffs**.”

Screenshots of the Agent Builder configurations and one full execution example are included in the `report/screenshots` directory and referenced in the two-page report.

