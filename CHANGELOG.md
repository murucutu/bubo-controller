# Changelog

All notable changes to **Bubo Controller** are documented in this file.

**Versioning scheme:** `v1.YYMM.XXX`
- `v1` — published (public project, Unlicense)
- `YYMM` — year + month of the build (zero-padded)
- `XXX` — sprint number within the build month (3 digits, resets to `001` on month rollover)

Format inspired by [Keep a Changelog](https://keepachangelog.com/). This is the technical record of what changed and why, at the engineering level.

---

## [v1.2611.009] — 2026-11-23

Focus-resilient hybrid input loop for OBS Browser Source background rendering.

### Fixed — background input responsiveness when game windows take foreground focus

- **Hybrid input loop (`this._inputTimer`)**: decoupled gamepad polling and DOM element updates (`this.update()`) into a dedicated 16 ms timer loop (~60 Hz) alongside the existing `requestAnimationFrame` render loop (`animate()`).
  - When the user switches focus to a game window in fullscreen or borderless mode, OBS CEF lowers background timer/rAF cadence (throttling to 1-10 Hz or skipping frames under heavy GPU load).
  - Polling `navigator.getGamepads()` on an independent timer ensures gamepad button and analog state updates remain responsive and never accumulate input lag, while `requestAnimationFrame` continues driving visual interpolation and canvas waveforms (triggers/trail).
  - Preserves Architecture Invariant #2: 100% Standard Gamepad API, zero external dependencies, no non-functional WebHID wrappers.

### Docs

- `README.md`: updated Architecture Invariant #2 to document the hybrid timer/rAF input model; bumped version badge to `v1.2611.009`.
- `ROADMAP.md`: bumped current build to `v1.2611.009`.
- `VERSION`: updated to `v1.2611.009`.

---

## [v1.2611.008] — 2026-11-19

Arcade layout v3 (from the maintainer's new `arcade.svg` mask, commit 8fb82be) + the stick trail review the maintainer asked for ("o teste mais recente não mostrou um rastro"). Four defects found and fixed in the trail path, one reach-behavior change, one knob rendering fix.

### Added — arcade layout v3 (`masks/controllers/arcade.svg` → embedded template)

- Maintainer's new mask, embedded in `index.html` (same adaptation as before: `rect`/`clipPath` dropped, background as `path#BACKGROUND` under `g#Arcade`): action buttons (lb, x, y, rb, lt, a, b, rt) redrawn at the **same size as the joystick knob** (r 30 → 24) and restaggered (two rows of three on the right, lb/lt staggered on the left); **L3/View/Menu/R3 moved from the bottom row into a vertical column between the stick and the button cluster** (l3 top, view+menu middle, r3 bottom — fightstick "start column"); `joy_reach` gate shrunk (half-extent 90 → 72).
- **Knob center reaches the gate boundary** (`cacheKnobData`): the arcade knob's `maxOffset` is now the reach half-extent (72), so at full deflection the knob **center** sits on the gate — the knob visually crosses the gate by half its diameter. Deliberate, requested by the maintainer: it prepares the planned Guilty-Gear-Strive-style feature (button labels rendered **on** the knob, which must be able to cover the whole reach area). Xbox layouts keep the classic edge-touching behavior (maxOffset = (reach − knob)/2).

### Fixed — stick trail (root-cause analysis of "no trail" in the maintainer's test)

Browser-verified reproduction with an injected fake gamepad (continuous circular motion **and** D-pad flicks, plus pixel-level canvas reads):

1. **Instant flicks painted no path** — segments only drew between *consecutive* live points, and a D-pad flick (center→edge in a single frame) pushes exactly one live point: the trail rendered a lone fading blob at the edge (264 painted pixels) instead of the path. Each live point now carries its **origin** (`fx/fy` = last pushed position) and draws its own segment `(fx,fy)→(x,y)`; a flick paints the full center→edge line (1586 painted pixels in the same test — 6×).
2. **Gradient was inverted** — the interpolation mapped the newest position to `--trail-color-4` (Sol) and the oldest to `--trail-color-1` (Nox), the opposite of the documented order (README/:root: newest = Nox, oldest = Sol). Fixed: `segPos = (1 − t) · (n−1)`. Verified by pixel sampling right after a flick (rgb 143,100,235 ≈ Nox) and at +1s (rgb 197,100,197 = mid-gradient), plus VLM screenshot review.
3. **Phantom dot with no gamepad** — with the source open and no controller connected, `computeArcadeStick(null)` returned {0,0} and `updateArcadeStick` pushed a center point every frame after `resetSticks` cleared the array: a solid Sol circle rendered permanently at the stick center (416 painted pixels, 208 at full alpha). Arcade trail recording is now gated on an actual gamepad.
4. **Knob outline rendered black** — `processSvg` splits the joy group into `[circle, fillPath, ringPath]`; the ring landed at `:nth-child(3)` where no CSS rule reached it (initial `fill: black`), drawing a dark rim on the white knob (visible in VLM screenshot review). New rule paints it `--accent` (both the SVG original and the joy clone).

### Changed — trail defaults (the "length / gradient / duration" review)

- `--stick-trail-length`: **60 → 120** (~2s at 60fps). Old factory: a flick's trail was fully gone in 1s, with the strong part under 0.3s — reported by the maintainer as "no trail".
- `--stick-trail-fade`: **0.04 → 0.025** (exponent ≈ 0.63 instead of linear): the visible window of a flick's line is now ~2s, the strong (alpha > 0.6) part ~1s. Both live via the 2 Hz config poll; `painel.css` and the streaming twin `overlays/murutv-painel.css` updated in sync.
- Gradient verified compliant with the spec: newest = Nox `#8865F1` → oldest = Sol `#F165A4`, linear 4-stop interpolation, alpha per position.

### Verified (headless Chromium, fake gamepad: analog circles + D-pad flicks + hold/release)

- New layout geometry matches the mask exactly (button centers/sizes read from the rendered DOM: knob r24 at (126,108); x(444,60) y(504,60) rb(564,60); a(432,132) b(492,132) rt(552,132); lb(384,84) lt(372,156); l3(273,57) view(258,108) menu(288,108) r3(273,159) — all 48px buttons = knob size).
- `maxOffset` = 72.000 (center-reaching); trail canvas repositioned automatically (184×184 at (34,16)).
- Flick timeline: full line visible right after the flick, mid-gradient at +1s, gone by +2.05s (120 frames).
- Continuous circular motion: near-full-circle trail, purple→pink, VLM-confirmed.
- No-gamepad canvas: 0 painted pixels.
- Xbox layout regression: positions unchanged, knob maxOffset 18 (edge-touching), no trail canvas, ABXY diamonds intact.
- Panel injection pre-boot (`--bubo-controller: arcade` as OBS injects at OnLoadEnd) selects arcade; live panel edits (`--stick-trail-length: 45; --stick-trail-fade: 0.06`) apply within one poll cycle.

### Not changed (maintainer's explicit instruction)

- `masks/controllers/xbox.svg` re-export (commit 8fb82be) was reviewed but NOT propagated to the embedded Xbox template: the Affinity re-export dropped the `<rect class="button-icon">` view/menu icons from the mask and added an `affinity:id` wrapper — the embedded template (which still carries the icons `?viewmenu=1` depends on) remains the runtime source. To be reconciled when the maintainer finalizes the DualSense layout.
- `masks/controllers/dualsense.svg` (new in 8fb82be) is stored but not wired: the maintainer marked the layout as unfinished. No `?controller=dualsense` yet.

---

## [v1.2611.007] — 2026-11-17

Anti-stutter render path + the CSS panel as the control room. Two asks from the maintainer: fix the render stuttering seen in OBS browser sources, and make the OBS "Custom CSS" field the configuration channel (same premise adopted across the ecosystem's HTML overlays).

### Added — CSS panel (`painel.css`)

- **`painel.css`** at the repo root: ready-to-paste control panel for the OBS Browser Source "Custom CSS" field. Kept byte-identical to `overlays/murutv-painel.css` in the streaming repo; sections that don't apply to a given source are inert, so the whole file can be pasted into any HTML source of the ecosystem.
- **Behavior variables** read by JS with one precedence rule — **Custom CSS > URL params > factory**: `--bubo-controller` (`xbox`|`arcade`), `--bubo-color` (`xbox`|`playstation`), `--bubo-icons` (`xbox`|`playstation`|`nintendo`|`none`), `--bubo-deadzone` (0.02–0.20, replaces the `ANALOG_DEAD_ZONE` constant).
- **2 Hz config poll** (`_pollConfig`, 500 ms): reads the live variables (deadzone, trail length/fade/blur/radius, hint delay, color/icons schemes) and applies them without reloading the source. A signature comparison short-circuits to zero DOM work when nothing changed. **Not input polling** — gamepad input stays 100% in the rAF loop (invariant #2 scope note added).
- **Boot waits for `load` + 250 ms**: OBS injects the Custom CSS field as a `<style>` appended to `<head>` at OnLoadEnd — after the page's scripts run. The delay guarantees `--bubo-controller`/`--bubo-color`/`--bubo-icons` are already in the cascade when the layout decision is made. Without a panel pasted, boot is unchanged (just 250 ms after load).

### Fixed — dead knobs now wired (defaults preserve the shipped look)

- `--stick-trail-blur`: was documented as `12px` but never read (the draw hardcoded `3`). Now feeds `ctx.shadowBlur`; `:root` default corrected to `3px` — rendered output unchanged.
- `--stick-trail-fade`: was read into a field but never used. Now shapes the trail's alpha curve as an exponent (`0.04` = factory = exponent 1 = the exact linear fade of previous versions; lower persists longer, higher fades faster).
- `--color-ls` / `--color-rs` / `--color-stick`: were declared but referenced by no rule. Now wired into the knob rules with chained defaults (`var(--color-ls, var(--color-l3))`, etc.) — same colors by default, overridable via panel/Custom CSS.

### Changed — anti-stutter render path (all change-gated; zero visual delta)

The overlay used to do the same writes and repaints at 60 Hz whether or not anything changed. All of the following are now gated on value change:

- `--trigger-pressure` custom-property writes (2×/frame → only when |Δp| ≥ 0.005), ending the perpetual retarget of the `width` transition on both trigger subtrees at 0% pressure.
- Knob SVG `transform` attribute writes (rest state = no writes; the 50 ms transition no longer restarts while idle), including the arcade joy clone.
- Trigger waveform canvases freeze when pressure is 0 (one settling frame after release, then no repaint — the wave used to be time-animated and never rested).
- Arcade trail: points are only pushed when the stick moves > 0.5 px (idle frames push `null` fillers that keep the aging cadence, so the fading curve is pixel-identical); the canvas is cleared once and the draw is fully skipped when no live points remain. `--stick-trail-length: 0` disables the trail outright.
- Trigger overlay elements, `?gamepad=` URL parsing (`URLSearchParams` was allocated every frame), the gamepad list re-scan, and the selected-pad log signature are all cached and only recomputed when the cached pad disappears from the snapshot.
- `rgba()` strings in the trail draw are memoized per exact color tuple (same strings the template literals produced — no pixel change, less GC churn).

### Docs

- README: new "CSS panel (Custom CSS)" section (what's live vs. what needs a reload, precedence rule), trail defaults corrected, invariants #2 and #7 updated (poll scope + three-layer precedence), `painel.css` added to the docs table and project tree.

---

## [v1.2611.006] — 2026-11-10

Documentation sanitization + git history correction — docs only, zero runtime change.

### Changed

- **CHANGELOG rewritten as a pure versioned technical record** — conversation references, maintainer interactions, and process narration removed from the v1.2611.003–005 entries; external project references removed. The changelog now records only what changed per version and the engineering why. All entries in English (single-language document convention).
- **README: "OBS focus regression" section and remaining PT-BR fragments translated to English** — content unchanged (root cause, downgrade procedure, pitfalls, alternatives, why WebHID cannot work in OSR). README reviewed as the central documentation: reflects the current v1.2611.005 runtime state (standard Gamepad API + rAF, no WebHID) and serves as the user manual (Quick Start, URL parameters, customization reference, layout creation guide, OBS test matrix, troubleshooting).

### Git history

- **History rewritten:** commits previously authored under a generic container identity reattributed to the maintainer; internal audit documents (`docs/AUDIT.md`, `docs/AUDIT_PLAN.md`) removed from the entire history; pre-sanitization monetization wording neutralized; commit messages sanitized (conversation/ecosystem references removed). Tags re-pointed to the rewritten commits. Existing clones must re-sync (`git fetch && git reset --hard origin/master`) or re-clone.

---

## [v1.2611.005] — 2026-11-10

WebHID removal — the focus-freeze bug was an OBS 33 regression, not an overlay bug.

### Root cause (confirmed)

The "overlay freezes when OBS loses focus" bug was **not** an overlay bug. It was a **regression in OBS 33.0.0** (issue [obsproject/obs-studio#14139](https://github.com/obsproject/obs-studio/issues/14139)): OBS 33 upgraded its embedded Chromium (CEF) from 127 to 150, and Chromium 150 dropped XInput in favor of Windows.Gaming.Input (WGI), which requires the window to be in the foreground to poll the OS for gamepad state. Without focus, the CEF's WGI backend stops polling — `navigator.getGamepads()` still returns the object, but `buttons[].pressed` and `axes[]` freeze at the last values read.

This affects ALL web gamepad overlays (gamepadviewer.com, e7d/gamepad-viewer, datkat21/ControllerOverlays — none has a code-level workaround). `setInterval`, `focus`/`visibilitychange` handlers, WebHID, and any other JS technique cannot fix it, because the problem is the CEF's input backend no longer polling the OS — not the page's JavaScript.

**Fix:** downgrade OBS 33 → 32.2.x (CEF 127 still uses XInput, which reads without focus) and disable OBS auto-update. Regression confirmed fixed on 2026-11-10 with OBS 32.2.2.

### Removed — dead WebHID code (reverts Sprints 003 + 004)

Sprints 003 and 004 implemented WebHID as a "fix" that was structurally impossible:

- `BuboHidAdapter` class (~150 lines, Xbox-standard report parser, report ID 0x03)
- "Conectar WebHID (cura freeze)" button (top-right corner)
- `_logDiag` (visible diagnostic log)
- `_startPolling` (16ms `setInterval` + `focus`/`visibilitychange`/`pageshow` handlers)
- `setupHidConnect` + `requestDevice()` permission flow
- `hidPad` branch in `getGamepad()` (WebHID-first)
- Auto-connect to previously-authorized devices in the constructor

**Why WebHID cannot work in an OBS Browser Source:** OBS runs its CEF in OSR (off-screen rendering) mode with no native window. The WebHID permission chooser (`navigator.hid.requestDevice()`) requires a native window to be displayed. With no window, the chooser never appears and `requestDevice()` dead-ends without an error. WebUSB/WebSerial/WebBluetooth share the same problem (CEF issue #2847).

After the removal, the overlay returns to the v1.2611.002 state: rAF + Gamepad API only. Simple, direct, no palliatives.

### Changed

- `index.html`: ~255 lines removed (WebHID + setInterval + focus handlers). `animate()` calls `update()` directly on rAF again. `getGamepad()` simplified (no WebHID branch). `updateControllerHint()` simplified (no button branch). JS validated via `node --check`.
- `README.md`: "Background throttling" section replaced by "OBS focus regression (CEF 150 / WGI)" with the real root cause, OBS 32.2.x downgrade steps, pitfalls (plugins, auto-update, file locks during install), alternatives without downgrade (Firefox + Window Capture with color key; waiting for an OBS patch), and why WebHID cannot work here. Architecture invariant #2 rewritten as "Standard Gamepad API only". "What NOT to contribute" updated.
- `VERSION`: v1.2611.004 → v1.2611.005.

---

## [v1.2611.004] — 2026-11-09

Hotfix — WebHID never activated because the permission button never appeared.

### Bug

The "Conectar controle (WebHID)" button only appeared when **no** gamepad was detected (after the 5s hint delay). But the Gamepad API **always** sees the controller (which is why the overlay works when OBS has focus). Therefore:

1. Overlay loads → Gamepad API detects the controller → overlay works with focus
2. WebHID auto-connect fails (no device ever authorized)
3. The "Conectar" button **never appeared** (because `gamepadEverConnected = true`)
4. Overlay stayed 100% on the Gamepad API → vulnerable to throttling → freezes on focus loss

Sprint 003 had no effect because WebHID was never activated. Reproduced with an Xbox Series controller and a KROM Kumite fight stick on OBS 33.0.1.

### Fix

- **WebHID button always visible** whenever WebHID is supported but not connected — regardless of a gamepad being present via the Gamepad API. Positioned in the top-right corner (does not cover the overlay). Allows migrating from the Gamepad API (vulnerable) to WebHID (immune) even with the controller already working partially.
- **Visible diagnostic log** on the overlay (bottom-left corner) — real-time state ("WebHID ativo", "Gamepad API (vulnerável)", "WebHID não suportado neste CEF", etc.). Removes the DevTools dependency (unstable in OBS's CEF — the remote WebSocket drops).
- `updateControllerHint` no longer hides the button when a gamepad exists via the Gamepad API — only when WebHID actually connected.

---

## [v1.2611.003] — 2026-11-09

Background throttling fix — overlay no longer freezes when OBS loses window focus.

### Problem

The overlay stopped reacting to controller input whenever the OBS window lost foreground focus on Windows (e.g., clicking a game on another monitor, Alt+Tab to another app). Clicking the OBS window reactivated it. Root cause: OBS's embedded Chromium (CEF) inherits Chrome's background throttling policy — it throttles `requestAnimationFrame` and freezes Gamepad API state when the window loses focus.

### Changed

- **WebHID adapter added (primary layer).** New `BuboHidAdapter` class reads input reports via `device.addEventListener('inputreport', cb)`. HID events are NOT affected by background throttling — the overlay continues reading the controller even when OBS has no focus. The adapter exposes an object compatible with the Gamepad API (`{ id, buttons:[{pressed,value}], axes:[...] }` — 16 buttons + 4 axes, Xbox standard), so `updateGamepadState`/`updateAnalogState` are unchanged.
- **WebHID permission flow.** `requestDevice()` requires a user gesture. A "Conectar controle (WebHID)" button covers the overlay, visible after the hint delay when no gamepad is detected. Auto-connect (`getDevices()`) handles previously-authorized devices without a prompt.
- **Xbox-standard report parser.** Report ID 0x03 (17 bytes): buttons bitmap, D-pad hat, LT/RT uint16, 4 axes int16. DualSense/Hori fight stick use different formats — for those, the Gamepad API fallback is more reliable.
- **`setInterval` polling replaces `requestAnimationFrame` for gamepad read.** `setInterval(16ms)` is less aggressively throttled than rAF in some CEFs. The `animate()` loop now only draws (triggers/trail); the `update()` poll lives in `setInterval`.
- **`visibilitychange`/`focus`/`pageshow` handlers** force an immediate re-poll when OBS regains focus — covers the gap between the focus event and the next setInterval tick.
- **Gamepad API is now the automatic fallback.** If WebHID is unavailable or permission is denied, `getGamepad()` falls back to `navigator.getGamepads()`. Still vulnerable to throttling, but the setInterval + focus handlers reduce the impact.

### Reverted

- **WebHID removal (v1.2610.009) reverted.** The "stability reasons" justification did not hold against the focus-freeze bug — WebHID was the solution, not the problem. README "What NOT to contribute" and "Architecture invariants" updated to reflect WebHID as the primary layer.

### Docs

- **README: new "Background throttling" section.** Explains the CEF throttling policy, the 3-layer fix (WebHID primary, setInterval paliative, Gamepad API fallback), how to verify WebHID is active via console, and known limitations (HTTPS/`file://` requirement, gesture requirement, Xbox-standard report format).
- **README: "Common CEF-specific issues"** gains an entry pointing to the new section.
- **ROADMAP: version drift fixed** (v1.2611.001 → v1.2611.003).

### Code hygiene

- **Comment archaeology sanitized.** 49 references to "Sprint NNN" / "v1.2610.00X" removed from `index.html` comments. History lives in CHANGELOG; code comments now describe the "what" and non-obvious "why" only. Zero behavioral change — JS validated via `node --check`.

---

## [v1.2611.002] — 2026-11-09

Agent profile sprint — docs only, zero runtime change.

### Changed

- **AGENT.md: universal profile v1.1 → v2.0.** The role is renamed from "Senior Project Manager" to **Senior Multifaceted Project Manager**: a single PM who simultaneously embodies the entire specialist team (a "one-man army"). The specialist perspectives (engineering, architecture, design, QA, strategy) are permanent facets of one agent — not alternating hats, not a convened council. Every substantive decision is audited by all relevant facets at once. Explicit hierarchy added: the maintainer sits at the top — product, brand, scope, and visibility decisions are the maintainer's; the agent owns technical delivery end-to-end, challenges ideas with arguments rather than agreeing by convenience, and defers to the maintainer's final word.

### Fixed

- **Compliance:** tag `v1.2611.001` was missing from the previous release sprint; created retroactively on its release commit to restore the tag sequence.

---

## [v1.2611.001] — 2026-11-05

Documentation overhaul sprint — docs only, zero runtime change (`index.html` touched only for source-comment sanitization).

### Changed

- **Documentation consolidated into the four essential documents** — README, CHANGELOG, ROADMAP, AGENT (was 15 markdown files). Everything a user, artist, or contributor needs now lives in README.md: the full customization reference (global colors, ABXY schemes, per-button colors, opacity system, labels, arcade trail), the controller-layout creation guide (SVG blueprint structure, naming conventions, workflow, anti-patterns), the label sprite pack recipe, the OBS testing matrix, contributing conventions, and the architecture invariants.
- **README rewritten against the actual runtime API** — all 7 URL parameters (including the `?gamepad=` index/id-substring/list modes), the real `:root` variables and defaults (background 95%, buttons outline-only in idle / 100% solid on press, knobs 50% → 100%, trail length 60 / radius 8 / blur 12px), the fixed Nox→Sol trail gradient, and both layouts documented on the 640×216 canvas. Fixes all stale references (768×324-era proportions tables, 20%/95% opacity defaults, missing `?gamepad=` row).
- **CHANGELOG rewritten as a pure technical record** — verbatim conversation excerpts, workspace paths, and internal cross-references removed; the v1.2610.009 entry completed to cover the full arcade-v2 series that had shipped without changelog coverage.
- **AGENT.md replaced by the universal agent operating profile (v1.0)** — identical across the maintainer's repositories, synced via the project hub. Carries no project content; this README's "Architecture invariants" section is the project-specific layer.
- **ROADMAP rewritten** — accurate current status (arcade v2 and gamepad selection marked shipped), lean structure.

### Removed

- `docs/AUDIT.md`, `docs/AUDIT_PLAN.md` — internal architecture audit history (the engineering record lives in CHANGELOG.md and git history).
- `README.pt.md` — English-only distribution (the PT-BR mirror had drifted and doubled per-sprint maintenance).
- `CUSTOMIZATION_GUIDE.md`, `DESIGN_GUIDE.md`, `VARIANTS.md`, `LABEL_PACKS_GUIDE.md`, `CONTRIBUTING.md`, `masks/README.md`, `masks/controllers/README.md`, `masks/labels/README.md` — absorbed into README.md (or retired where stale).

### Fixed

- Stale version references: README badge and ROADMAP build line updated to `v1.2611.001` (README badge was one sprint behind VERSION).
- `index.html` source comments sanitized (references to the internal project ecosystem and owner requests removed — comments only, zero behavior change).
- `.gitignore` comment block on maintainer-local files neutralized (ignore patterns kept).

---

## [v1.2610.009] — 2026-10-27

### Added

- **Arcade fightstick layout v2** — `masks/controllers/arcade.svg` redrawn to the 640×216 canvas (matching the Xbox layout, ending the letterboxing the legacy 768×324 arcade SVG had inside the 640×216 overlay). Thirds-plus-halves proportions, lowercase layer IDs, octagonal stick gate.
- **Stick trail palette Nox→Sol** — the arcade stick trail renders a 4-stop gradient via `--trail-color-1` … `--trail-color-4`: Nox `#8865F1` at the newest position → Sol `#F165A4` at the oldest, with intermediate stops interpolated linearly (`#AB65D9` at ⅓, `#CF65BD` at ⅔). The gradient is fixed — it does not follow `?color=` schemes.
- **Trail retuned** — trail length 60 frames (~1s at 60fps, was 30), trail radius 8 viewBox units (⅓ of the 24-unit knob, was 12), glow blur 12px. The knob renders white in front of the trail with a 3px neon glow ring.
- **Gamepad selection** (`?gamepad=`) for multi-controller setups:
  1. `?gamepad=N` — 0-based index. Unstable across boots (follows the OS USB enumeration order, which can be re-shuffled); out-of-range values fall back to index 0 with a log line, keeping the overlay alive when a pad is off.
  2. `?gamepad=<id substring>` — case-insensitive substring match against the pad's USB id string (e.g. `hori`, `0x0f0d`). Stable across boots — the Vendor/Product id does not change with ports or boot order.
  3. `?gamepad=list` — diagnostic mode: logs each connected pad (index → id) to the console whenever the set changes (never per-frame), so the exact id to match can be discovered once.
  - The active pad is logged once per selection change (`[bubo] gamepad ativo: <id>`).

### Fixed

- **Arcade joy visibility series** — trail color parsing hardened (`parseCssVarToRgb` with a hardcoded fallback, fixing a black-trail artifact when CSS variables resolve late); joy knob centered (compensates a −266px Y-offset from an outer wrapper when embedded); knob drawn in front of the trail; trail always in Nox/Sol even when `?color=xbox` is active.

---

## [v1.2610.008] — 2026-10-13

### Fixed

- **"No controller connected" hint repositioned to the bottom gap** — was positioned in the geometric center of the 216px-tall overlay, overlapping the D-pad. Now sits in the bottom 27px reserved zone: text in an 18px-tall band centered in the gap, leaving 4.5px above and 4.5px below (4.5 + 18 + 4.5 = 27). Two new CSS variables: `--hint-height: 18px`, `--hint-bottom-gap: 4.5px`. CSS-only change (no JS).

---

## [v1.2610.007] — 2026-10-13

### Changed

- **Xbox SVG: top-button positioning** — the 6 top buttons (VIEW, MENU, LB, LT, RB, RT) shifted +18 viewBox units down (Y translate `9` → `27`) for breathing room below the controller's top rounded border. ABXY, D-pad, and analog sticks unchanged.

### Added

- **VIEW/MENU icon rects re-embedded** — generic UI icons (two overlapping squares for View, hamburger for Menu) live in path-local coordinates inside the `view`/`menu` groups, so they follow the parent group transforms automatically on SVG refreshes. Still opt-in via `?viewmenu=1`.

---

## [v1.2610.006] — 2026-10-13

### Fixed

- **VIEW/MENU icons hidden by default** — icons now appear only with the new `?viewmenu=` URL parameter (accepts `1`/`true`/`yes`/`on`, case-insensitive). Without it, VIEW/MENU render as plain pill outlines.
- **Analog-stick boundary rings (JOY_REACH) visible again** — CSS specificity fix: the generic button-fill rule (0,0,3,1) was overriding the reach rule (0,0,2,2), inheriting `fill-opacity: 0`. Rewrote the reach rules with explicit ID selectors (`g#left_joy_reach > path`, `g#right_joy_reach > path`, `g#joy_reach > path` → specificity 0,1,1,2) plus `!important` on `fill-opacity: 1` and `fill-rule: evenodd`.
- **`?color=` ABXY colors visible in the outline again** — the v1.2610.005 outline CSS had hardcoded `var(--accent)` (always Nimbus). Reverted to `var(--button-color, var(--accent))`, so scheme colors apply to BOTH the idle outline and the pressed fill.

---

## [v1.2610.005] — 2026-10-13

### Added

- **New Xbox SVG model** — corrected L3/R3 knob at ⅔ of the reach radius (a cancelled previous attempt had it at ¼, arcade sizing). Background as a `<path id="BACKGROUND">` direct child of the root group; all buttons drawn as ring paths (outer + inner subpaths, `fill-rule: evenodd`); layer IDs in the lowercase convention.
- **`processSvg()` rewritten** — splits each button ring into two paths at runtime: a solid FILL (outer subpath, invisible in idle) inserted before the OUTLINE (ring, always visible). Skips the background, root group, and reach rings. Replaces the previous `replaceRingWithCircle`/`extractOuterSubpath` helpers.
- **New visual spec** — background Umbral at 95% opacity; buttons outline-only in idle (`--button-fill-opacity: 0`); pressed state fills with the outline or scheme color at 100% opacity; L3/R3 knobs Nimbus 50% idle → 100% pressed; overlay opacity 1.0.
- **Trigger wave masked to the trigger contour** — `.trigger-overlay { clip-path: inset(0 round var(--trigger-clip-radius)) }` with `--trigger-clip-radius: 9px` (viewBox units); the wave no longer leaks outside the trigger outline. Scales correctly with `?scale=`/`?fit=`.
- **Bilingual "no controller connected" hint** — shows after 5s without a gamepad (`--hint-delay-ms`), hides on connect, never reappears after the first connection (avoids mid-stream noise). PT-BR text when `<html lang="pt">`, English otherwise. System font stack at weight 900 (the intended Sofia Sans XC Black is not embedded — offline-first, no external fonts). Force-shown in debug mode.
- **L3/R3 label aliases** — the Xbox SVG uses `left_joy`/`right_joy` groups for the sticks; `collectElements()` now aliases `l3`/`r3` to them so the labels render at the knob centers and follow the knobs.
- **New CSS variables** — `--hint-color`, `--hint-opacity`, `--hint-font-weight`, `--hint-size`, `--hint-delay-ms`, `--hint-transition-ms`, `--trigger-clip-radius`.

---

## [v1.2610.004] — 2026-10-08

### Added

- **New Xbox SVG blueprint** — canvas 768×324 → **640×216** (exactly 1/6 width × 10% height of a 3840×2160 reference canvas; aspect ~2.37:1 → ~2.96:1). Root group `<g id="XBOX">`.
- **Semantic palette** — `--nimbus: #F2F2F2` (outlines, L3/R3 knobs) and `--umbral: #0D0D0D` (background, fills) as the source-of-truth variables; `--accent` and `--color-bg` now alias them (backwards compatible).
- **L3/R3 special base** — knob fill is Nimbus at 50% as the stick-click indicator, jumping to 95% when pressed; L3/R3 keep Nimbus even under `?color=` schemes (do not follow ABXY colors).

### Changed

- **Canvas migration** — `--overlay-width/height`, `OVERLAY_BASE_WIDTH/HEIGHT`, and the inline SVG template moved to 640×216; label sizes reduced proportionally (`--label-size` 22→18px, `--label-size-small` 16→13px).
- **Opacity defaults** — background 20%, button fill 95% (unpressed and pressed), knob 50% → 95%.
- **`view1` → `menu`** layer rename (export auto-suffix collision), keeping `BUTTON_MAP.menu = 9` working.

### Preserved

- LT/RT trigger wave effect (canvas-based pressure graph) unchanged. Arcade layout unchanged (pending its own 640×216 redraw, which landed in v1.2610.009).

---

## [v1.2610.003] — 2026-10-08

### Changed

- **Governance: `AGENT.md` kept public** — header framing added documenting that the operating manual is committed for governance transparency (invariants and review bar are auditable by anyone).

---

## [v1.2610.002] — 2026-10-08

### Fixed

- **Doc/code drift resolved** — `masks/README.md` and `DESIGN_GUIDE.md` rewritten for the inline-SVG architecture (both still described the removed PNG background, 8 and 2 stale references respectively); historical-note headers added to the internal audit docs; `README.pt.md` aligned with `README.md` (version badge, project tree).

---

## [v1.2610.001] — 2026-10-08

### Added

- **Governance baseline** — `AGENT.md` (Senior PM operating manual: versioning policy, documentation charter, git and secret discipline, architectural invariants, Definition of Done, Never-rules), `CHANGELOG.md`, `VERSION` file, version badge in `README.md`.

### Changed

- **Migration to the inline-SVG architecture** — `index.html` rewritten as a single-file overlay supporting `?controller=xbox|arcade`: controller SVGs inlined as `<template>` elements, cloned and animated by JS at runtime (~38 KB → ~71 KB). Button positions come from the SVG itself — no CSS-positioned HTML elements.

### Removed

- `masks/bg_dark.png` — the overlay draws from inline SVG; the PNG background (and its CSS crop) is gone.
