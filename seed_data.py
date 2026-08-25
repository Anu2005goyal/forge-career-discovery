import json

from challenge_bank import build_challenge_bank
from database import get_db

CHALLENGE_TARGET = 500


def seed_all(force_challenges: bool = False):
    conn = get_db()
    cur = conn.cursor()

    count = cur.execute("SELECT COUNT(*) FROM challenges").fetchone()[0]
    if force_challenges or count < CHALLENGE_TARGET:
        # Clear attempts + challenges so IDs stay consistent with the new bank
        cur.execute("DELETE FROM challenge_attempts")
        cur.execute("DELETE FROM challenges")
        seed_challenges(cur)

    if cur.execute("SELECT COUNT(*) FROM quiz_questions").fetchone()[0] == 0:
        seed_quiz(cur)
    if cur.execute("SELECT COUNT(*) FROM badges").fetchone()[0] == 0:
        seed_badges(cur)
    if cur.execute("SELECT COUNT(*) FROM careers").fetchone()[0] == 0:
        seed_careers(cur)

    conn.commit()
    conn.close()


def seed_challenges(cur):
    challenges = build_challenge_bank(CHALLENGE_TARGET)
    for c in challenges:
        cur.execute(
            """
            INSERT INTO challenges
            (title, skill, difficulty, description, starter_code, solution, test_cases,
             xp_reward, options, correct_answer, challenge_type)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                c["title"],
                c["skill"],
                c["difficulty"],
                c["description"],
                c["starter_code"],
                c["solution"],
                c["test_cases"],
                c["xp_reward"],
                c["options"],
                c["correct_answer"],
                c["challenge_type"],
            ),
        )


def seed_quiz(cur):
    questions = [
        {
            "scenario": "A startup needs a landing page live by Friday. What energizes you most?",
            "option_a": "Designing the visual layout and polish",
            "option_b": "Building interactive UI with JavaScript",
            "option_c": "Modeling the data and APIs behind it",
            "option_d": "Automating deploy + analyzing traffic",
            "weights": {
                "Frontend Developer": {"a": 3, "b": 2, "c": 0, "d": 0},
                "Full-Stack Developer": {"a": 1, "b": 2, "c": 2, "d": 1},
                "Data Analyst": {"a": 0, "b": 0, "c": 2, "d": 3},
                "Backend Developer": {"a": 0, "b": 1, "c": 3, "d": 1},
                "DevOps Engineer": {"a": 0, "b": 0, "c": 1, "d": 3},
                "ML Engineer": {"a": 0, "b": 0, "c": 2, "d": 2},
            },
        },
        {
            "scenario": "You're stuck on a bug at 11 PM. Your instinct is to…",
            "option_a": "Inspect the DOM / CSS until it looks right",
            "option_b": "Trace the request/response flow",
            "option_c": "Query the database and check the numbers",
            "option_d": "Write a script to reproduce and monitor it",
            "weights": {
                "Frontend Developer": {"a": 3, "b": 1, "c": 0, "d": 0},
                "Full-Stack Developer": {"a": 1, "b": 3, "c": 1, "d": 1},
                "Data Analyst": {"a": 0, "b": 0, "c": 3, "d": 1},
                "Backend Developer": {"a": 0, "b": 3, "c": 1, "d": 1},
                "DevOps Engineer": {"a": 0, "b": 1, "c": 0, "d": 3},
                "ML Engineer": {"a": 0, "b": 1, "c": 2, "d": 2},
            },
        },
        {
            "scenario": "Pick the project that you'd brag about most.",
            "option_a": "A buttery-smooth animated product site",
            "option_b": "A REST API serving millions of requests",
            "option_c": "A dashboard revealing hidden business insights",
            "option_d": "A model that predicts user churn accurately",
            "weights": {
                "Frontend Developer": {"a": 3, "b": 0, "c": 1, "d": 0},
                "Full-Stack Developer": {"a": 2, "b": 2, "c": 1, "d": 0},
                "Data Analyst": {"a": 0, "b": 0, "c": 3, "d": 1},
                "Backend Developer": {"a": 0, "b": 3, "c": 1, "d": 0},
                "DevOps Engineer": {"a": 0, "b": 2, "c": 0, "d": 1},
                "ML Engineer": {"a": 0, "b": 1, "c": 1, "d": 3},
            },
        },
        {
            "scenario": "In a team standup, you naturally talk about…",
            "option_a": "Components, accessibility, and UX polish",
            "option_b": "Endpoints, schemas, and performance",
            "option_c": "Metrics, cohorts, and experiment results",
            "option_d": "Pipelines, uptime, and release cadence",
            "weights": {
                "Frontend Developer": {"a": 3, "b": 0, "c": 0, "d": 0},
                "Full-Stack Developer": {"a": 2, "b": 2, "c": 0, "d": 1},
                "Data Analyst": {"a": 0, "b": 0, "c": 3, "d": 0},
                "Backend Developer": {"a": 0, "b": 3, "c": 0, "d": 1},
                "DevOps Engineer": {"a": 0, "b": 1, "c": 0, "d": 3},
                "ML Engineer": {"a": 0, "b": 1, "c": 2, "d": 1},
            },
        },
        {
            "scenario": "Learning time! What do you open first?",
            "option_a": "CSS Grid tricks and design systems",
            "option_b": "Python / Node backend patterns",
            "option_c": "SQL window functions & visualization",
            "option_d": "Docker, CI/CD, or model training notebooks",
            "weights": {
                "Frontend Developer": {"a": 3, "b": 0, "c": 0, "d": 0},
                "Full-Stack Developer": {"a": 1, "b": 3, "c": 1, "d": 0},
                "Data Analyst": {"a": 0, "b": 0, "c": 3, "d": 0},
                "Backend Developer": {"a": 0, "b": 3, "c": 1, "d": 0},
                "DevOps Engineer": {"a": 0, "b": 1, "c": 0, "d": 3},
                "ML Engineer": {"a": 0, "b": 1, "c": 1, "d": 3},
            },
        },
        {
            "scenario": "A PM asks: 'Can we ship this smarter?' You propose…",
            "option_a": "A cleaner interaction that feels delightful",
            "option_b": "Caching + better API contracts",
            "option_c": "An A/B test with clear success metrics",
            "option_d": "An automated pipeline so it never breaks again",
            "weights": {
                "Frontend Developer": {"a": 3, "b": 1, "c": 0, "d": 0},
                "Full-Stack Developer": {"a": 1, "b": 3, "c": 1, "d": 1},
                "Data Analyst": {"a": 0, "b": 0, "c": 3, "d": 0},
                "Backend Developer": {"a": 0, "b": 3, "c": 0, "d": 1},
                "DevOps Engineer": {"a": 0, "b": 1, "c": 0, "d": 3},
                "ML Engineer": {"a": 0, "b": 1, "c": 2, "d": 1},
            },
        },
        {
            "scenario": "Your ideal Friday afternoon looks like…",
            "option_a": "Pixel-perfect polish on a feature",
            "option_b": "Refactoring a service for clarity",
            "option_c": "Building a chart that tells a story",
            "option_d": "Tuning a model or infra automation",
            "weights": {
                "Frontend Developer": {"a": 3, "b": 0, "c": 1, "d": 0},
                "Full-Stack Developer": {"a": 1, "b": 2, "c": 1, "d": 1},
                "Data Analyst": {"a": 0, "b": 0, "c": 3, "d": 0},
                "Backend Developer": {"a": 0, "b": 3, "c": 0, "d": 1},
                "DevOps Engineer": {"a": 0, "b": 1, "c": 0, "d": 3},
                "ML Engineer": {"a": 0, "b": 1, "c": 1, "d": 3},
            },
        },
        {
            "scenario": "When reading docs, you prefer…",
            "option_a": "MDN, CSS tricks, component APIs",
            "option_b": "Framework server guides & DB docs",
            "option_c": "Pandas / SQL / BI tool manuals",
            "option_d": "Cloud, K8s, or ML library docs",
            "weights": {
                "Frontend Developer": {"a": 3, "b": 0, "c": 0, "d": 0},
                "Full-Stack Developer": {"a": 1, "b": 3, "c": 0, "d": 0},
                "Data Analyst": {"a": 0, "b": 0, "c": 3, "d": 0},
                "Backend Developer": {"a": 0, "b": 3, "c": 1, "d": 0},
                "DevOps Engineer": {"a": 0, "b": 1, "c": 0, "d": 3},
                "ML Engineer": {"a": 0, "b": 0, "c": 1, "d": 3},
            },
        },
    ]

    for q in questions:
        cur.execute(
            """
            INSERT INTO quiz_questions
            (scenario, option_a, option_b, option_c, option_d, weights)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                q["scenario"],
                q["option_a"],
                q["option_b"],
                q["option_c"],
                q["option_d"],
                json.dumps(q["weights"]),
            ),
        )


def seed_badges(cur):
    badges = [
        ("First Spark", "Complete your first challenge", "⚡", "challenges", 1),
        ("Code Cadet", "Complete 5 challenges", "🎖️", "challenges", 5),
        ("Skill Striker", "Complete 10 challenges", "🔥", "challenges", 10),
        ("Century Club", "Earn 100 XP", "💯", "xp", 100),
        ("Rising Star", "Earn 500 XP", "⭐", "xp", 500),
        ("Legend Forge", "Earn 1000 XP", "👑", "xp", 1000),
        ("Streak Starter", "Maintain a 3-day streak", "🌟", "streak", 3),
        ("On Fire", "Maintain a 7-day streak", "🌋", "streak", 7),
        ("Pathfinder", "Complete the career discovery quiz", "🧭", "quiz", 1),
        ("Python Novice", "Score 50+ in Python", "🐍", "skill_Python", 50),
        ("SQL Scout", "Score 50+ in SQL", "🗃️", "skill_SQL", 50),
        ("JS Juggler", "Score 50+ in JavaScript", "💛", "skill_JavaScript", 50),
        ("Style Sage", "Score 50+ in HTML/CSS", "🎨", "skill_HTML/CSS", 50),
    ]
    for name, desc, icon, req_type, req_val in badges:
        cur.execute(
            "INSERT INTO badges (name, description, icon, requirement_type, requirement_value) VALUES (?, ?, ?, ?, ?)",
            (name, desc, icon, req_type, req_val),
        )


def seed_careers(cur):
    careers = [
        {
            "name": "Frontend Developer",
            "slug": "frontend-developer",
            "description": "Craft beautiful, responsive interfaces people love to use.",
            "skills": json.dumps(["HTML/CSS", "JavaScript", "Python"]),
            "roadmap": json.dumps(
                [
                    {"title": "HTML Semantics & Accessibility", "skill": "HTML/CSS", "xp": 100},
                    {"title": "CSS Layout Masters (Flex & Grid)", "skill": "HTML/CSS", "xp": 150},
                    {"title": "JavaScript Fundamentals", "skill": "JavaScript", "xp": 200},
                    {"title": "DOM & Async Patterns", "skill": "JavaScript", "xp": 250},
                    {"title": "Build a Portfolio UI", "skill": "HTML/CSS", "xp": 300},
                    {"title": "Ship Interactive Features", "skill": "JavaScript", "xp": 350},
                ]
            ),
            "color": "#ff2d95",
            "icon": "✨",
        },
        {
            "name": "Backend Developer",
            "slug": "backend-developer",
            "description": "Design APIs, databases, and services that power products.",
            "skills": json.dumps(["Python", "SQL", "JavaScript"]),
            "roadmap": json.dumps(
                [
                    {"title": "Python Core & Data Structures", "skill": "Python", "xp": 100},
                    {"title": "SQL Queries & Joins", "skill": "SQL", "xp": 150},
                    {"title": "Build REST APIs with Flask", "skill": "Python", "xp": 200},
                    {"title": "Auth, Sessions & Security", "skill": "Python", "xp": 250},
                    {"title": "Database Design & Indexing", "skill": "SQL", "xp": 300},
                    {"title": "Deploy a Production API", "skill": "Python", "xp": 350},
                ]
            ),
            "color": "#ff8c42",
            "icon": "⚙️",
        },
        {
            "name": "Full-Stack Developer",
            "slug": "full-stack-developer",
            "description": "Own the whole stack — from pixels to payloads.",
            "skills": json.dumps(["HTML/CSS", "JavaScript", "Python", "SQL"]),
            "roadmap": json.dumps(
                [
                    {"title": "Frontend Foundations", "skill": "HTML/CSS", "xp": 100},
                    {"title": "JavaScript Interactivity", "skill": "JavaScript", "xp": 150},
                    {"title": "Python Backend Basics", "skill": "Python", "xp": 200},
                    {"title": "SQL & Data Modeling", "skill": "SQL", "xp": 250},
                    {"title": "Connect Frontend to API", "skill": "JavaScript", "xp": 300},
                    {"title": "Ship an End-to-End App", "skill": "Python", "xp": 400},
                ]
            ),
            "color": "#a855f7",
            "icon": "🚀",
        },
        {
            "name": "Data Analyst",
            "slug": "data-analyst",
            "description": "Turn raw data into decisions with SQL and storytelling.",
            "skills": json.dumps(["SQL", "Python", "HTML/CSS"]),
            "roadmap": json.dumps(
                [
                    {"title": "SQL SELECT & Filters", "skill": "SQL", "xp": 100},
                    {"title": "Aggregations & GROUP BY", "skill": "SQL", "xp": 150},
                    {"title": "Python for Data Wrangling", "skill": "Python", "xp": 200},
                    {"title": "Joins & Subqueries", "skill": "SQL", "xp": 250},
                    {"title": "Visualize Insights", "skill": "HTML/CSS", "xp": 300},
                    {"title": "Build an Analytics Dashboard", "skill": "Python", "xp": 350},
                ]
            ),
            "color": "#ff3b5c",
            "icon": "📊",
        },
        {
            "name": "DevOps Engineer",
            "slug": "devops-engineer",
            "description": "Automate delivery, reliability, and infrastructure.",
            "skills": json.dumps(["Python", "SQL", "JavaScript"]),
            "roadmap": json.dumps(
                [
                    {"title": "Scripting with Python", "skill": "Python", "xp": 100},
                    {"title": "Version Control Workflows", "skill": "JavaScript", "xp": 120},
                    {"title": "CI Pipelines Basics", "skill": "Python", "xp": 200},
                    {"title": "Monitoring & Logs", "skill": "SQL", "xp": 220},
                    {"title": "Infra as Code Mindset", "skill": "Python", "xp": 300},
                    {"title": "Ship Reliable Releases", "skill": "Python", "xp": 350},
                ]
            ),
            "color": "#ff6b35",
            "icon": "🛠️",
        },
        {
            "name": "ML Engineer",
            "slug": "ml-engineer",
            "description": "Build models that learn — and ship them into products.",
            "skills": json.dumps(["Python", "SQL", "JavaScript"]),
            "roadmap": json.dumps(
                [
                    {"title": "Python for ML Foundations", "skill": "Python", "xp": 120},
                    {"title": "Data Prep with SQL", "skill": "SQL", "xp": 150},
                    {"title": "Feature Engineering", "skill": "Python", "xp": 220},
                    {"title": "Train & Evaluate Models", "skill": "Python", "xp": 280},
                    {"title": "Serve Predictions via API", "skill": "JavaScript", "xp": 320},
                    {"title": "Monitor Model Drift", "skill": "SQL", "xp": 380},
                ]
            ),
            "color": "#7c3aed",
            "icon": "🧠",
        },
    ]

    for c in careers:
        cur.execute(
            """
            INSERT INTO careers (name, slug, description, skills, roadmap, color, icon)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                c["name"],
                c["slug"],
                c["description"],
                c["skills"],
                c["roadmap"],
                c["color"],
                c["icon"],
            ),
        )
