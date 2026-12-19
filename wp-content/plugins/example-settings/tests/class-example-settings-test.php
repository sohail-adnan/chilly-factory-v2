<?php
/**
 * PHPUnit smoke test for the example settings plugin.
 *
 * Security assertions live in tests/test_example_settings.py; this
 * suite exists so the Composer-installed PHPUnit runner has a
 * configured test to execute in CI.
 *
 * @package ExampleSettings
 */

use PHPUnit\Framework\TestCase;

/**
 * Smoke test: plugin file is present.
 */
class ExampleSettingsTest extends TestCase {

	/**
	 * Plugin entry file exists next to this tests directory.
	 */
	public function test_plugin_file_exists(): void {
		$plugin = dirname( __DIR__ ) . '/example-settings.php';
		$this->assertFileExists( $plugin );
	}
}
