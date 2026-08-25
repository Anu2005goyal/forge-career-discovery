document.addEventListener("DOMContentLoaded", () => {
  const questions = window.QUIZ_QUESTIONS || [];
  const intro = document.getElementById("quizIntro");
  const board = document.getElementById("quizBoard");
  const result = document.getElementById("quizResult");
  const startBtn = document.getElementById("startQuiz");
  const scenarioEl = document.getElementById("quizScenario");
  const optionsEl = document.getElementById("quizOptions");
  const countEl = document.getElementById("quizCount");
  const barEl = document.getElementById("quizBar");

  let index = 0;
  const answers = {};

  startBtn?.addEventListener("click", () => {
    intro.classList.add("hidden");
    board.classList.remove("hidden");
    render();
  });

  function render() {
    const q = questions[index];
    if (!q) return;
    scenarioEl.textContent = q.scenario;
    countEl.textContent = `${index + 1} / ${questions.length}`;
    barEl.style.width = `${((index + 1) / questions.length) * 100}%`;
    optionsEl.innerHTML = "";

    Object.entries(q.options).forEach(([key, label]) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "quiz-opt";
      btn.innerHTML = `<strong>${key.toUpperCase()}.</strong> ${label}`;
      btn.addEventListener("click", () => choose(q.id, key));
      optionsEl.appendChild(btn);
    });
  }

  async function choose(id, key) {
    answers[id] = key;
    if (index < questions.length - 1) {
      index += 1;
      render();
      return;
    }

    board.classList.add("hidden");
    result.classList.remove("hidden");
    result.querySelector("#resultName").textContent = "Calculating fit…";

    try {
      const res = await fetch("/api/quiz/submit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ answers }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Submit failed");

      const career = data.career || {};
      document.getElementById("resultIcon").textContent = career.icon || "🧭";
      document.getElementById("resultName").textContent = data.recommended;
      document.getElementById("resultDesc").textContent =
        career.description || "Your personalized path is ready.";

      const skillsWrap = document.getElementById("resultSkills");
      skillsWrap.innerHTML = "";
      (career.skills || []).forEach((s) => {
        const span = document.createElement("span");
        span.className = "chip chip-purple";
        span.textContent = s;
        skillsWrap.appendChild(span);
      });

      const list = document.getElementById("scoreList");
      list.innerHTML = "";
      data.scores.forEach(([name, score], i) => {
        const li = document.createElement("li");
        li.innerHTML = `<span>${i === 0 ? "🏆 " : ""}${name}</span><strong class="txt-orange">${score}</strong>`;
        list.appendChild(li);
      });

      const road = document.getElementById("resultRoadmap");
      if (career.slug) {
        road.href = `/roadmap?career=${encodeURIComponent(career.slug)}`;
      }
    } catch (err) {
      document.getElementById("resultName").textContent = "Something went wrong";
      document.getElementById("resultDesc").textContent = String(err.message || err);
    }
  }
});
