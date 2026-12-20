---
applyTo: "wp-content/**/*.php"
---
# PHP / WordPress path instructions
- Nonce + capability before any state change; sanitize + unslash input.
- Escape all output; $wpdb->prepare() for every query; WPCS clean.
- Plugin needs specs/SPEC-<issue>.md + test (check_plugin_contract.py).
- Start from templates/plugin + templates/domain; test-first.
