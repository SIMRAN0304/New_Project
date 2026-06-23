/** Subjects CRUD page logic */
let editingId = null;

document.addEventListener("DOMContentLoaded", async () => {
  initSidebar();
  const user = await requireAuth();
  if (!user) return;
  renderAppShell(user.name);

  document.getElementById("subjectForm").addEventListener("submit", handleSubmit);
  document.getElementById("cancelEditBtn").addEventListener("click", resetForm);
  loadSubjects();
});

async function loadSubjects() {
  const tbody = document.getElementById("subjectsTableBody");
  try {
    const data = await apiRequest("/api/subjects");
    if (data.subjects.length === 0) {
      tbody.innerHTML = `<tr><td colspan="3" class="text-center text-muted py-4">No subjects yet. Add your first subject above.</td></tr>`;
      return;
    }
    tbody.innerHTML = data.subjects.map((s) => `
      <tr>
        <td>${s.subject_name}</td>
        <td>${difficultyBadge(s.difficulty)}</td>
        <td>
          <button class="btn btn-sm btn-outline-primary me-1" onclick="editSubject(${s.id}, '${escapeAttr(s.subject_name)}', '${s.difficulty}')">
            <i class="bi bi-pencil"></i>
          </button>
          <button class="btn btn-sm btn-outline-danger" onclick="deleteSubject(${s.id})">
            <i class="bi bi-trash"></i>
          </button>
        </td>
      </tr>
    `).join("");
  } catch (err) {
    showAlert(err.message, "danger");
  }
}

function escapeAttr(str) {
  return str.replace(/'/g, "\\'").replace(/"/g, "&quot;");
}

async function handleSubmit(e) {
  e.preventDefault();
  const payload = {
    subject_name: document.getElementById("subjectName").value.trim(),
    difficulty: document.getElementById("difficulty").value,
  };
  const btn = e.target.querySelector('button[type="submit"]');
  btn.disabled = true;

  try {
    if (editingId) {
      await apiRequest(`/api/subjects/${editingId}`, { method: "PUT", body: JSON.stringify(payload) });
      showAlert("Subject updated.");
    } else {
      await apiRequest("/api/subjects", { method: "POST", body: JSON.stringify(payload) });
      showAlert("Subject added.");
    }
    resetForm();
    loadSubjects();
  } catch (err) {
    showAlert(err.message, "danger");
  } finally {
    btn.disabled = false;
  }
}

function editSubject(id, name, difficulty) {
  editingId = id;
  document.getElementById("subjectName").value = name;
  document.getElementById("difficulty").value = difficulty;
  document.getElementById("formTitle").textContent = "Edit Subject";
  document.getElementById("submitBtn").textContent = "Update Subject";
  document.getElementById("cancelEditBtn").classList.remove("d-none");
}

function resetForm() {
  editingId = null;
  document.getElementById("subjectForm").reset();
  document.getElementById("formTitle").textContent = "Add Subject";
  document.getElementById("submitBtn").textContent = "Add Subject";
  document.getElementById("cancelEditBtn").classList.add("d-none");
}

async function deleteSubject(id) {
  if (!confirm("Delete this subject and all related assignments/exams?")) return;
  try {
    await apiRequest(`/api/subjects/${id}`, { method: "DELETE" });
    showAlert("Subject deleted.");
    loadSubjects();
  } catch (err) {
    showAlert(err.message, "danger");
  }
}
