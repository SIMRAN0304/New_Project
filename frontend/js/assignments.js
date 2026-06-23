/** Assignments CRUD page logic */
let editingId = null;
let subjectsCache = [];

document.addEventListener("DOMContentLoaded", async () => {
  initSidebar();
  const user = await requireAuth();
  if (!user) return;
  renderAppShell(user.name);

  document.getElementById("assignmentForm").addEventListener("submit", handleSubmit);
  document.getElementById("cancelEditBtn").addEventListener("click", resetForm);
  await loadSubjectsDropdown();
  loadAssignments();
});

async function loadSubjectsDropdown(selectedId) {
  const select = document.getElementById("subjectId");
  try {
    const data = await apiRequest("/api/subjects");
    subjectsCache = data.subjects;
    if (subjectsCache.length === 0) {
      select.innerHTML = '<option value="">Add a subject first</option>';
      return;
    }
    select.innerHTML = subjectsCache
      .map((s) => `<option value="${s.id}" ${s.id === selectedId ? "selected" : ""}>${s.subject_name}</option>`)
      .join("");
  } catch (err) {
    showAlert(err.message, "danger");
  }
}

async function loadAssignments() {
  const tbody = document.getElementById("assignmentsTableBody");
  try {
    const data = await apiRequest("/api/assignments");
    if (data.assignments.length === 0) {
      tbody.innerHTML = `<tr><td colspan="5" class="text-center text-muted py-4">No assignments yet.</td></tr>`;
      return;
    }
    tbody.innerHTML = data.assignments.map((a) => `
      <tr>
        <td>${a.title}</td>
        <td>${a.subject_name || "-"}</td>
        <td>${formatDate(a.deadline)}</td>
        <td>${statusBadge(a.status)}</td>
        <td>
          <button class="btn btn-sm btn-outline-primary me-1" onclick='editAssignment(${JSON.stringify(a).replace(/'/g, "&#39;")})'>
            <i class="bi bi-pencil"></i>
          </button>
          <button class="btn btn-sm btn-outline-danger" onclick="deleteAssignment(${a.id})">
            <i class="bi bi-trash"></i>
          </button>
        </td>
      </tr>
    `).join("");
  } catch (err) {
    showAlert(err.message, "danger");
  }
}

async function handleSubmit(e) {
  e.preventDefault();
  const payload = {
    subject_id: parseInt(document.getElementById("subjectId").value, 10),
    title: document.getElementById("title").value.trim(),
    deadline: document.getElementById("deadline").value,
    status: document.getElementById("status").value,
  };
  const btn = e.target.querySelector('button[type="submit"]');
  btn.disabled = true;

  try {
    if (editingId) {
      await apiRequest(`/api/assignments/${editingId}`, { method: "PUT", body: JSON.stringify(payload) });
      showAlert("Assignment updated.");
    } else {
      await apiRequest("/api/assignments", { method: "POST", body: JSON.stringify(payload) });
      showAlert("Assignment added.");
    }
    resetForm();
    loadAssignments();
  } catch (err) {
    showAlert(err.message, "danger");
  } finally {
    btn.disabled = false;
  }
}

function editAssignment(a) {
  editingId = a.id;
  loadSubjectsDropdown(a.subject_id);
  document.getElementById("title").value = a.title;
  document.getElementById("deadline").value = a.deadline;
  document.getElementById("status").value = a.status;
  document.getElementById("formTitle").textContent = "Edit Assignment";
  document.getElementById("submitBtn").textContent = "Update Assignment";
  document.getElementById("cancelEditBtn").classList.remove("d-none");
}

function resetForm() {
  editingId = null;
  document.getElementById("assignmentForm").reset();
  document.getElementById("formTitle").textContent = "Add Assignment";
  document.getElementById("submitBtn").textContent = "Add Assignment";
  document.getElementById("cancelEditBtn").classList.add("d-none");
  loadSubjectsDropdown();
}

async function deleteAssignment(id) {
  if (!confirm("Delete this assignment?")) return;
  try {
    await apiRequest(`/api/assignments/${id}`, { method: "DELETE" });
    showAlert("Assignment deleted.");
    loadAssignments();
  } catch (err) {
    showAlert(err.message, "danger");
  }
}
