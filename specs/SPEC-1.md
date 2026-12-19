# SPEC-1 Example settings screen

- Settings page under Settings, capability `manage_options` required to
  view and to save.
- Save verifies `wp_verify_nonce` before any write; input is unslashed
  and sanitized with `sanitize_text_field`.
- All output escaped with `esc_html` / `esc_attr`.
- Dry-run pilot only: stores one label option, no external calls.
