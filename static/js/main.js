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

    // New Year countdown (Tashkent, UTC+5). Run after the DOM is ready as well,
    // so it keeps working if this script is ever moved into the document head.
    function startNewYearCountdown() {
        const countdown = document.querySelector("[data-newyear-countdown]");
        if (!countdown || countdown.dataset.started === "true") return;
        countdown.dataset.started = "true";
        const deadline = Date.parse(countdown.dataset.deadline || "2027-01-01T00:00:00+05:00");
        const fields = {
            days: countdown.querySelector("[data-time-days]"),
            hours: countdown.querySelector("[data-time-hours]"),
            minutes: countdown.querySelector("[data-time-minutes]"),
            seconds: countdown.querySelector("[data-time-seconds]")
        };
        if (Object.values(fields).some((field) => !field) || !Number.isFinite(deadline)) return;
        let timerId;
        const updateCountdown = function () {
            let remaining = Math.max(0, deadline - Date.now());
            const days = Math.floor(remaining / 86400000);
            remaining %= 86400000;
            const hours = Math.floor(remaining / 3600000);
            remaining %= 3600000;
            const minutes = Math.floor(remaining / 60000);
            const seconds = Math.floor((remaining % 60000) / 1000);
            fields.days.textContent = String(days);
            fields.hours.textContent = String(hours).padStart(2, "0");
            fields.minutes.textContent = String(minutes).padStart(2, "0");
            fields.seconds.textContent = String(seconds).padStart(2, "0");
            if (remaining === 0 && deadline <= Date.now()) {
                countdown.setAttribute("aria-label", "Yangi yil kirib keldi");
                window.clearInterval(timerId);
            }
        };
        updateCountdown();
        timerId = window.setInterval(updateCountdown, 1000);
    }
    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", startNewYearCountdown, { once: true });
    } else {
        startNewYearCountdown();
    }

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

    // Light winter snowfall. A small snow lip gathers above product photos;
    // tapping or clicking that lip knocks it down. Keep the effect inexpensive.
    function startSnowfall() {
        const canvas = document.getElementById("snowCanvas");
        if (!canvas || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
        const ctx = canvas.getContext("2d", { alpha: true });
        if (!ctx) return;

        const flakes = [];
        const fallingSnow = [];
        const caps = new Map();
        const flakeCount = window.innerWidth < 700 ? 13 : 22;
        let width = 0;
        let height = 0;
        let pixelRatio = 1;
        let floorDepth = 2;
        let lastFrame = 0;
        let readyMedia = null;

        function resize() {
            pixelRatio = Math.min(window.devicePixelRatio || 1, 1.5);
            width = window.innerWidth;
            height = window.innerHeight;
            canvas.width = Math.round(width * pixelRatio);
            canvas.height = Math.round(height * pixelRatio);
            ctx.setTransform(pixelRatio, 0, 0, pixelRatio, 0, 0);
        }
        function newFlake(fromTop) {
            return {
                x: Math.random() * width,
                y: fromTop ? -Math.random() * height : Math.random() * height,
                r: 2.2 + Math.random() * 2,
                speed: 34 + Math.random() * 30,
                drift: (Math.random() - .5) * 18,
                phase: Math.random() * Math.PI * 2
            };
        }
        function cardMedia() {
            document.querySelectorAll(".product-media").forEach(function (media) {
                if (!caps.has(media)) caps.set(media, 0);
            });
        }
        function roundedCap(x, y, w, d) {
            ctx.beginPath();
            ctx.moveTo(x, y + d);
            ctx.quadraticCurveTo(x + w * .12, y + d * .24, x + w * .24, y + d * .62);
            ctx.quadraticCurveTo(x + w * .45, y - d * .12, x + w * .62, y + d * .55);
            ctx.quadraticCurveTo(x + w * .82, y + d * .1, x + w, y + d * .7);
            ctx.lineTo(x + w, y + d + 1);
            ctx.lineTo(x, y + d + 1);
            ctx.closePath();
            ctx.fill();
        }
        function animate(now) {
            if (document.hidden) {
                window.requestAnimationFrame(animate);
                return;
            }
            const dt = Math.min((now - (lastFrame || now)) / 1000, .05);
            lastFrame = now;
            ctx.clearRect(0, 0, width, height);

            flakes.forEach(function (flake) {
                flake.phase += dt;
                flake.x += (flake.drift + Math.sin(flake.phase) * 4) * dt;
                flake.y += flake.speed * dt;
                if (flake.y > height - floorDepth) {
                    floorDepth = Math.min(12, floorDepth + .45);
                    Object.assign(flake, newFlake(true));
                }
                ctx.beginPath();
                ctx.arc(flake.x, flake.y, flake.r, 0, Math.PI * 2);
                ctx.fillStyle = "rgba(201, 218, 238, .72)";
                ctx.fill();
            });

            fallingSnow.forEach(function (piece, index) {
                piece.y += piece.speed * dt;
                piece.x += piece.drift * dt;
                piece.speed += 22 * dt;
                ctx.beginPath();
                ctx.arc(piece.x, piece.y, piece.r, 0, Math.PI * 2);
                ctx.fillStyle = "rgba(224, 235, 247, .9)";
                ctx.fill();
                if (piece.y > height - floorDepth) {
                    floorDepth = Math.min(11, floorDepth + .22);
                    fallingSnow.splice(index, 1);
                }
            });

            caps.forEach(function (level, media) {
                if (!media.isConnected) { caps.delete(media); return; }
                const rect = media.getBoundingClientRect();
                if (rect.bottom < 0 || rect.top > height || rect.width < 1) return;
                const next = Math.min(14, level + dt * 1.35);
                caps.set(media, next);
                if (next < 1.2) return;
                ctx.fillStyle = "rgba(250, 252, 255, .94)";
                roundedCap(rect.left + 2, Math.max(0, rect.top - 1), Math.max(0, rect.width - 4), next);
                ctx.fillStyle = "rgba(255, 255, 255, .82)";
                for (let i = 0; i < Math.floor(rect.width / 42); i++) {
                    const dotX = rect.left + 10 + i * 42 + ((i * 13) % 17);
                    ctx.beginPath();
                    ctx.arc(dotX, Math.max(1, rect.top + next * .48), .75, 0, Math.PI * 2);
                    ctx.fill();
                }
            });

            if (floorDepth > 1) {
                ctx.fillStyle = "rgba(242, 247, 253, .84)";
                ctx.beginPath();
                ctx.moveTo(0, height);
                ctx.lineTo(0, height - floorDepth * .55);
                ctx.quadraticCurveTo(width * .24, height - floorDepth * 1.1, width * .5, height - floorDepth * .62);
                ctx.quadraticCurveTo(width * .76, height - floorDepth * .14, width, height - floorDepth * .72);
                ctx.lineTo(width, height);
                ctx.closePath();
                ctx.fill();
            }
            window.requestAnimationFrame(animate);
        }

        resize();
        cardMedia();
        for (let i = 0; i < flakeCount; i++) flakes.push(newFlake(false));
        window.addEventListener("resize", resize, { passive: true });
        window.setInterval(cardMedia, 2500);
        document.addEventListener("pointermove", function (event) {
            const media = event.target.closest && event.target.closest(".product-media");
            const hovered = media && event.clientY - media.getBoundingClientRect().top <= 18 && (caps.get(media) || 0) > 1.5;
            const nextReady = hovered ? media : null;
            if (nextReady === readyMedia) return;
            if (readyMedia) readyMedia.classList.remove("snow-ready");
            readyMedia = nextReady;
            if (readyMedia) readyMedia.classList.add("snow-ready");
        }, { passive: true });
        document.addEventListener("pointerleave", function () {
            if (readyMedia) readyMedia.classList.remove("snow-ready");
            readyMedia = null;
        });
        document.addEventListener("click", function (event) {
            const media = event.target.closest && event.target.closest(".product-media");
            if (!media || event.target.closest("button, form") || event.clientY - media.getBoundingClientRect().top > 22) return;
            const amount = caps.get(media) || 0;
            if (amount < 1.5) return;
            event.preventDefault();
            event.stopPropagation();
            const rect = media.getBoundingClientRect();
                const count = Math.min(18, Math.ceil(amount * 1.3));
            for (let i = 0; i < count; i++) {
                    fallingSnow.push({ x: rect.left + Math.random() * rect.width, y: rect.top + 2, r: 1.8 + Math.random() * 2, speed: 70 + Math.random() * 45, drift: (Math.random() - .5) * 44 });
            }
            caps.set(media, 0);
            media.classList.remove("snow-ready");
            if (readyMedia === media) readyMedia = null;
        }, true);
        window.requestAnimationFrame(animate);
    }
    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", startSnowfall, { once: true });
    } else {
        startSnowfall();
    }
})();
