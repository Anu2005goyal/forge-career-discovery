document.addEventListener("DOMContentLoaded", () => {
  const list = document.getElementById("roadmapSteps");
  if (!list) return;

  const slug = list.dataset.slug;

  list.querySelectorAll(".road-step").forEach((step) => {
    const btn = step.querySelector(".step-check");
    btn?.addEventListener("click", async () => {
      const stepIndex = Number(step.dataset.step);
      try {
        const res = await fetch("/api/roadmap/toggle", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ slug, step: stepIndex }),
        });
        const data = await res.json();
        if (!res.ok) throw new Error("Toggle failed");

        step.classList.toggle("done", data.completed);
        btn.textContent = data.completed ? "✓" : String(stepIndex + 1);
      } catch (err) {
        console.error(err);
      }
    });
  });
});
