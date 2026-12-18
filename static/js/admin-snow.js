(function () {
    "use strict";

    const canvas = document.getElementById("adminSnow");
    if (!canvas || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

    const context = canvas.getContext("2d", { alpha: true });
    if (!context) return;

    let width = 0;
    let height = 0;
    let ratio = 1;
    let previous = 0;
    const flakeCount = window.innerWidth < 760 ? 9 : 16;
    const flakes = [];

    function resize() {
        ratio = Math.min(window.devicePixelRatio || 1, 1.25);
        width = window.innerWidth;
        height = window.innerHeight;
        canvas.width = Math.round(width * ratio);
        canvas.height = Math.round(height * ratio);
        context.setTransform(ratio, 0, 0, ratio, 0, 0);
    }

    function makeFlake(fromTop) {
        return {
            x: Math.random() * width,
            y: fromTop ? -Math.random() * 80 : Math.random() * height,
            radius: 1.2 + Math.random() * 1.7,
            speed: 28 + Math.random() * 26,
            drift: (Math.random() - 0.5) * 12,
            phase: Math.random() * Math.PI * 2
        };
    }

    function draw(timestamp) {
        if (document.hidden) {
            window.requestAnimationFrame(draw);
            return;
        }

        const elapsed = Math.min((timestamp - (previous || timestamp)) / 1000, 0.05);
        previous = timestamp;
        context.clearRect(0, 0, width, height);

        flakes.forEach(function (flake) {
            flake.phase += elapsed;
            flake.x += (flake.drift + Math.sin(flake.phase) * 3) * elapsed;
            flake.y += flake.speed * elapsed;
            if (flake.y > height + 4) Object.assign(flake, makeFlake(true));

            context.beginPath();
            context.arc(flake.x, flake.y, flake.radius, 0, Math.PI * 2);
            context.fillStyle = "rgba(205, 222, 244, 0.78)";
            context.fill();
        });

        window.requestAnimationFrame(draw);
    }

    resize();
    for (let index = 0; index < flakeCount; index++) flakes.push(makeFlake(false));
    window.addEventListener("resize", resize, { passive: true });
    window.requestAnimationFrame(draw);
})();
