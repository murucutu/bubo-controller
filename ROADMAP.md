# Bubo Controller · Roadmap

[Manual](README.md) · [Histórico](CHANGELOG.md)

## Structural consolidation (2026-12-28)

- [x] Single offline runtime preserved byte-for-byte, original controller SVG design assets and license notices retained.
- [x] Unused label sprite example removed from current tree; recoverable via previous commit.
- [ ] Physical QA on the operator's PC (no remote QA); no further functional change before acceptance.

## Historical archive (2026-12-30)

- [x] Curated archive with DualSense source, SVG drift checker and synthetic browser test; original commits remain recoverable.
- [ ] Retire core, dev, experimental/av10 and experimental/silksong-qa manually after ancestry verification. Keep dcu32 for the frozen stage.

## Next · Input and rendering regression coverage

- [ ] Compare neutral, partial and full trigger pressure in both profiles. Keep outlines visible at every step.
- [ ] Check controller reconnection, multiple devices and background input after switching focus.
- [ ] Verify the arcade trail at different frame rates and preserve the single-file offline workflow.

## Exploring additional layouts

Evaluate DualSense and Nintendo Pro layouts independently. A new layout must preserve existing URL parameters and remain usable without network requests.

## DCU 3.2

- [ ] Physical QA of new Sol color; preserve existing controller behavior.
