/* AUTO MARKET — AJAX Cart, Drawer & Favorites */
(function () {
    "use strict";

    function getCsrfToken() {
        const m = document.cookie.match(/csrftoken=([^;]+)/);
        return m ? decodeURIComponent(m[1]) : "";
    }

    function formatUZS(num) {
        return Math.round(num || 0).toString().replace(/\B(?=(\d{3})+(?!\d))/g, " ") + " so'm";
    }

    function updateBadge(id, count) {
        document.querySelectorAll("[data-badge='" + id + "']").forEach(function (el) {
            el.textContent = count;
            if (count > 0) {
                el.classList.remove("empty");
                el.classList.remove("badge-pop");
                void el.offsetWidth;
                el.classList.add("badge-pop");
            } else {
                el.classList.add("empty");
            }
        });
    }

    function renderDrawerCart(cart) {
        const body = document.getElementById("cartDrawerBody");
        const totalEl = document.getElementById("cartDrawerSubtotal");
        if (totalEl) totalEl.textContent = formatUZS(cart.subtotal || 0);
        if (!body) return;

        if (!cart.items || cart.items.length === 0) {
            body.innerHTML =
                '<div style="text-align:center;padding:42px 12px;color:#AAB2BF;">' +
                '<p style="font-weight:600;color:#F5F7FA;margin-bottom:6px;">Savatchangiz bo\'sh</p>' +
                '<p style="font-size:0.88rem;margin-bottom:18px;">Katalogdan kerakli ehtiyot qismlarni tanlang.</p>' +
                '<a href="/catalog/" class="btn btn-primary btn-sm">Katalogga o\'tish</a></div>';
            return;
        }

        const html = cart.items.map(function (item) {
            const img = item.image || "/static/images/placeholder-product.svg";
            return (
                '<div class="drawer-item">' +
                '<img src="' + img + '" alt="' + item.name.replace(/"/g, "&quot;") + '">' +
                '<div style="flex:1;min-width:0;">' +
                '<a href="' + item.url + '" style="font-weight:600;font-size:0.86rem;display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">' + item.name + '</a>' +
                '<div style="font-size:0.78rem;color:#AAB2BF;margin:3px 0;">' + item.quantity + ' × ' + formatUZS(item.unit_price) + '</div>' +
                '<div style="font-weight:700;font-size:0.88rem;color:#6EA8FE;">' + formatUZS(item.line_total) + '</div>' +
                '</div>' +
                '<button type="button" class="toast-close" data-drawer-remove="' + item.id + '" aria-label="O\'chirish">&times;</button>' +
                '</div>'
            );
        }).join("");
        body.innerHTML = html;

        body.querySelectorAll("[data-drawer-remove]").forEach(function (btn) {
            btn.addEventListener("click", function () {
                const itemId = btn.getAttribute("data-drawer-remove");
                fetch("/cart/remove/" + itemId + "/", {
                    method: "POST",
                    headers: {
                        "X-CSRFToken": getCsrfToken(),
                        "X-Requested-With": "XMLHttpRequest",
                    },
                })
                    .then(function (r) { return r.json(); })
                    .then(function (data) {
                        if (data.ok && data.cart) {
                            updateBadge("cart", data.cart.cart_count);
                            renderDrawerCart(data.cart);
                            window.showToast(data.message, "info");
                        }
                    });
            });
        });
    }

    // Open / Close cart drawer
    const cartDrawer = document.getElementById("cartDrawer");
    document.querySelectorAll("[data-open-cart]").forEach(function (btn) {
        btn.addEventListener("click", function (e) {
            if (!cartDrawer) return;
            e.preventDefault();
            cartDrawer.classList.add("open");
            document.body.style.overflow = "hidden";
            fetch("/cart/summary/")
                .then(function (r) { return r.json(); })
                .then(renderDrawerCart)
                .catch(function () {});
        });
    });
    document.querySelectorAll("[data-close-cart]").forEach(function (btn) {
        btn.addEventListener("click", function () {
            if (cartDrawer) cartDrawer.classList.remove("open");
            document.body.style.overflow = "";
        });
    });

    // AJAX add-to-cart forms
    document.querySelectorAll("form.js-add-to-cart").forEach(function (form) {
        form.addEventListener("submit", function (e) {
            e.preventDefault();
            const submitBtn = form.querySelector("button[type='submit']");
            const originalHtml = submitBtn ? submitBtn.innerHTML : "";
            const fd = new FormData(form);

            fetch(form.action, {
                method: "POST",
                body: fd,
                headers: {
                    "X-CSRFToken": getCsrfToken(),
                    "X-Requested-With": "XMLHttpRequest",
                },
            })
                .then(function (r) { return r.json(); })
                .then(function (data) {
                    if (data.ok && data.cart) {
                        updateBadge("cart", data.cart.cart_count);
                        renderDrawerCart(data.cart);
                        window.showToast(data.message, "success");
                        if (submitBtn) {
                            submitBtn.classList.add("added-success");
                            submitBtn.innerHTML = "✓ Qo'shildi";
                            setTimeout(function () {
                                submitBtn.classList.remove("added-success");
                                submitBtn.innerHTML = originalHtml;
                            }, 1300);
                        }
                    } else {
                        window.showToast(data.message || "Xatolik yuz berdi.", "error");
                    }
                })
                .catch(function () {
                    form.submit();
                });
        });
    });

    // AJAX toggle favorite buttons
    document.querySelectorAll("form.js-toggle-fav").forEach(function (form) {
        form.addEventListener("submit", function (e) {
            e.preventDefault();
            const btn = form.querySelector("button");
            const fd = new FormData(form);
            fetch(form.action, {
                method: "POST",
                body: fd,
                headers: {
                    "X-CSRFToken": getCsrfToken(),
                    "X-Requested-With": "XMLHttpRequest",
                },
            })
                .then(function (r) { return r.json(); })
                .then(function (data) {
                    if (data.ok) {
                        if (btn) btn.classList.toggle("active", data.added);
                        updateBadge("favorites", data.count);
                        window.showToast(data.message, data.added ? "success" : "info");
                    }
                })
                .catch(function () { form.submit(); });
        });
    });
})();
