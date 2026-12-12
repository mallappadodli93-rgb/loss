document.addEventListener("DOMContentLoaded", () => {
    const htmlEl = document.documentElement;
    const sidebar = document.getElementById("cfSidebar");
    const toggleBtn = document.getElementById("sidebarToggleBtn");
    const closeBtn = document.getElementById("sidebarCloseBtn");
    const themeToggleBtn = document.getElementById("themeToggleBtn");
    const themeIcon = document.getElementById("themeIcon");
    const themeLabel = document.getElementById("themeLabel");

    // Responsive Sidebar Toggle
    if (toggleBtn && sidebar) {
        toggleBtn.addEventListener("click", () => sidebar.classList.add("show"));
    }
    if (closeBtn && sidebar) {
        closeBtn.addEventListener("click", () => sidebar.classList.remove("show"));
    }

    // Light / Dark Mode Persistence
    const applyTheme = (theme) => {
        htmlEl.setAttribute("data-bs-theme", theme);
        localStorage.setItem("cf_theme", theme);
        if (themeIcon && themeLabel) {
            const isDark = theme === "dark";
            themeIcon.className = isDark ? "bi bi-sun me-1" : "bi bi-moon-stars me-1";
            themeLabel.textContent = isDark ? "Light" : "Dark";
        }
    };

    const savedTheme = localStorage.getItem("cf_theme") || "light";
    applyTheme(savedTheme);

    if (themeToggleBtn) {
        themeToggleBtn.addEventListener("click", () => {
            const current = htmlEl.getAttribute("data-bs-theme") === "dark" ? "dark" : "light";
            applyTheme(current === "dark" ? "light" : "dark");
        });
    }
});
