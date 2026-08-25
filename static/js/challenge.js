document.addEventListener("DOMContentLoaded", () => {
  const challengeId = window.CHALLENGE_ID;
  const type = window.CHALLENGE_TYPE;
  const resultBox = document.getElementById("resultBox");

  if (type === "code") {
    document.getElementById("submitCode")?.addEventListener("click", async () => {
      const code = document.getElementById("codeEditor").value;
      await submit({ code });
    });
  } else {
    let selected = null;
    const submitBtn = document.getElementById("submitMcq");
    document.querySelectorAll(".mcq-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".mcq-btn").forEach((b) => b.classList.remove("selected"));
        btn.classList.add("selected");
        selected = btn.dataset.answer;
        submitBtn.disabled = false;
      });
    });
    submitBtn?.addEventListener("click", async () => {
      if (!selected) return;
      await submit({ answer: selected });
    });
  }

  async function submit(payload) {
    resultBox.classList.remove("hidden", "pass", "fail");
    resultBox.innerHTML = "<p>Checking…</p>";

    try {
      const res = await fetch(`/api/challenges/${challengeId}/submit`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Submit failed");

      resultBox.classList.add(data.passed ? "pass" : "fail");
      let html = data.passed
        ? `<h3>Cleared! +${data.xp_gained} XP</h3>`
        : `<h3>Not quite — try again</h3>`;

      if (data.new_badges && data.new_badges.length) {
        html += `<p>New badges: ${data.new_badges.join(", ")}</p>`;
      }

      if (data.details && data.details.length) {
        html += "<pre>";
        data.details.forEach((d) => {
          if (d.error) {
            html += `Case ${d.case || "?"}: ERROR — ${d.error}\n`;
          } else if (d.pass) {
            html += `Case ${d.case || "✓"}: PASS\n`;
          } else {
            html += `Case ${d.case || "✗"}: FAIL\n  input: ${JSON.stringify(d.input)}\n  expected: ${JSON.stringify(d.expected)}\n  got: ${JSON.stringify(d.got)}\n`;
          }
        });
        html += "</pre>";
      }

      if (data.passed) {
        html += `<p><a class="btn btn-sm btn-primary" href="/challenges">More Challenges</a>
                 <a class="btn btn-sm btn-ghost" href="/dashboard">Dashboard</a></p>`;
      }

      resultBox.innerHTML = html;
    } catch (err) {
      resultBox.classList.add("fail");
      resultBox.innerHTML = `<h3>Error</h3><p>${err.message || err}</p>`;
    }
  }
});
