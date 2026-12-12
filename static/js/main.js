document.addEventListener("DOMContentLoaded", () => {
    // Initialize Bootstrap Toast notifications
    document.querySelectorAll(".toast").forEach((toastEl) => {
        if (typeof bootstrap !== "undefined") {
            const toast = new bootstrap.Toast(toastEl, { delay: 4500 });
            toast.show();
        }
    });

    // Global Light / Dark Theme Toggle (synced with dashboard via localStorage)
    const htmlEl = document.documentElement;
    const toggleBtn = document.getElementById("publicThemeToggle");
    const themeIcon = document.getElementById("publicThemeIcon");

    const applyTheme = (theme) => {
        htmlEl.setAttribute("data-bs-theme", theme);
        localStorage.setItem("cf_theme", theme);
        if (themeIcon) {
            themeIcon.className = theme === "dark" ? "bi bi-sun" : "bi bi-moon-stars";
        }
    };

    applyTheme(localStorage.getItem("cf_theme") || "light");

    if (toggleBtn) {
        toggleBtn.addEventListener("click", () => {
            const next = htmlEl.getAttribute("data-bs-theme") === "dark" ? "light" : "dark";
            applyTheme(next);
        });
    }

    // Loading animation on valid form submissions
    const loader = document.getElementById("cfLoader");
    document.querySelectorAll("form").forEach((form) => {
        form.addEventListener("submit", () => {
            if (form.checkValidity() && loader) {
                loader.classList.remove("d-none");
            }
        });
    });
});
