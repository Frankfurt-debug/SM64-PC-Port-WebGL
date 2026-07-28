# SM64 (PC Port) Web

    Enjoy this super cool port I guess

## Single-file build

`sm64-standalone.html` is the entire game in one 23 MB HTML file — the WASM is
embedded as base64 and handed to the Emscripten loader via `Module.wasmBinary`,
and the JS, styles, fonts and images are inlined too. Download it and open it
directly; it needs no web server and no network connection.

Regenerate it after changing any source file with:

    python3 build-standalone.py

Both the standalone build and `index.html` include on-screen touch controls
(dual sticks plus A/B/Z/L/R/Start) that appear automatically on touch devices.

<img src="images/SuperMario64.png" alt="Alt text" title="Optional title" width="250" height="100">

PC Port in the Web, this took a while to get, 
Nintendo please don't sue me😬

Enjoy it while you can, probably lmao

This one has more features than the dodo websites you see from other people, 

I got the source from this guy
https://augustberchelmann.com/mario/

I changed it a bit

<img src="screenshots/1.png" alt="Alt text" title="Menu">
<img src="screenshots/2.png" alt="Alt text" title="OtherMenu">
<img src="screenshots/3.png" alt="Alt text" title="Gameplay">
<img src="screenshots/4.png" alt="Alt text" title="OptionsPcPort">
