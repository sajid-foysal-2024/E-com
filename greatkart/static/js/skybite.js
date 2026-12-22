/* =====================================================================
   SkyBite - drone tracking map
   Works in two modes:

   1. DEMO mode (home page): a fake flight that repeats forever.

   2. ORDER mode ("Track your drone" page): the card #sbTrack has
      data-status, data-flying-seconds, data-flight-seconds, data-status-url.
      - before "Flying"  -> drone waits at the kitchen
      - "Flying"         -> drone moves along the route; the position comes
                            from the time since take-off (set by the admin)
      - "Delivered"      -> drone is at the customer
      Every few seconds the page asks the server (data-status-url) if the
      status changed, and reloads when it did.
      Later, real GPS data from the drone can replace the time-based position.
   ===================================================================== */
(function () {
    var route = document.getElementById('sbRoute');
    var routeDone = document.getElementById('sbRouteDone');
    var drone = document.getElementById('sbDrone');
    var box = document.getElementById('sbTrack');
    if (!route || !drone || !box) { return; }   // no map on this page

    var CRUISE_ALT = 40;       // metres
    var CRUISE_SPEED = 36;     // km/h

    var length = route.getTotalLength();
    routeDone.style.strokeDasharray = length;

    var alt = document.getElementById('tel-alt');
    var speed = document.getElementById('tel-speed');
    var bat = document.getElementById('tel-bat');
    var eta = document.getElementById('tel-eta');
    var bar = document.getElementById('tel-progress');
    var statusList = document.getElementById('tel-status');
    var steps = statusList ? statusList.getElementsByTagName('li') : [];

    // show which step of the delivery we are in (demo mode only)
    function setStep(index) {
        for (var i = 0; i < steps.length; i++) {
            steps[i].className = i < index ? 'done' : (i === index ? 'now' : '');
        }
    }

    // draw everything for progress t (0 = at kitchen, 1 = delivered)
    // flightSeconds = how long the whole flight takes (for the ETA)
    function draw(t, flightSeconds, updateSteps) {
        var p = route.getPointAtLength(length * t);
        drone.setAttribute('transform', 'translate(' + p.x.toFixed(1) + ' ' + p.y.toFixed(1) + ')');
        routeDone.style.strokeDashoffset = length * (1 - t);
        if (bar) { bar.style.width = (t * 100).toFixed(1) + '%'; }

        var a, s, step;
        if (t <= 0) {                   // waiting at the kitchen
            a = 0; s = 0; step = 0;
        } else if (t < 0.08) {          // taking off
            a = CRUISE_ALT * (t / 0.08); s = CRUISE_SPEED * (t / 0.08); step = 1;
        } else if (t < 0.88) {          // flying
            a = CRUISE_ALT; s = CRUISE_SPEED; step = 2;
        } else if (t < 1) {             // descending
            a = CRUISE_ALT * (1 - (t - 0.88) / 0.12); s = CRUISE_SPEED * (1 - (t - 0.88) / 0.12); step = 3;
        } else {                        // delivered
            a = 0; s = 0; step = 4;
        }

        var secondsLeft = Math.round(flightSeconds * (1 - t));
        var sec = secondsLeft % 60;

        if (alt) { alt.textContent = Math.round(a); }
        if (speed) { speed.textContent = Math.round(s); }
        if (bat) { bat.textContent = Math.round(100 - 22 * t); }
        if (eta) { eta.textContent = t >= 1 ? 'Arrived' : Math.floor(secondsLeft / 60) + ':' + (sec < 10 ? '0' : '') + sec; }
        if (updateSteps) {
            setStep(t >= 1 ? 5 : step);
            if (t >= 1 && steps[4]) { steps[4].className = 'now'; }
        }
    }

    // ---------- full screen button ----------
    // Uses the browser Fullscreen API. If the browser does not support it
    // (for example iPhone Safari), the card is simply stretched over the page.
    var fsBtn = document.getElementById('sbFsBtn');

    function realFullscreenElement() {
        return document.fullscreenElement || document.webkitFullscreenElement || null;
    }

    function setFsLook(on) {
        box.classList.toggle('is-fs', on);
        document.body.classList.toggle('sb-noscroll', on);
        fsBtn.innerHTML = on
            ? '<i class="fa fa-compress"></i> <span>Exit full screen</span>'
            : '<i class="fa fa-expand"></i> <span>Full screen</span>';
        fsBtn.setAttribute('aria-label', on ? 'Exit full screen' : 'Show tracking in full screen');
    }

    function openFs() {
        setFsLook(true);
        try {
            if (box.requestFullscreen) {
                var p = box.requestFullscreen();
                if (p && p.catch) { p.catch(function () {}); }   // blocked: keep the stretched card
            } else if (box.webkitRequestFullscreen) {
                box.webkitRequestFullscreen();
            }
        } catch (e) { /* not supported: keep the stretched card */ }
    }

    function closeFs() {
        setFsLook(false);
        if (realFullscreenElement()) {
            if (document.exitFullscreen) { document.exitFullscreen(); }
            else if (document.webkitExitFullscreen) { document.webkitExitFullscreen(); }
        }
    }

    if (fsBtn) {
        fsBtn.addEventListener('click', function () {
            if (box.classList.contains('is-fs')) { closeFs(); } else { openFs(); }
        });
        // user pressed Esc in real full screen -> go back to normal look
        var onFsChange = function () {
            if (!realFullscreenElement() && box.classList.contains('is-fs')) { setFsLook(false); }
        };
        document.addEventListener('fullscreenchange', onFsChange);
        document.addEventListener('webkitfullscreenchange', onFsChange);
        // Esc also closes the stretched card (no real full screen)
        document.addEventListener('keydown', function (e) {
            if ((e.key === 'Escape' || e.key === 'Esc') && box.classList.contains('is-fs')) { closeFs(); }
        });
    }

    var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    // =================== ORDER mode ===================
    if (box.getAttribute('data-status')) {
        var status = box.getAttribute('data-status');
        var flightSeconds = parseInt(box.getAttribute('data-flight-seconds'), 10) || 120;
        var flyingSeconds = parseInt(box.getAttribute('data-flying-seconds'), 10) || 0;
        var statusUrl = box.getAttribute('data-status-url');
        var loadedAt = Date.now();

        var orderProgress = function () {
            if (status === 'Delivered') { return 1; }
            if (status !== 'Flying') { return 0; }
            var seconds = flyingSeconds + (Date.now() - loadedAt) / 1000;
            // stay just before the drop point until the admin marks it "Delivered"
            return Math.min(seconds / flightSeconds, 0.97);
        };

        if (status === 'Flying' && !reduceMotion) {
            var tick = function () {
                draw(orderProgress(), flightSeconds, false);
                window.requestAnimationFrame(tick);
            };
            window.requestAnimationFrame(tick);
        } else {
            draw(orderProgress(), flightSeconds, false);
        }

        // ask the server every 8 seconds if the status changed
        if (statusUrl && status !== 'Delivered' && status !== 'Cancelled' && window.fetch) {
            setInterval(function () {
                fetch(statusUrl, { credentials: 'same-origin' })
                    .then(function (r) { return r.json(); })
                    .then(function (data) {
                        if (data.status && data.status !== status) { window.location.reload(); }
                    })
                    .catch(function () { /* offline for a moment: try again next time */ });
            }, 8000);
        }
        return;
    }

    // =================== DEMO mode (home page) ===================
    var FLIGHT_MS = 14000;     // one demo flight = 14 seconds
    var PAUSE_MS = 2500;       // wait after "Delivered!" then restart
    var DEMO_SECONDS = 360;    // pretend the real flight takes 6 minutes

    // people who turn off animations see one still frame
    if (reduceMotion) {
        draw(0.55, DEMO_SECONDS, true);
        return;
    }

    var start = null;
    function frame(now) {
        if (start === null) { start = now; }
        var elapsed = now - start;
        if (elapsed > FLIGHT_MS + PAUSE_MS) { start = now; elapsed = 0; }
        var t = Math.min(elapsed / FLIGHT_MS, 1);
        if (t === 0) { t = 0.0001; }    // show "taking off" instead of "waiting"
        draw(t, DEMO_SECONDS, true);
        window.requestAnimationFrame(frame);
    }
    window.requestAnimationFrame(frame);
})();
