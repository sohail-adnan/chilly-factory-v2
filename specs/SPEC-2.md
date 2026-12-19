# SPEC-2 Instant search/filter (Benchmark 2)

- Shortcode `[example_search items="Alpha,Beta,Gamma"]` renders an
  escaped search input, item list, and hidden empty state.
- Typing filters items instantly client-side (case-insensitive
  substring); no endpoint, no state change, no credentials.
- Empty query shows all items; no match shows "No matches."
- `scripts/qa_gate.mjs` without STAGING_URL exercises
  `wp-content/plugins/example-search/fixture.html` in desktop/mobile
  and light/dark, asserting filter, empty state, and reset.
  With STAGING_URL set, prior smoke behaviour is unchanged.
