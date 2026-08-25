import json
import re
from datetime import date, datetime, timedelta
from functools import wraps

from flask import (
    Flask,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from database import get_db, init_db
from seed_data import seed_all

app = Flask(__name__)
app.secret_key = "skillforge-dev-secret-change-in-production"

SKILLS = ["Python", "SQL", "JavaScript", "HTML/CSS"]
XP_PER_LEVEL = 200


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Log in to continue your forge journey.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)

    return decorated


def get_current_user():
    if "user_id" not in session:
        return None
    conn = get_db()
    user = conn.execute(
        "SELECT * FROM users WHERE id = ?", (session["user_id"],)
    ).fetchone()
    conn.close()
    return user


def xp_to_level(xp):
    return max(1, (xp // XP_PER_LEVEL) + 1)


def level_progress(xp):
    into = xp % XP_PER_LEVEL
    return int((into / XP_PER_LEVEL) * 100), into, XP_PER_LEVEL


def update_streak(user_id):
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    today = date.today()
    last = user["last_active"]
    streak = user["streak"] or 0

    if last:
        last_date = datetime.strptime(last, "%Y-%m-%d").date() if isinstance(last, str) else last
        if last_date == today:
            conn.close()
            return streak
        if last_date == today - timedelta(days=1):
            streak += 1
        else:
            streak = 1
    else:
        streak = 1

    conn.execute(
        "UPDATE users SET streak = ?, last_active = ? WHERE id = ?",
        (streak, today.isoformat(), user_id),
    )
    conn.commit()
    conn.close()
    return streak


def award_xp(user_id, amount):
    conn = get_db()
    user = conn.execute("SELECT xp FROM users WHERE id = ?", (user_id,)).fetchone()
    new_xp = (user["xp"] or 0) + amount
    new_level = xp_to_level(new_xp)
    conn.execute(
        "UPDATE users SET xp = ?, level = ? WHERE id = ?",
        (new_xp, new_level, user_id),
    )
    conn.commit()
    conn.close()
    check_and_award_badges(user_id)
    return new_xp, new_level


def bump_skill(user_id, skill_name, points):
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM skills WHERE user_id = ? AND skill_name = ?",
        (user_id, skill_name),
    ).fetchone()
    if row:
        conn.execute(
            """
            UPDATE skills
            SET score = MIN(100, score + ?),
                challenges_completed = challenges_completed + 1
            WHERE id = ?
            """,
            (points, row["id"]),
        )
    else:
        conn.execute(
            """
            INSERT INTO skills (user_id, skill_name, score, challenges_completed)
            VALUES (?, ?, ?, 1)
            """,
            (user_id, skill_name, min(100, points)),
        )
    conn.commit()
    conn.close()


def ensure_skills(user_id):
    conn = get_db()
    for skill in SKILLS:
        exists = conn.execute(
            "SELECT id FROM skills WHERE user_id = ? AND skill_name = ?",
            (user_id, skill),
        ).fetchone()
        if not exists:
            conn.execute(
                "INSERT INTO skills (user_id, skill_name, score, challenges_completed) VALUES (?, ?, 0, 0)",
                (user_id, skill),
            )
    conn.commit()
    conn.close()


def check_and_award_badges(user_id):
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    badges = conn.execute("SELECT * FROM badges").fetchall()
    completed = conn.execute(
        "SELECT COUNT(*) AS c FROM challenge_attempts WHERE user_id = ? AND completed = 1",
        (user_id,),
    ).fetchone()["c"]
    quiz_done = conn.execute(
        "SELECT COUNT(*) AS c FROM quiz_results WHERE user_id = ?", (user_id,)
    ).fetchone()["c"]
    skills = {
        r["skill_name"]: r["score"]
        for r in conn.execute(
            "SELECT skill_name, score FROM skills WHERE user_id = ?", (user_id,)
        ).fetchall()
    }

    newly = []
    for b in badges:
        already = conn.execute(
            "SELECT id FROM user_badges WHERE user_id = ? AND badge_id = ?",
            (user_id, b["id"]),
        ).fetchone()
        if already:
            continue

        earned = False
        rt, rv = b["requirement_type"], b["requirement_value"]
        if rt == "challenges" and completed >= rv:
            earned = True
        elif rt == "xp" and (user["xp"] or 0) >= rv:
            earned = True
        elif rt == "streak" and (user["streak"] or 0) >= rv:
            earned = True
        elif rt == "quiz" and quiz_done >= rv:
            earned = True
        elif rt.startswith("skill_"):
            skill = rt.replace("skill_", "")
            if skills.get(skill, 0) >= rv:
                earned = True

        if earned:
            conn.execute(
                "INSERT INTO user_badges (user_id, badge_id) VALUES (?, ?)",
                (user_id, b["id"]),
            )
            newly.append(b["name"])

    conn.commit()
    conn.close()
    return newly


def get_recommendations(user_id):
    conn = get_db()
    skills = conn.execute(
        "SELECT * FROM skills WHERE user_id = ? ORDER BY score ASC", (user_id,)
    ).fetchall()
    conn.close()
    if not skills:
        return [
            {
                "skill": "Python",
                "message": "Start with Python basics to build momentum.",
                "action": "challenges",
            }
        ]

    recs = []
    weakest = skills[0]
    recs.append(
        {
            "skill": weakest["skill_name"],
            "message": f"Your {weakest['skill_name']} score is {weakest['score']}/100 — train this next.",
            "action": "challenges",
        }
    )
    for s in skills:
        if s["score"] < 40:
            recs.append(
                {
                    "skill": s["skill_name"],
                    "message": f"Boost {s['skill_name']} with an Easy challenge today.",
                    "action": "challenges",
                }
            )
    # de-dupe by skill
    seen = set()
    unique = []
    for r in recs:
        if r["skill"] not in seen:
            seen.add(r["skill"])
            unique.append(r)
    return unique[:4]


def run_python_tests(code, test_cases):
    """Safely run user Python against simple test cases (restricted builtins)."""
    results = []
    safe_builtins = {
        "abs": abs,
        "all": all,
        "any": any,
        "bool": bool,
        "dict": dict,
        "enumerate": enumerate,
        "float": float,
        "int": int,
        "len": len,
        "list": list,
        "max": max,
        "min": min,
        "range": range,
        "reversed": reversed,
        "round": round,
        "set": set,
        "sorted": sorted,
        "str": str,
        "sum": sum,
        "tuple": tuple,
        "zip": zip,
        "True": True,
        "False": False,
        "None": None,
    }

    # Extract function name
    match = re.search(r"def\s+(\w+)\s*\(", code)
    if not match:
        return False, [{"pass": False, "error": "Define a function to submit."}]

    fn_name = match.group(1)
    try:
        local_ns = {}
        exec(code, {"__builtins__": safe_builtins}, local_ns)
        fn = local_ns.get(fn_name)
        if not callable(fn):
            return False, [{"pass": False, "error": f"Function `{fn_name}` not found."}]
    except Exception as e:
        return False, [{"pass": False, "error": f"Compile error: {e}"}]

    all_pass = True
    for i, tc in enumerate(test_cases):
        try:
            args = tc["input"]
            expected = tc["expected"]
            got = fn(*args)
            ok = got == expected
            if not ok:
                all_pass = False
            results.append(
                {
                    "pass": ok,
                    "input": args,
                    "expected": expected,
                    "got": got,
                    "case": i + 1,
                }
            )
        except Exception as e:
            all_pass = False
            results.append({"pass": False, "error": str(e), "case": i + 1})

    return all_pass, results


@app.context_processor
def inject_globals():
    user = get_current_user()
    progress = None
    if user:
        pct, into, total = level_progress(user["xp"] or 0)
        progress = {"pct": pct, "into": into, "total": total}
    return {"current_user": user, "level_progress": progress, "SKILLS": SKILLS}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not username or not email or not password:
            flash("All fields are required.", "error")
            return render_template("register.html")

        if len(password) < 6:
            flash("Password must be at least 6 characters.", "error")
            return render_template("register.html")

        conn = get_db()
        try:
            cur = conn.execute(
                "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                (username, email, generate_password_hash(password)),
            )
            user_id = cur.lastrowid
            conn.commit()
        except Exception:
            conn.close()
            flash("Username or email already taken.", "error")
            return render_template("register.html")
        conn.close()

        ensure_skills(user_id)
        session["user_id"] = user_id
        flash(f"Welcome to SkillForge, {username}!", "success")
        return redirect(url_for("dashboard"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        identity = request.form.get("identity", "").strip()
        password = request.form.get("password", "")
        conn = get_db()
        user = conn.execute(
            "SELECT * FROM users WHERE username = ? OR email = ?",
            (identity, identity.lower()),
        ).fetchone()
        conn.close()

        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            update_streak(user["id"])
            flash(f"Back in the forge, {user['username']}!", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid credentials.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out. See you soon.", "success")
    return redirect(url_for("index"))


@app.route("/dashboard")
@login_required
def dashboard():
    user = get_current_user()
    ensure_skills(user["id"])
    update_streak(user["id"])
    user = get_current_user()

    conn = get_db()
    skills = conn.execute(
        "SELECT * FROM skills WHERE user_id = ? ORDER BY skill_name", (user["id"],)
    ).fetchall()
    badges = conn.execute(
        """
        SELECT b.* FROM badges b
        JOIN user_badges ub ON ub.badge_id = b.id
        WHERE ub.user_id = ?
        ORDER BY ub.earned_at DESC
        """,
        (user["id"],),
    ).fetchall()
    recent = conn.execute(
        """
        SELECT c.title, c.skill, c.difficulty, a.score, a.attempted_at, a.completed
        FROM challenge_attempts a
        JOIN challenges c ON c.id = a.challenge_id
        WHERE a.user_id = ?
        ORDER BY a.attempted_at DESC
        LIMIT 6
        """,
        (user["id"],),
    ).fetchall()
    completed_count = conn.execute(
        "SELECT COUNT(*) AS c FROM challenge_attempts WHERE user_id = ? AND completed = 1",
        (user["id"],),
    ).fetchone()["c"]
    career = None
    if user["career_path"]:
        career = conn.execute(
            "SELECT * FROM careers WHERE name = ?", (user["career_path"],)
        ).fetchone()
    conn.close()

    pct, into, total = level_progress(user["xp"] or 0)
    recs = get_recommendations(user["id"])
    skill_chart = {
        "labels": [s["skill_name"] for s in skills],
        "scores": [s["score"] for s in skills],
    }

    return render_template(
        "dashboard.html",
        skills=skills,
        badges=badges,
        recent=recent,
        completed_count=completed_count,
        career=career,
        xp_pct=pct,
        xp_into=into,
        xp_total=total,
        recommendations=recs,
        skill_chart=skill_chart,
    )


@app.route("/quiz")
@login_required
def quiz():
    conn = get_db()
    questions = conn.execute("SELECT * FROM quiz_questions ORDER BY id").fetchall()
    conn.close()
    payload = [
        {
            "id": q["id"],
            "scenario": q["scenario"],
            "options": {
                "a": q["option_a"],
                "b": q["option_b"],
                "c": q["option_c"],
                "d": q["option_d"],
            },
        }
        for q in questions
    ]
    return render_template("quiz.html", questions=payload)


@app.route("/api/quiz/submit", methods=["POST"])
@login_required
def quiz_submit():
    data = request.get_json() or {}
    answers = data.get("answers", {})
    if not answers:
        return jsonify({"error": "No answers"}), 400

    conn = get_db()
    questions = conn.execute("SELECT * FROM quiz_questions").fetchall()
    scores = {}

    for q in questions:
        choice = answers.get(str(q["id"])) or answers.get(q["id"])
        if not choice:
            continue
        weights = json.loads(q["weights"])
        for career, opts in weights.items():
            scores[career] = scores.get(career, 0) + opts.get(choice, 0)

    if not scores:
        conn.close()
        return jsonify({"error": "Incomplete quiz"}), 400

    recommended = max(scores, key=scores.get)
    conn.execute(
        "INSERT INTO quiz_results (user_id, answers, recommended_career, scores) VALUES (?, ?, ?, ?)",
        (
            session["user_id"],
            json.dumps(answers),
            recommended,
            json.dumps(scores),
        ),
    )
    conn.execute(
        "UPDATE users SET career_path = ? WHERE id = ?",
        (recommended, session["user_id"]),
    )
    conn.commit()

    career = conn.execute(
        "SELECT * FROM careers WHERE name = ?", (recommended,)
    ).fetchone()
    conn.close()

    award_xp(session["user_id"], 75)
    check_and_award_badges(session["user_id"])

    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return jsonify(
        {
            "recommended": recommended,
            "scores": ranked,
            "career": {
                "name": career["name"],
                "slug": career["slug"],
                "description": career["description"],
                "color": career["color"],
                "icon": career["icon"],
                "skills": json.loads(career["skills"]),
            }
            if career
            else None,
        }
    )


@app.route("/challenges")
@login_required
def challenges():
    skill = request.args.get("skill", "all")
    difficulty = request.args.get("difficulty", "all")
    q = request.args.get("q", "").strip()
    page = max(1, int(request.args.get("page", 1) or 1))
    per_page = 24

    conn = get_db()
    query = "SELECT * FROM challenges WHERE 1=1"
    count_query = "SELECT COUNT(*) AS c FROM challenges WHERE 1=1"
    params = []
    if skill != "all":
        query += " AND skill = ?"
        count_query += " AND skill = ?"
        params.append(skill)
    if difficulty != "all":
        query += " AND difficulty = ?"
        count_query += " AND difficulty = ?"
        params.append(difficulty)
    if q:
        query += " AND (title LIKE ? OR description LIKE ?)"
        count_query += " AND (title LIKE ? OR description LIKE ?)"
        like = f"%{q}%"
        params.extend([like, like])

    total = conn.execute(count_query, params).fetchone()["c"]
    total_pages = max(1, (total + per_page - 1) // per_page)
    page = min(page, total_pages)
    offset = (page - 1) * per_page

    query += (
        " ORDER BY CASE difficulty WHEN 'Easy' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END, id"
        " LIMIT ? OFFSET ?"
    )
    rows = conn.execute(query, params + [per_page, offset]).fetchall()

    completed_ids = {
        r["challenge_id"]
        for r in conn.execute(
            "SELECT challenge_id FROM challenge_attempts WHERE user_id = ? AND completed = 1",
            (session["user_id"],),
        ).fetchall()
    }
    conn.close()
    return render_template(
        "challenges.html",
        challenges=rows,
        completed_ids=completed_ids,
        filter_skill=skill,
        filter_difficulty=difficulty,
        search_q=q,
        page=page,
        total_pages=total_pages,
        total=total,
    )


@app.route("/challenges/<int:challenge_id>")
@login_required
def challenge_play(challenge_id):
    conn = get_db()
    challenge = conn.execute(
        "SELECT * FROM challenges WHERE id = ?", (challenge_id,)
    ).fetchone()
    conn.close()
    if not challenge:
        flash("Challenge not found.", "error")
        return redirect(url_for("challenges"))

    options = json.loads(challenge["options"]) if challenge["options"] else []
    return render_template(
        "challenge_play.html",
        challenge=challenge,
        options=options,
    )


@app.route("/api/challenges/<int:challenge_id>/submit", methods=["POST"])
@login_required
def challenge_submit(challenge_id):
    data = request.get_json() or {}
    conn = get_db()
    challenge = conn.execute(
        "SELECT * FROM challenges WHERE id = ?", (challenge_id,)
    ).fetchone()
    if not challenge:
        conn.close()
        return jsonify({"error": "Not found"}), 404

    user_id = session["user_id"]
    passed = False
    details = []

    if challenge["challenge_type"] == "code":
        code = data.get("code", "")
        tests = json.loads(challenge["test_cases"] or "[]")
        passed, details = run_python_tests(code, tests)
    else:
        answer = (data.get("answer") or "").strip()
        passed = answer == (challenge["correct_answer"] or "").strip()
        details = [{"pass": passed, "expected": challenge["correct_answer"], "got": answer}]

    score = 100 if passed else 0
    conn.execute(
        """
        INSERT INTO challenge_attempts (user_id, challenge_id, completed, score)
        VALUES (?, ?, ?, ?)
        """,
        (user_id, challenge_id, 1 if passed else 0, score),
    )
    conn.commit()
    conn.close()

    xp_gained = 0
    new_badges = []
    if passed:
        # Only award full XP once per challenge
        conn = get_db()
        prior = conn.execute(
            """
            SELECT COUNT(*) AS c FROM challenge_attempts
            WHERE user_id = ? AND challenge_id = ? AND completed = 1
            """,
            (user_id, challenge_id),
        ).fetchone()["c"]
        conn.close()

        # prior includes this attempt; first completion when c == 1
        if prior == 1:
            xp_gained = challenge["xp_reward"]
            award_xp(user_id, xp_gained)
            skill_points = {"Easy": 12, "Medium": 18, "Hard": 25}.get(
                challenge["difficulty"], 12
            )
            bump_skill(user_id, challenge["skill"], skill_points)
            update_streak(user_id)
            new_badges = check_and_award_badges(user_id)
        else:
            xp_gained = 10
            award_xp(user_id, xp_gained)

    return jsonify(
        {
            "passed": passed,
            "details": details,
            "xp_gained": xp_gained,
            "new_badges": new_badges,
        }
    )


@app.route("/roadmap")
@login_required
def roadmap():
    user = get_current_user()
    conn = get_db()
    careers = conn.execute("SELECT * FROM careers ORDER BY name").fetchall()

    selected_slug = request.args.get("career")
    career = None
    if selected_slug:
        career = conn.execute(
            "SELECT * FROM careers WHERE slug = ?", (selected_slug,)
        ).fetchone()
    elif user["career_path"]:
        career = conn.execute(
            "SELECT * FROM careers WHERE name = ?", (user["career_path"],)
        ).fetchone()
    if not career and careers:
        career = careers[0]

    steps = []
    progress_map = {}
    if career:
        steps = json.loads(career["roadmap"])
        rows = conn.execute(
            """
            SELECT step_index, completed FROM roadmap_progress
            WHERE user_id = ? AND career_slug = ?
            """,
            (user["id"], career["slug"]),
        ).fetchall()
        progress_map = {r["step_index"]: r["completed"] for r in rows}

    skills = {
        r["skill_name"]: r["score"]
        for r in conn.execute(
            "SELECT skill_name, score FROM skills WHERE user_id = ?", (user["id"],)
        ).fetchall()
    }
    conn.close()

    career_skills = json.loads(career["skills"]) if career else []

    return render_template(
        "roadmap.html",
        careers=careers,
        career=career,
        steps=steps,
        progress_map=progress_map,
        skills=skills,
        career_skills=career_skills,
    )


@app.route("/api/roadmap/toggle", methods=["POST"])
@login_required
def roadmap_toggle():
    data = request.get_json() or {}
    slug = data.get("slug")
    step = int(data.get("step", 0))
    conn = get_db()
    row = conn.execute(
        """
        SELECT * FROM roadmap_progress
        WHERE user_id = ? AND career_slug = ? AND step_index = ?
        """,
        (session["user_id"], slug, step),
    ).fetchone()
    if row:
        new_val = 0 if row["completed"] else 1
        conn.execute(
            "UPDATE roadmap_progress SET completed = ? WHERE id = ?",
            (new_val, row["id"]),
        )
    else:
        new_val = 1
        conn.execute(
            """
            INSERT INTO roadmap_progress (user_id, career_slug, step_index, completed)
            VALUES (?, ?, ?, 1)
            """,
            (session["user_id"], slug, step),
        )
    conn.commit()
    conn.close()
    if new_val:
        award_xp(session["user_id"], 25)
    return jsonify({"completed": bool(new_val)})


@app.route("/profile")
@login_required
def profile():
    user = get_current_user()
    conn = get_db()
    skills = conn.execute(
        "SELECT * FROM skills WHERE user_id = ?", (user["id"],)
    ).fetchall()
    all_badges = conn.execute("SELECT * FROM badges ORDER BY id").fetchall()
    earned_ids = {
        r["badge_id"]
        for r in conn.execute(
            "SELECT badge_id FROM user_badges WHERE user_id = ?", (user["id"],)
        ).fetchall()
    }
    attempts = conn.execute(
        """
        SELECT COUNT(*) AS total,
               SUM(CASE WHEN completed = 1 THEN 1 ELSE 0 END) AS won
        FROM challenge_attempts WHERE user_id = ?
        """,
        (user["id"],),
    ).fetchone()
    quiz = conn.execute(
        """
        SELECT * FROM quiz_results WHERE user_id = ?
        ORDER BY completed_at DESC LIMIT 1
        """,
        (user["id"],),
    ).fetchone()
    conn.close()

    pct, into, total = level_progress(user["xp"] or 0)
    return render_template(
        "profile.html",
        skills=skills,
        all_badges=all_badges,
        earned_ids=earned_ids,
        attempts=attempts,
        quiz=quiz,
        xp_pct=pct,
        xp_into=into,
        xp_total=total,
    )


@app.route("/leaderboard")
@login_required
def leaderboard():
    conn = get_db()
    leaders = conn.execute(
        """
        SELECT username, xp, level, streak, career_path
        FROM users
        ORDER BY xp DESC, level DESC
        LIMIT 20
        """
    ).fetchall()
    conn.close()
    return render_template("leaderboard.html", leaders=leaders)


@app.route("/api/stats")
@login_required
def api_stats():
    user = get_current_user()
    conn = get_db()
    skills = conn.execute(
        "SELECT skill_name, score, challenges_completed FROM skills WHERE user_id = ?",
        (user["id"],),
    ).fetchall()
    history = conn.execute(
        """
        SELECT date(attempted_at) AS day, COUNT(*) AS attempts,
               SUM(CASE WHEN completed = 1 THEN 1 ELSE 0 END) AS wins
        FROM challenge_attempts
        WHERE user_id = ?
        GROUP BY date(attempted_at)
        ORDER BY day ASC
        LIMIT 14
        """,
        (user["id"],),
    ).fetchall()
    conn.close()
    return jsonify(
        {
            "skills": [dict(s) for s in skills],
            "history": [dict(h) for h in history],
            "xp": user["xp"],
            "level": user["level"],
            "streak": user["streak"],
        }
    )


def bootstrap():
    init_db()
    seed_all()


if __name__ == "__main__":
    bootstrap()
    app.run(debug=True, port=5000)
