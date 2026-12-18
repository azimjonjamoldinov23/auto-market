/* AUTO MARKET — Main UI Interactions */
(function () {
    "use strict";

    // Hide initial loader cleanly
    window.addEventListener("load", function () {
        const loader = document.getElementById("pageLoader");
        if (loader) {
            loader.classList.add("hidden");
        }
    });
    // Failsafe hide after 1.5s
    setTimeout(function () {
        const loader = document.getElementById("pageLoader");
        if (loader) loader.classList.add("hidden");
    }, 1500);

    // Sticky navbar scrolled class
    const navbar = document.getElementById("mainNavbar");
    if (navbar) {
        window.addEventListener("scroll", function () {
            navbar.classList.toggle("scrolled", window.scrollY > 18);
        }, { passive: true });
    }

    // Toast notification helper
    window.showToast = function (message, type = "info") {
        const container = document.getElementById("toastContainer");
        if (!container) return;
        const el = document.createElement("div");
        el.className = "toast " + type;
        el.setAttribute("role", "status");
        const span = document.createElement("span");
        span.textContent = message;
        const closeBtn = document.createElement("button");
        closeBtn.className = "toast-close";
        closeBtn.type = "button";
        closeBtn.setAttribute("aria-label", "Yopish");
        closeBtn.innerHTML = "&times;";
        closeBtn.addEventListener("click", function () { el.remove(); });
        el.appendChild(span);
        el.appendChild(closeBtn);
        container.appendChild(el);
        setTimeout(function () {
            el.style.opacity = "0";
            el.style.transform = "translateX(20px)";
            setTimeout(function () { el.remove(); }, 250);
        }, 4200);
    };

    // Auto-dismiss server rendered toast close buttons
    document.querySelectorAll(".toast-close").forEach(function (btn) {
        btn.addEventListener("click", function () {
            const t = btn.closest(".toast");
            if (t) t.remove();
        });
    });
    document.querySelectorAll("#toastContainer .toast").forEach(function (t) {
        setTimeout(function () {
            t.style.opacity = "0";
            setTimeout(function () { t.remove(); }, 250);
        }, 5000);
    });

    // Scroll reveal with IntersectionObserver
    const reveals = document.querySelectorAll(".reveal");
    if ("IntersectionObserver" in window && reveals.length > 0) {
        const io = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.classList.add("visible");
                    io.unobserve(entry.target);
                }
            });
        }, { threshold: 0.08, rootMargin: "0px 0px -30px 0px" });
        reveals.forEach(function (el, idx) {
            el.style.transitionDelay = Math.min((idx % 6) * 45, 220) + "ms";
            io.observe(el);
        });
    } else {
        reveals.forEach(function (el) { el.classList.add("visible"); });
    }

    // Mobile drawer toggle
    const mobileDrawer = document.getElementById("mobileDrawer");
    document.querySelectorAll("[data-open-mobile-menu]").forEach(function (btn) {
        btn.addEventListener("click", function () {
            if (mobileDrawer) mobileDrawer.classList.add("open");
            document.body.style.overflow = "hidden";
        });
    });
    document.querySelectorAll("[data-close-mobile-menu]").forEach(function (btn) {
        btn.addEventListener("click", function () {
            if (mobileDrawer) mobileDrawer.classList.remove("open");
            document.body.style.overflow = "";
        });
    });

    // Search modal toggle
    const searchModal = document.getElementById("searchModal");
    const searchInput = document.getElementById("modalSearchInput");
    document.querySelectorAll("[data-open-search]").forEach(function (btn) {
        btn.addEventListener("click", function () {
            if (!searchModal) return;
            searchModal.classList.add("open");
            setTimeout(function () { if (searchInput) searchInput.focus(); }, 100);
        });
    });
    document.querySelectorAll("[data-close-search]").forEach(function (btn) {
        btn.addEventListener("click", function () {
            if (searchModal) searchModal.classList.remove("open");
        });
    });
    if (searchModal) {
        searchModal.addEventListener("click", function (e) {
            if (e.target === searchModal) searchModal.classList.remove("open");
        });
    }

    // Dropdown click toggle for touch devices
    document.querySelectorAll("[data-dropdown-toggle]").forEach(function (btn) {
        btn.addEventListener("click", function (e) {
            if (window.innerWidth <= 1024) return;
            e.preventDefault();
            const parent = btn.closest(".nav-dropdown");
            if (parent) parent.classList.toggle("open");
        });
    });
    document.addEventListener("click", function (e) {
        document.querySelectorAll(".nav-dropdown.open").forEach(function (dd) {
            if (!dd.contains(e.target)) dd.classList.remove("open");
        });
    });

    // FAQ Accordion
    document.querySelectorAll(".faq-question").forEach(function (btn) {
        btn.addEventListener("click", function () {
            const item = btn.closest(".faq-item");
            const wasOpen = item.classList.contains("open");
            const list = item.closest(".faq-list");
            if (list) {
                list.querySelectorAll(".faq-item.open").forEach(function (openItem) {
                    openItem.classList.remove("open");
                    const q = openItem.querySelector(".faq-question");
                    if (q) q.setAttribute("aria-expanded", "false");
                });
            }
            if (!wasOpen) {
                item.classList.add("open");
                btn.setAttribute("aria-expanded", "true");
            }
        });
    });

    // Escape key closes overlays
    document.addEventListener("keydown", function (e) {
        if (e.key === "Escape") {
            if (searchModal) searchModal.classList.remove("open");
            if (mobileDrawer) mobileDrawer.classList.remove("open");
            const cartDrawer = document.getElementById("cartDrawer");
            if (cartDrawer) cartDrawer.classList.remove("open");
            document.body.style.overflow = "";
        }
    });

    // Product detail gallery switcher
    const mainImg = document.getElementById("mainProductImage");
    document.querySelectorAll(".gallery-thumb").forEach(function (btn) {
        btn.addEventListener("click", function () {
            const src = btn.getAttribute("data-src");
            if (mainImg && src) mainImg.src = src;
            document.querySelectorAll(".gallery-thumb").forEach(function (t) {
                t.classList.remove("active");
            });
            btn.classList.add("active");
        });
    });

    // Quantity steppers on product detail page
    document.querySelectorAll("[data-qty-stepper]").forEach(function (wrap) {
        const input = wrap.querySelector("input");
        const minus = wrap.querySelector("[data-qty-dec]");
        const plus = wrap.querySelector("[data-qty-inc]");
        if (!input) return;
        const max = parseInt(input.getAttribute("max") || "999", 10);
        if (minus) minus.addEventListener("click", function () {
            const v = Math.max(1, (parseInt(input.value, 10) || 1) - 1);
            input.value = v;
        });
        if (plus) plus.addEventListener("click", function () {
            const v = Math.min(max, (parseInt(input.value, 10) || 1) + 1);
            input.value = v;
        });
    });
})();
