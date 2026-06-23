/** Exams CRUD page logic */
let editingId = null;

document.addEventListener("DOMContentLoaded", async () => {
  initSidebar();
  const user = await requireAuth();
  if (!user) return;
  renderAppShell(user.name);

  document.getElementById("examForm").addEventListener("submit", handleSubmit);
  document.getElementById("cancelEditBtn").addEventListener("click", resetForm);
  await loadSubjectsDropdown();
  loadExams();
});

async function loadSubjectsDropdown(selectedId) {
  const select = document.getElementById("subjectId");
  try {
    const data = await apiRequest("/api/subjects");
    if (data.subjects.length === 0) {
      select.innerHTML = '<option value="">Add a subject first</option>';
      return;
    }
    select.innerHTML = data.subjects
      .map((s) => `<option value="${s.id}" ${s.id === selectedId ? "selected" : ""}>${s.subject_name}</option>`)
      .join("");
  } catch (err) {
    showAlert(err.message, "danger");
  }
}

async function loadExams() {
  const tbody = document.getElementById("examsTableBody");
  try {
    const data = await apiRequest("/api/exams");
    if (data.exams.length === 0) {
      tbody.innerHTML = `<tr><td colspan="4" class="text-center text-muted py-4">No exams scheduled yet.</td></tr>`;
      return;
    }
    tbody.innerHTML = data.exams.map((e) => `
      <tr>
        <td>${e.subject_name || "-"}</td>
        <td>${formatDate(e.exam_date)}</td>
        <td>${daysUntilLabel(e.exam_date)}</td>
        <td>
          <button class="btn btn-sm btn-outline-primary me-1" onclick='editExam(${JSON.stringify(e).replace(/'/g, "&#39;")})'>
            <i class="bi bi-pencil"></i>
          </button>
          <button class="btn btn-sm btn-outline-danger" onclick="deleteExam(${e.id})">
            <i class="bi bi-trash"></i>
          </button>
        </td>
      </tr>
    `).join("");
  } catch (err) {
    showAlert(err.message, "danger");
  }
}

function daysUntilLabel(dateStr) {
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const exam = new Date(dateStr + "T00:00:00");
  const diff = Math.ceil((exam - today) / (1000 * 60 * 60 * 24));
  if (diff < 0) return `<span class="text-danger">Past due</span>`;
  if (diff === 0) return `<span class="text-warning fw-bold">Today</span>`;
  if (diff <= 7) return `<span class="text-warning">${diff} days</span>`;
  return `${diff} days`;
}

async function handleSubmit(e) {
  e.preventDefault();
  const payload = {
    subject_id: parseInt(document.getElementById("subjectId").value, 10),
    exam_date: document.getElementById("examDate").value,
  };
  const btn = e.target.querySelector('button[type="submit"]');
  btn.disabled = true;

  try {
    if (editingId) {
      await apiRequest(`/api/exams/${editingId}`, { method: "PUT", body: JSON.stringify(payload) });
      showAlert("Exam updated.");
    } else {
      await apiRequest("/api/exams", { method: "POST", body: JSON.stringify(payload) });
      showAlert("Exam added.");
    }
    resetForm();
    loadExams();
  } catch (err) {
    showAlert(err.message, "danger");
  } finally {
    btn.disabled = false;
  }
}

function editExam(exam) {
  editingId = exam.id;
  loadSubjectsDropdown(exam.subject_id);
  document.getElementById("examDate").value = exam.exam_date;
  document.getElementById("formTitle").textContent = "Edit Exam";
  document.getElementById("submitBtn").textContent = "Update Exam";
  document.getElementById("cancelEditBtn").classList.remove("d-none");
}

function resetForm() {
  editingId = null;
  document.getElementById("examForm").reset();
  document.getElementById("formTitle").textContent = "Add Exam";
  document.getElementById("submitBtn").textContent = "Add Exam";
  document.getElementById("cancelEditBtn").classList.add("d-none");
  loadSubjectsDropdown();
}

async function deleteExam(id) {
  if (!confirm("Delete this exam?")) return;
  try {
    await apiRequest(`/api/exams/${id}`, { method: "DELETE" });
    showAlert("Exam deleted.");
    loadExams();
  } catch (err) {
    showAlert(err.message, "danger");
  }
}
