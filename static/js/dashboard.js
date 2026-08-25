document.addEventListener("DOMContentLoaded", async () => {
  const skillData = window.SKILL_CHART || { labels: [], scores: [] };
  const skillCtx = document.getElementById("skillChart");

  if (skillCtx && window.Chart) {
    new Chart(skillCtx, {
      type: "radar",
      data: {
        labels: skillData.labels,
        datasets: [
          {
            label: "Skill Score",
            data: skillData.scores,
            fill: true,
            backgroundColor: "rgba(255, 45, 149, 0.2)",
            borderColor: "#ff2d95",
            pointBackgroundColor: "#ff8c42",
            pointBorderColor: "#fff",
            pointHoverBackgroundColor: "#a855f7",
          },
        ],
      },
      options: {
        responsive: true,
        plugins: {
          legend: { display: false },
        },
        scales: {
          r: {
            suggestedMin: 0,
            suggestedMax: 100,
            angleLines: { color: "rgba(255,255,255,0.08)" },
            grid: { color: "rgba(168, 85, 247, 0.25)" },
            pointLabels: {
              color: "#c7d2fe",
              font: { family: "Outfit", size: 12 },
            },
            ticks: {
              display: false,
              backdropColor: "transparent",
            },
          },
        },
      },
    });
  }

  const progressCtx = document.getElementById("progressChart");
  if (progressCtx && window.Chart) {
    try {
      const res = await fetch("/api/stats");
      const data = await res.json();
      const labels = data.history.map((h) => h.day);
      const wins = data.history.map((h) => h.wins || 0);
      const attempts = data.history.map((h) => h.attempts || 0);

      new Chart(progressCtx, {
        type: "bar",
        data: {
          labels: labels.length ? labels : ["No data yet"],
          datasets: [
            {
              label: "Attempts",
              data: attempts.length ? attempts : [0],
              backgroundColor: "rgba(59, 130, 246, 0.55)",
              borderRadius: 8,
            },
            {
              label: "Clears",
              data: wins.length ? wins : [0],
              backgroundColor: "rgba(255, 140, 66, 0.75)",
              borderRadius: 8,
            },
          ],
        },
        options: {
          responsive: true,
          plugins: {
            legend: {
              labels: { color: "#9aa8c7", font: { family: "Outfit" } },
            },
          },
          scales: {
            x: {
              ticks: { color: "#9aa8c7" },
              grid: { color: "rgba(255,255,255,0.04)" },
            },
            y: {
              beginAtZero: true,
              ticks: { color: "#9aa8c7", stepSize: 1 },
              grid: { color: "rgba(255,255,255,0.04)" },
            },
          },
        },
      });
    } catch (err) {
      console.warn("Progress chart unavailable", err);
    }
  }
});
