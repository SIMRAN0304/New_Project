/** Recommendations page - Mistral AI Study Plan */
document.addEventListener("DOMContentLoaded", async () => {
  initSidebar();
  const user = await requireAuth();
  if (!user) return;
  renderAppShell(user.name);

  document.getElementById("generateBtn").addEventListener("click", generatePlan);
});

async function generatePlan() {
  const btn = document.getElementById("generateBtn");
  const output = document.getElementById("recommendationOutput");
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Mistral AI is thinking...';

  try {
    const data = await apiRequest("/api/recommend", { method: "POST", body: JSON.stringify({}) });

    const sourceClass = data.source === "mistral" ? "source-mistral" : "source-rules";
    const sourceLabel = data.source === "mistral" ? "Powered by Mistral AI" : "Rule-based fallback";

    let html = `
      <div class="d-flex align-items-center justify-content-between flex-wrap gap-2 mb-3">
        <h5 class="mb-0 fw-bold">${data.title}</h5>
        <span class="source-badge ${sourceClass}">${sourceLabel}</span>
      </div>`;

    if (data.ai_summary) {
      html += `
        <div class="ai-summary-card">
          <div class="ai-summary-label"><i class="bi bi-stars"></i> Mistral AI Coach</div>
          <p>${data.ai_summary}</p>
        </div>`;
    }

    if (data.messages && data.messages.length) {
      data.messages.forEach((msg) => {
        const alertType = data.revision_suggested ? "info" : "secondary";
        html += `<div class="alert alert-${alertType} py-2 mb-2 border-0" style="border-radius:10px">${msg}</div>`;
      });
    }

    const pct = Math.min(100, Math.round((data.today_study_hours / data.daily_goal_hours) * 100));
    html += `
      <div class="mb-4">
        <div class="d-flex justify-content-between small text-muted mb-1">
          <span>Today's progress</span>
          <span><strong>${data.today_study_hours}</strong> / ${data.daily_goal_hours} hrs</span>
        </div>
        <div class="progress-bar-custom">
          <div class="progress-bar-fill" style="width:${pct}%"></div>
        </div>
      </div>`;

    if (!data.study_plan || data.study_plan.length === 0) {
      html += `<div class="empty-state"><div class="empty-state-icon"><i class="bi bi-journal-x"></i></div><p>Add subjects, exams, and assignments to generate your AI study plan.</p></div>`;
    } else {
      html += `<div class="mb-4">`;
      data.study_plan.forEach((item) => {
        const examInfo = item.exam_days_away !== null && item.exam_days_away !== undefined
          ? `Exam in ${item.exam_days_away} days · ${item.difficulty}`
          : `${item.difficulty} · No upcoming exam`;
        const focusTip = item.focus ? `<div class="focus-tip"><i class="bi bi-lightbulb me-1"></i>${item.focus}</div>` : "";
        html += `
          <div class="plan-item">
            <div>
              <div class="subject-name">${item.subject}</div>
              <small class="text-muted">${examInfo}</small>
              ${focusTip}
            </div>
            <span class="hours-badge">${item.hours} hr${item.hours !== 1 ? "s" : ""}</span>
          </div>`;
      });
      html += `</div>`;

      html += `<h6 class="fw-bold mb-3"><i class="bi bi-sort-numeric-down me-2 text-primary"></i>Priority Ranking</h6><ul class="priority-list">`;
      data.priority.forEach((p) => {
        html += `
          <li>
            <span class="priority-rank">${p.rank}</span>
            <div>
              <strong>${p.subject}</strong>
              <small class="text-muted d-block">${p.reason}</small>
            </div>
          </li>`;
      });
      html += `</ul>`;
    }

    output.innerHTML = html;
    output.classList.remove("d-none");
    document.getElementById("recommendationPlaceholder")?.classList.add("d-none");
  } catch (err) {
    showAlert(err.message, "danger");
  } finally {
    btn.disabled = false;
    btn.innerHTML = '<i class="bi bi-stars me-2"></i>Generate with Mistral AI';
  }
}
