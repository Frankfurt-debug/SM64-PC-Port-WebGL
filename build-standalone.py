#!/usr/bin/env python3
"""Bundle the whole game into one self-contained HTML file.

The Emscripten loader honours Module['wasmBinary'], which short-circuits both
the fetch() and instantiateStreaming() paths, so the 16MB .wasm can be embedded
as base64 and handed over directly. Everything else the page needs (game JS,
styles, fonts, images, touch controls) is inlined too, leaving a single file
that runs from file:// with no server and no network.

Usage: python3 build-standalone.py [output.html]
"""

import base64
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT = os.path.join(ROOT, "sm64-standalone.html")


def read_text(relpath):
    with open(os.path.join(ROOT, relpath), encoding="utf-8") as fh:
        return fh.read()


def b64(relpath):
    with open(os.path.join(ROOT, relpath), "rb") as fh:
        return base64.b64encode(fh.read()).decode("ascii")


def wrap(text, width=1024):
    """Line-wrap base64 so the output file stays tractable for tools.

    atob() applies the HTML spec's forgiving-base64 decode, which strips ASCII
    whitespace, so the newlines are harmless at runtime.
    """
    return "\n".join(text[i:i + width] for i in range(0, len(text), width))


def js_safe(text):
    """Keep a literal </script> inside JS from closing the host <script> tag."""
    return text.replace("</script", r"<\/script")


def replace_once(text, old, new, what):
    if text.count(old) != 1:
        raise SystemExit(
            "build-standalone: expected exactly one occurrence of %s; "
            "source files changed, update the build script." % what
        )
    return text.replace(old, new)


def build_css():
    """Inline style.css, swapping its font/image URLs for data URIs."""
    css = read_text("style.css")
    css = replace_once(
        css,
        "url(fonts/Mario64.ttf)",
        "url(data:font/ttf;base64,%s)" % b64("fonts/Mario64.ttf"),
        "the Mario64 font URL",
    )
    css = replace_once(
        css,
        "url(fonts/Super-Mario-64-DS.ttf)",
        "url(data:font/ttf;base64,%s)" % b64("fonts/Super-Mario-64-DS.ttf"),
        "the Mario64DS font URL",
    )
    css = replace_once(
        css,
        'url("https://raw.githubusercontent.com/CoolAn127Gamer/SM64-PC-Port-Web'
        '/gh-pages/images/bg.jpg")',
        'url("data:image/jpeg;base64,%s")' % b64("images/bg.jpg"),
        "the remote background image URL",
    )
    return css


PAGE_CSS = """
      body, html {
        margin: 0;
        padding: 0;
        scrollbar-width: none;
      }
      ::-webkit-scrollbar {
        display: none;
      }
      #container {
        width: 100vw;
        height: 100vh;
        display: flex;
        align-items: center;
        justify-content: center;
      }
      canvas {
        width: 100vw;
        height: 100vh;
      }
      #controls {
        display: flex;
        align-items: right;
      }
      #controller {
        padding-left: 4em;
      }
      #logo {
        display: block;
        margin: 0 auto;
      }
      #loading {
        position: fixed;
        inset: 0;
        /* style.css sizes every div 1000x300; restate it so this fills the screen. */
        width: auto;
        height: auto;
        border-radius: 0;
        z-index: 2000;
        background: #000;
        color: #fff;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        font-family: "Mario64", Arial, sans-serif;
        text-align: center;
        gap: 1em;
        padding: 1em;
      }
      #loading.done {
        display: none;
      }
      #loadingText {
        font-size: 1.2em;
        color: #00d0ff;
      }
      #loadingNote {
        font-size: 0.8em;
        color: #888;
        max-width: 30em;
      }
      /* The instruction panels are a fixed 1000px wide, which scrolls sideways
         on a phone. Stack them and let them shrink instead. */
      @media (max-width: 1040px) {
        #controls,
        #controls div {
          width: auto;
          max-width: 100%;
          height: auto;
          padding: 0.5em;
          /* max-width applies to the content box by default, so the padding
             would still push these past the viewport. */
          box-sizing: border-box;
          /* The underscore separator is one long unbreakable run. */
          overflow-wrap: anywhere;
        }
        #controls {
          flex-direction: column;
        }
        #controller {
          padding-left: 0.5em;
        }
      }
"""


BODY_HTML = """
    <div id="loading">
      <img id="logo" src="LOGO_SRC" alt="Super Mario 64" width="250" height="100">
      <div id="loadingText">Loading&hellip;</div>
      <div id="loadingNote">
        Unpacking the game (about 16&nbsp;MB). This happens entirely on your
        device &mdash; no server, no network.
      </div>
    </div>

    <div id="controls">
      <div id="keyboard">
        <h1>Welcome</h1>
        <h3>Keyboard Controls (These Can be changed in game)</h3>
        <li>Movement: WASD</li>
        <li>A: L</li>
        <li>B: ,</li>
        <li>L: .</li>
        <li>R: Shift</li>
        <li>Z: K</li>
        <li>Start: Space</li>
        <li>C-stick: Arrow Keys</li>
        <h1>&nbsp;</h1>
      </div>
      <div id="controller">
        <h3>You can use a controller!</h3>
        <h4>On mobile? Touch controls appear automatically. Tap the &#127918;
          button (bottom-right) to show or hide them.</h4>
        <h4>You can save!</h4>
        <h4>Scroll down to hide these instructions and to start playing the game.</h4>
        <h4>Make sure to remember these keybinds.</h4>
        <h3>___________________________________________________________</h3>
        <h4>Press Alt + &uarr; to see instrctions again</h4>
      </div>
    </div>

    <div id="container">
      <canvas class="emscripten" id="canvas"></canvas>
    </div>

    <div id="touchControls" aria-hidden="true">
      <div class="tc-joystick" id="tcMove"><div class="tc-thumb" id="tcMoveThumb"></div></div>
      <div class="tc-joystick" id="tcCam"><div class="tc-thumb" id="tcCamThumb"></div></div>

      <button type="button" class="tc-btn tc-btn--l" id="tcL">L</button>
      <button type="button" class="tc-btn tc-btn--r" id="tcR">R</button>
      <button type="button" class="tc-btn tc-btn--start" id="tcStart">START</button>
      <button type="button" class="tc-btn tc-btn--z" id="tcZ">Z</button>
      <button type="button" class="tc-btn tc-btn--b" id="tcB">B</button>
      <button type="button" class="tc-btn tc-btn--a" id="tcA">A</button>
    </div>
    <div id="tcRotateHint">Rotate your device to landscape for the best experience &#128260;</div>
    <button type="button" id="tcToggle" aria-label="Toggle touch controls">&#127918;</button>
"""


BOOT_JS = """
      (function () {
        var loading = document.getElementById('loading');
        var loadingText = document.getElementById('loadingText');

        function fail(message) {
          loadingText.textContent = message;
          loadingText.style.color = '#ff5555';
        }

        function decodeBase64(text) {
          var binary = atob(text);
          var len = binary.length;
          var bytes = new Uint8Array(len);
          for (var i = 0; i < len; i++) bytes[i] = binary.charCodeAt(i);
          return bytes;
        }

        function boot() {
          var bytes;
          try {
            bytes = decodeBase64(document.getElementById('wasmB64').textContent);
          } catch (e) {
            fail('Could not unpack the game: ' + e.message);
            return;
          }

          window.Module = {
            // Set before the runtime starts, so it never fetches a .wasm file.
            wasmBinary: bytes,
            preRun: [],
            postRun: [],
            print: function () {
              console.log(Array.prototype.slice.call(arguments).join(' '));
            },
            printErr: function () {
              console.error(Array.prototype.slice.call(arguments).join(' '));
            },
            canvas: (function () {
              var canvas = document.getElementById('canvas');
              canvas.width = window.innerWidth;
              canvas.height = window.innerHeight;
              canvas.addEventListener('webglcontextlost', function (e) {
                alert('WebGL context lost. You will need to reload the page.');
                e.preventDefault();
              }, false);
              return canvas;
            })(),
            onRuntimeInitialized: function () {
              loading.classList.add('done');
            },
            setStatus: function (text) {}
          };

          loadingText.textContent = 'Starting the game\\u2026';

          var script = document.createElement('script');
          script.textContent = document.getElementById('gameSrc').textContent;
          document.body.appendChild(script);

          // The runtime hides the overlay itself; this is a backstop in case
          // onRuntimeInitialized never fires.
          setTimeout(function () { loading.classList.add('done'); }, 30000);
        }

        // Let the loading screen paint before the synchronous decode blocks.
        requestAnimationFrame(function () { setTimeout(boot, 0); });
      })();
"""


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT

    logo_src = "data:image/png;base64," + b64("images/SuperMario64.png")
    body = BODY_HTML.replace("LOGO_SRC", logo_src)

    html = """<!doctype html>
<html lang="en-us">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no, viewport-fit=cover">
    <title>Super Mario 64 PC Web! &#127913;</title>
    <link rel="icon" type="image/x-icon" href="data:image/x-icon;base64,{favicon}">
    <style>{site_css}</style>
    <style>{touch_css}</style>
    <style>{page_css}</style>
  </head>
  <body>
{body}
    <script id="wasmB64" type="text/plain">
{wasm_b64}
    </script>
    <script id="gameSrc" type="text/plain">
{game_js}
    </script>
    <script>{boot_js}</script>
    <script>{touch_js}</script>
  </body>
</html>
""".format(
        favicon=b64("images/favicon.ico"),
        site_css=build_css(),
        touch_css=read_text("touch-controls.css"),
        page_css=PAGE_CSS,
        body=body,
        wasm_b64=wrap(b64("game/sm64.us.f3dex2e.wasm")),
        game_js=js_safe(read_text("game/sm64.us.f3dex2e.js")),
        boot_js=BOOT_JS,
        touch_js=js_safe(read_text("touch-controls.js")),
    )

    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(html)

    print("wrote %s (%.1f MB)" % (out_path, os.path.getsize(out_path) / 1e6))


if __name__ == "__main__":
    main()
