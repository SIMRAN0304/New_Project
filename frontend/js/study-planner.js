/** Study Planner - log study hours and view progress */
document.addEventListener("DOMContentLoaded", async () => {
  initSidebar();
  const user = await requireAuth();
  if (!user) return;
  renderAppShell(user.name);

  document.getElementById("logForm").addEventListener("submit", handleLogSubmit);
  await loadSubjectsDropdown();
  loadStudyLogs();
});

async function loadSubjectsDropdown() {
  const select = document.getElementById("logSubjectId");
  try {
    const data = await apiRequest("/api/subjects");
    if (data.subjects.length === 0) {
      select.innerHTML = '<option value="">Add a subject first</option>';
      return;
    }
    select.innerHTML = data.subjects
      .map((s) => `<option value="${s.id}">${s.subject_name}</option>`)
      .join("");
  } catch (err) {
    showAlert(err.message, "danger");
  }
}

async function loadStudyLogs() {
  const tbody = document.getElementById("logsTableBody");
  try {
    const data = await apiRequest("/api/study-logs");
    if (data.study_logs.length === 0) {
      tbody.innerHTML = `<tr><td colspan="4" class="text-center text-muted py-4">No study sessions logged yet.</td></tr>`;
      return;
    }
    tbody.innerHTML = data.study_logs.map((log) => `
      <tr>
        <td>${formatDate(log.log_date)}</td>
        <td>${log.subject_name || "-"}</td>
        <td>${log.hours} hrs</td>
        <td><span class="badge bg-primary">${log.hours >= 2 ? "Good session" : "Short session"}</span></td>
      </tr>
    `).join("");
  } catch (err) {
    showAlert(err.message, "danger");
  }
}

async function handleLogSubmit(e) {
  e.preventDefault();
  const payload = {
    subject_id: parseInt(document.getElementById("logSubjectId").value, 10),
    hours: parseFloat(document.getElementById("logHours").value),
    log_date: document.getElementById("logDate").value || undefined,
  };
  const btn = e.target.querySelector('button[type="submit"]');
  btn.disabled = true;

  try {
    await apiRequest("/api/study-logs", { method: "POST", body: JSON.stringify(payload) });
    showAlert("Study hours logged successfully.");
    e.target.reset();
    document.getElementById("logDate").value = new Date().toISOString().split("T")[0];
    loadStudyLogs();
  } catch (err) {
    showAlert(err.message, "danger");
  } finally {
    btn.disabled = false;
  }
}

// Default log date to today
document.addEventListener("DOMContentLoaded", () => {
  const dateInput = document.getElementById("logDate");
  if (dateInput && !dateInput.value) {
    dateInput.value = new Date().toISOString().split("T")[0];
  }
});
