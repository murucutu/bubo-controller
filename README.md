# Bubo Controller

**v1.2612.004** · `master` (DCU 3.2 source promoted) · [Histórico](CHANGELOG.md) · [Roadmap](ROADMAP.md)

A local gamepad overlay for OBS Studio. Bubo reads the browser Gamepad API and draws Xbox or arcade controls in a single HTML file. No build step or hosted service is required.

## Add the overlay to OBS

1. Download the repository and keep [index.html](index.html) with its assets.
2. Add a **Browser** source, enable **Local file** and select `index.html`.
3. Start at **640 × 216**. For a compact overlay on a 2560 × 1440 canvas, use **427 × 144** with the top-left anchor.
4. Connect the controller and press a button. Check both triggers through their full travel and verify that the outlines remain visible.

## Choose a profile

To pass parameters, switch the Browser source to URL mode and use a local file URL. Replace the example path with your own.

```text
file:///C:/Bubo/index.html?profile=streaming&controller=xbox
file:///C:/Bubo/index.html?controller=arcade&gamepad=hori
```

The default layout remains available without a query string. The streaming profile uses pressure-sensitive trigger fills, a Nimbus wave and outlines above the effects. The arcade trail lasts 500 ms.

| Parameter | Values | Effect |
|---|---|---|
| `profile` | `streaming` | Enables the streaming appearance. |
| `controller` | `xbox`, `arcade` | Selects a layout. Xbox is the default. |
| `color` | `xbox`, `playstation` | Colors the face buttons. Omit for neutral white. |
| `icons` | `xbox`, `playstation`, `nintendo`, `none` | Chooses button labels. |
| `viewmenu` | `1` | Shows View and Menu icons. |
| `fit` | `contain`, `cover` | Fits the source or fills it with possible cropping. |
| `scale` | Positive number | Overrides automatic scaling. |
| `gamepad` | Device name fragment, zero-based index or `list` | Selects a device or logs available IDs to the browser console. |

## Diagnose input

- If the wrong device responds, use `?gamepad=list` and select a distinctive part of its identifier. USB indices can change after a reboot.
- If input freezes when focus moves to a game, compare the same file in a browser and OBS. Record the OBS version and controller identifier before changing the scene. See [OBS issue 14139](https://github.com/obsproject/obs-studio/issues/14139).
- If a control is cut off, restore `fit=contain`, remove manual scaling and check the source crop.

## Repository layout

- `index.html`: only runtime entry point; embeds both controller SVG templates and all input/render logic.
- `fonts/`: offline Sofia Sans and required OFL notice.
- `masks/controllers/`: editable original controller geometries, design sources only; no runtime fetch.
- `archive` is the only historical branch: [historical records](https://github.com/murucutu/bubo-controller/tree/archive). The unused label sprite is accessible via the previous Git revision; no duplicate assets in master. Existing OBS file URLs, embedded SVGs, JS, CSS and font remain unchanged.

## Local QA (pending)

Verify Xbox/arcade, neutral/partial/full trigger pressure, Nimbus outlines above effects, controller reconnection, simultaneous inputs, focus in a game, source dimensions and the streaming/default profile. Keep AV10-QA unchanged; use the lab collection for verification. Do not remove any installed copy referenced by OBS.

## Customization and licensing

Keep layout changes in a separate copy. Verify the neutral, pressed and released states before replacing an active source. The default overlay must remain usable offline.

The project is distributed under [The Unlicense](LICENSE). The streaming profile uses Sofia Sans from Google Fonts under the SIL Open Font License. Retain applicable font notices when redistributing assets.

DCU 3.2 source promoted in master: Sol `#F16588`; the dcu32 branch remains a frozen stage reference. No geometry or behavior changes. Local hardware QA pending.
