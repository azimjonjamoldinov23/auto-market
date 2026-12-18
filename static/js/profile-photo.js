(function () {
    "use strict";
    const input = document.querySelector("#id_profile_image");
    const preview = document.querySelector("[data-profile-preview]");
    const initial = document.querySelector("[data-profile-initial]");
    const filename = document.querySelector("[data-profile-file-name]");
    const trigger = document.querySelector("[data-open-profile-photo]");
    const lightbox = document.querySelector("[data-profile-lightbox]");
    const largeImage = document.querySelector("[data-profile-large]");
    const closeButton = document.querySelector("[data-close-profile-photo]");
    if (!input || !preview) return;

    let currentUrl = "";
    input.addEventListener("change", function () {
        const file = input.files && input.files[0];
        if (!file) {
            if (filename) filename.textContent = "Rasm tanlanmagan";
            return;
        }
        if (!file.type.startsWith("image/")) {
            input.value = "";
            if (filename) filename.textContent = "Rasm faylini tanlang";
            return;
        }
        if (currentUrl) URL.revokeObjectURL(currentUrl);
        currentUrl = URL.createObjectURL(file);
        preview.src = currentUrl;
        preview.hidden = false;
        if (trigger) trigger.hidden = false;
        if (initial) initial.hidden = true;
        if (filename) filename.textContent = file.name;
    });

    const closeLightbox = function () {
        if (!lightbox) return;
        lightbox.hidden = true;
        document.body.classList.remove("profile-photo-open");
    };
    if (trigger && lightbox && largeImage) {
        trigger.addEventListener("click", function () {
            if (!preview.src) return;
            largeImage.src = preview.src;
            lightbox.hidden = false;
            document.body.classList.add("profile-photo-open");
        });
        closeButton.addEventListener("click", closeLightbox);
        lightbox.addEventListener("click", function (event) {
            if (event.target === lightbox) closeLightbox();
        });
        document.addEventListener("keydown", function (event) {
            if (event.key === "Escape") closeLightbox();
        });
    }
})();
