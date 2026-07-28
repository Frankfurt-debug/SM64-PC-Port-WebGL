(function () {
  var KEY_INFO = {
    KeyW: { key: 'w', code: 'KeyW', keyCode: 87 },
    KeyA: { key: 'a', code: 'KeyA', keyCode: 65 },
    KeyS: { key: 's', code: 'KeyS', keyCode: 83 },
    KeyD: { key: 'd', code: 'KeyD', keyCode: 68 },
    KeyL: { key: 'l', code: 'KeyL', keyCode: 76 },
    KeyK: { key: 'k', code: 'KeyK', keyCode: 75 },
    Comma: { key: ',', code: 'Comma', keyCode: 188 },
    Period: { key: '.', code: 'Period', keyCode: 190 },
    ShiftLeft: { key: 'Shift', code: 'ShiftLeft', keyCode: 16 },
    Space: { key: ' ', code: 'Space', keyCode: 32 },
    ArrowUp: { key: 'ArrowUp', code: 'ArrowUp', keyCode: 38 },
    ArrowDown: { key: 'ArrowDown', code: 'ArrowDown', keyCode: 40 },
    ArrowLeft: { key: 'ArrowLeft', code: 'ArrowLeft', keyCode: 37 },
    ArrowRight: { key: 'ArrowRight', code: 'ArrowRight', keyCode: 39 }
  };

  // The game reads e.key/e.code/e.keyCode/e.which straight off the native
  // KeyboardEvent, so synthetic events must carry all of them to be recognized
  // by the same bindings a real keyboard would trigger (see sm64config.txt).
  function dispatchKey(type, code) {
    var info = KEY_INFO[code];
    if (!info) return;
    var evt = new KeyboardEvent(type, {
      key: info.key,
      code: info.code,
      bubbles: true,
      cancelable: true
    });
    try {
      Object.defineProperty(evt, 'keyCode', { get: function () { return info.keyCode; } });
      Object.defineProperty(evt, 'which', { get: function () { return info.keyCode; } });
    } catch (e) {}
    document.dispatchEvent(evt);
  }

  function bindJoystick(zoneEl, thumbEl, keymap) {
    var touchId = null;
    var originX = 0;
    var originY = 0;
    var maxDist = 45;
    var pressed = {};

    function updateDirection(dx, dy, dist) {
      var want = {};
      var threshold = maxDist * 0.35;
      if (dist > threshold) {
        var nx = dx / dist;
        var ny = dy / dist;
        if (nx > 0.35) want.right = true;
        if (nx < -0.35) want.left = true;
        if (ny > 0.35) want.down = true;
        if (ny < -0.35) want.up = true;
      }
      for (var dir in pressed) {
        if (pressed[dir] && !want[dir]) {
          dispatchKey('keyup', keymap[dir]);
          pressed[dir] = false;
        }
      }
      for (var dir2 in want) {
        if (!pressed[dir2]) {
          dispatchKey('keydown', keymap[dir2]);
          pressed[dir2] = true;
        }
      }
    }

    function releaseAll() {
      for (var dir in pressed) {
        if (pressed[dir]) {
          dispatchKey('keyup', keymap[dir]);
          pressed[dir] = false;
        }
      }
      thumbEl.style.transform = 'translate(-50%, -50%)';
    }

    function onStart(e) {
      if (touchId !== null) return;
      var t = e.changedTouches[0];
      touchId = t.identifier;
      var rect = zoneEl.getBoundingClientRect();
      originX = rect.left + rect.width / 2;
      originY = rect.top + rect.height / 2;
      maxDist = rect.width / 2 - 6;
      e.preventDefault();
    }

    function onMove(e) {
      for (var i = 0; i < e.changedTouches.length; i++) {
        var t = e.changedTouches[i];
        if (t.identifier !== touchId) continue;
        e.preventDefault();
        var dx = t.clientX - originX;
        var dy = t.clientY - originY;
        var dist = Math.hypot(dx, dy);
        var clamped = Math.min(dist, maxDist);
        if (dist > 0) {
          dx = (dx / dist) * clamped;
          dy = (dy / dist) * clamped;
        }
        thumbEl.style.transform = 'translate(calc(-50% + ' + dx + 'px), calc(-50% + ' + dy + 'px))';
        updateDirection(dx, dy, clamped);
      }
    }

    function onEnd(e) {
      for (var i = 0; i < e.changedTouches.length; i++) {
        var t = e.changedTouches[i];
        if (t.identifier !== touchId) continue;
        touchId = null;
        releaseAll();
      }
    }

    zoneEl.addEventListener('touchstart', onStart, { passive: false });
    zoneEl.addEventListener('touchmove', onMove, { passive: false });
    zoneEl.addEventListener('touchend', onEnd, { passive: false });
    zoneEl.addEventListener('touchcancel', onEnd, { passive: false });
  }

  function bindButton(el, code) {
    var active = false;
    function press(e) {
      e.preventDefault();
      if (active) return;
      active = true;
      el.classList.add('active');
      dispatchKey('keydown', code);
    }
    function release(e) {
      if (e) e.preventDefault();
      if (!active) return;
      active = false;
      el.classList.remove('active');
      dispatchKey('keyup', code);
    }
    el.addEventListener('touchstart', press, { passive: false });
    el.addEventListener('touchend', release, { passive: false });
    el.addEventListener('touchcancel', release, { passive: false });
  }

  function isTouchCapable() {
    return (
      'ontouchstart' in window ||
      navigator.maxTouchPoints > 0 ||
      (window.matchMedia && window.matchMedia('(pointer: coarse)').matches)
    );
  }

  function init() {
    var root = document.getElementById('touchControls');
    var toggle = document.getElementById('tcToggle');
    var rotateHint = document.getElementById('tcRotateHint');
    if (!root || !toggle) return;

    bindJoystick(document.getElementById('tcMove'), document.getElementById('tcMoveThumb'), {
      up: 'KeyW', down: 'KeyS', left: 'KeyA', right: 'KeyD'
    });
    bindJoystick(document.getElementById('tcCam'), document.getElementById('tcCamThumb'), {
      up: 'ArrowUp', down: 'ArrowDown', left: 'ArrowLeft', right: 'ArrowRight'
    });

    bindButton(document.getElementById('tcA'), 'KeyL');
    bindButton(document.getElementById('tcB'), 'Comma');
    bindButton(document.getElementById('tcZ'), 'KeyK');
    bindButton(document.getElementById('tcL'), 'Period');
    bindButton(document.getElementById('tcR'), 'ShiftLeft');
    bindButton(document.getElementById('tcStart'), 'Space');

    var STORAGE_KEY = 'sm64TouchControlsHidden';

    function setVisible(visible) {
      root.classList.toggle('active', visible);
      if (rotateHint) rotateHint.classList.toggle('touch-active', visible);
      toggle.textContent = visible ? '✕' : '🎮';
      toggle.setAttribute('aria-label', visible ? 'Hide touch controls' : 'Show touch controls');
      try { localStorage.setItem(STORAGE_KEY, visible ? '0' : '1'); } catch (e) {}
    }

    var stored = null;
    try { stored = localStorage.getItem(STORAGE_KEY); } catch (e) {}
    var shouldShow = stored === null ? isTouchCapable() : stored !== '1';
    setVisible(shouldShow);

    toggle.addEventListener('click', function () {
      var goingVisible = !root.classList.contains('active');
      setVisible(goingVisible);
      if (goingVisible && document.documentElement.requestFullscreen) {
        document.documentElement.requestFullscreen().catch(function () {});
      }
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
