/** Dashboard page logic */
document.addEventListener("DOMContentLoaded", async () => {
  initSidebar();
  const user = await requireAuth();
  if (!user) return;
  renderAppShell(user.name);

  const heroName = document.getElementById("heroUserName");
  if (heroName) heroName.textContent = user.name.split(" ")[0];

  try {
    const data = await apiRequest("/api/dashboard");
    document.getElementById("totalSubjects").textContent = data.total_subjects;
    document.getElementById("pendingAssignments").textContent = data.pending_assignments;
    document.getElementById("upcomingExams").textContent = data.upcoming_exams;
    document.getElementById("todayHours").textContent = data.today_study_hours;
    document.getElementById("dailyGoal").textContent = data.daily_goal_hours;

    const pct = Math.min(100, Math.round((data.today_study_hours / data.daily_goal_hours) * 100));
    const fill = document.getElementById("studyProgressFill");
    const pctLabel = document.getElementById("studyProgressPct");
    if (fill) fill.style.width = `${pct}%`;
    if (pctLabel) pctLabel.textContent = `${pct}%`;

    const priorityList = document.getElementById("prioritySubjectsList");
    if (data.priority_subjects.length === 0) {
      priorityList.innerHTML = '<li class="text-muted ps-2">Add subjects to see priorities</li>';
    } else {
      priorityList.innerHTML = data.priority_subjects
        .map((s, i) => `
          <li>
            <span class="priority-rank">${i + 1}</span>
            <div><strong>${s}</strong><small class="text-muted d-block">Recommended focus today</small></div>
          </li>`)
        .join("");
    }
  } catch (err) {
    showAlert(err.message, "danger");
  }
});
