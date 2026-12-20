# Frontend design contract (SPEC-73)

One contract for every Factory V2 frontend slice. The story is the
contract; this file is the standing design contract it references.
Tokens live in
`wp-content/plugins/example-hello-v2/assets/design-tokens.css` and are
enqueued by example-hello-v2. Components use tokens only: no ad-hoc
colour, spacing, radius or font values in component rules.

## Design tokens
Semantic, stable names; values may change, names change only with a
contract update in the same pull request.
- Colour: `--v2-color-bg`, `--v2-color-surface`, `--v2-color-text`,
  `--v2-color-muted`, `--v2-color-accent`, `--v2-color-border`,
  `--v2-color-focus`, `--v2-color-error`.
- Space: `--v2-space-1` (4px), `--v2-space-2` (8px), `--v2-space-3` (16px).
- Shape/type: `--v2-radius-1`, `--v2-font-body`, `--v2-font-size-body`.

## Components
- `.v2-card`: surface, border, radius, padding from tokens.
- States: `.v2-card--empty`, `.v2-card--loading`, `.v2-card--error`
  (muted / progress / error token respectively, text label required,
  never colour alone).
- Interactive elements: visible `:focus-visible` outline using
  `--v2-color-focus`; target size at least 44px where tappable.

## Responsive, light/dark, accessibility
- Responsive: fluid width, `@media (max-width: 640px)` reduces padding
  and font size; no horizontal overflow at 390px or 1440px.
- Light is default. Dark resolves via `prefers-color-scheme: dark`
  and an explicit `[data-theme="dark"]` override; both redefine the
  core colour tokens. `[data-theme="light"]` forces light values.
- Accessibility: text contrast at least 4.5:1 on bg/surface in both
  schemes, focus always visible, `prefers-reduced-motion` disables
  transitions, state conveyed by text/aria as well as colour.

## Stitch concept to Figma system handoff
1. Stitch is for concepts only: explore layout/flow, never ship its
   exported code or screenshot as the specification.
2. Approved concept is rebuilt in Figma as named components with
   variants (default/empty/loading/error, light/dark, mobile/desktop)
   and variables named exactly as the CSS tokens above.
3. Handoff to code names: Figma component, variant, token names,
   responsive breakpoints, accessibility notes. Missing state or
   token = not ready; builder blocks instead of inventing values.
4. Code review checks token names against Figma variables; a new
   token needs a contract + CSS + test change in the same PR.

## Visual acceptance contract
- Playwright matrix: mobile 390x844 and desktop 1440x900, light and
  dark, hard-refreshed, on every interface-changing PR (CI sets
  UI_CHANGED=1; qa_gate runs all four views).
- No overflow, no overlap, focus visible, empty/loading/error states
  rendered where the component supports them.
- Screenshot evidence attached to the PR or CI artefacts; a claim of
  done without the four views is not done.
- No hardcoded product, destination or price data in components;
  data arrives from published content or an explicit data array.
