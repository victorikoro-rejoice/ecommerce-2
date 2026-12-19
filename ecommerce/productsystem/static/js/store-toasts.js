document.addEventListener("DOMContentLoaded", () => {
    const dismiss = (toast) => {
        toast.classList.add("is-hiding");
        window.setTimeout(() => toast.remove(), 220);
    };

    document.querySelectorAll("[data-toast]").forEach((toast) => {
        toast.classList.add("is-visible");
        const dismissButton = toast.querySelector(".toast-dismiss");
        dismissButton.addEventListener("click", () => dismiss(toast));

        if (!toast.classList.contains("toast-error") &&
            !toast.classList.contains("toast-warning")) {
            window.setTimeout(() => dismiss(toast), 5500);
        }
    });
});
