# Bubo Controller

**v1.2612.001** · `master` · [Histórico](CHANGELOG.md) · [Roadmap](ROADMAP.md)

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



## Diagnose input

- If the wrong device responds, use `?gamepad=list` and select a distinctive part of its identifier. USB indices can change after a reboot.
- If input freezes when focus moves to a game, compare the same file in a browser and OBS. Record the OBS version and controller identifier before changing the scene. See [OBS issue 14139](https://github.com/obsproject/obs-studio/issues/14139).
- If a control is cut off, restore `fit=contain`, remove manual scaling and check the source crop.

## Customization and licensing

Keep layout changes in a separate copy. Verify the neutral, pressed and released states before replacing an active source. The default overlay must remain usable offline.

The project is distributed under [The Unlicense](LICENSE). The streaming profile uses Sofia Sans from Google Fonts under the SIL Open Font License. Retain applicable font notices when redistributing assets.
