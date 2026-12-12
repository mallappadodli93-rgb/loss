document.addEventListener("DOMContentLoaded", () => {
    // Password visibility toggle
    document.querySelectorAll(".cf-toggle-pw").forEach((btn) => {
        btn.addEventListener("click", () => {
            const targetId = btn.getAttribute("data-target");
            const input = document.getElementById(targetId);
            const icon = btn.querySelector("i");
            if (!input || !icon) return;

            const isPassword = input.type === "password";
            input.type = isPassword ? "text" : "password";
            icon.classList.toggle("bi-eye", !isPassword);
            icon.classList.toggle("bi-eye-slash", isPassword);
        });
    });

    // Confirm password match validation on registration form
    const registerForm = document.getElementById("registerForm");
    const passwordInput = document.getElementById("password");
    const confirmInput = document.getElementById("confirm_password");

    if (registerForm && passwordInput && confirmInput) {
        const validateMatch = () => {
            if (confirmInput.value && confirmInput.value !== passwordInput.value) {
                confirmInput.setCustomValidity("Passwords do not match.");
            } else {
                confirmInput.setCustomValidity("");
            }
        };

        passwordInput.addEventListener("input", validateMatch);
        confirmInput.addEventListener("input", validateMatch);
    }

    // Bootstrap client-side validation
    document.querySelectorAll(".needs-validation").forEach((form) => {
        form.addEventListener("submit", (event) => {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add("was-validated");
        });
    });
});
