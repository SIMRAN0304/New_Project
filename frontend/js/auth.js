/** Login page logic */
document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("loginForm");
  if (!form) return;

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;
    const btn = form.querySelector('button[type="submit"]');
    btn.disabled = true;

    try {
      await apiRequest("/api/login", {
        method: "POST",
        body: JSON.stringify({ email, password }),
      });
      window.location.href = "/dashboard.html";
    } catch (err) {
      showAlert(err.message, "danger");
    } finally {
      btn.disabled = false;
    }
  });
});
