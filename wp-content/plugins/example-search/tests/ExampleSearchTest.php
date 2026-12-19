<?php
/**
 * PHPUnit smoke test for the example search plugin.
 *
 * Security assertions live in tests/test_instant_search.py; this
 * suite gives the Composer-installed PHPUnit runner a configured
 * test to execute in CI.
 *
 * @package ExampleSearch
 */

use PHPUnit\Framework\TestCase;

/**
 * Smoke test: plugin file is present.
 */
class ExampleSearchTest extends TestCase {

	/**
	 * Plugin entry file exists next to this tests directory.
	 */
	public function test_plugin_file_exists(): void {
		$plugin = dirname( __DIR__ ) . '/example-search.php';
		$this->assertFileExists( $plugin );
	}
}
