<?php
/** Plugin Name: Example Hello Lean */
if (!defined('ABSPATH')) { exit; }
add_action('init', static function (): void {
    if (isset($_GET['lean_health'])) { // phpcs:ignore
        header('Content-Type: text/plain');
        echo 'lean-ok schema=1';
        exit;
    }
});
