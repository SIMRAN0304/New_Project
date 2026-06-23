/** Register page logic */
document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("registerForm");
  if (!form) return;

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const name = document.getElementById("name").value.trim();
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;
    const confirm = document.getElementById("confirmPassword").value;
    const btn = form.querySelector('button[type="submit"]');

    if (password !== confirm) {
      showAlert("Passwords do not match.", "danger");
      return;
    }

    btn.disabled = true;
    try {
      await apiRequest("/api/register", {
        method: "POST",
        body: JSON.stringify({ name, email, password }),
      });
      showAlert("Account created! Redirecting...", "success");
      setTimeout(() => { window.location.href = "/dashboard.html"; }, 800);
    } catch (err) {
      showAlert(err.message, "danger");
    } finally {
      btn.disabled = false;
    }
  });
});
