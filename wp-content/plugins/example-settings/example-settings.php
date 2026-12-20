<?php
/**
 * Plugin Name: Example Settings
 * Description: Minimal secure settings screen (Benchmark 1, dry-run pilot).
 * Version: 0.1.0
 * Text Domain: example-settings
 *
 * @package ExampleSettings
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Register the settings page under Settings.
 */
function example_settings_add_page(): void {
	add_options_page(
		esc_html__( 'Example Settings', 'example-settings' ),
		esc_html__( 'Example Settings', 'example-settings' ),
		'manage_options',
		'example-settings',
		'example_settings_render_page'
	);
}
add_action( 'admin_menu', 'example_settings_add_page' );

/**
 * Handle the settings form submission.
 *
 * Capability and nonce are verified before any write.
 */
function example_settings_handle_save(): void {
	if ( ! isset( $_POST['example_settings_nonce'] ) ) {
		return;
	}
	if ( ! current_user_can( 'manage_options' ) ) {
		wp_die( esc_html__( 'Unauthorized.', 'example-settings' ) );
	}
	$nonce = sanitize_text_field( wp_unslash( $_POST['example_settings_nonce'] ) );
	if ( ! wp_verify_nonce( $nonce, 'example_settings_save' ) ) {
		wp_die( esc_html__( 'Invalid nonce.', 'example-settings' ) );
	}
	if ( ! isset( $_POST['example_settings_submit'] ) ) {
		return;
	}
	$label = isset( $_POST['example_settings_label'] )
		? sanitize_text_field( wp_unslash( $_POST['example_settings_label'] ) )
		: '';
	update_option( 'example_settings_label', $label );
	add_settings_error(
		'example_settings',
		'saved',
		esc_html__( 'Settings saved.', 'example-settings' ),
		'success'
	);
}
add_action( 'admin_init', 'example_settings_handle_save' );

/**
 * Render the settings screen. Capability checked before any output.
 */
function example_settings_render_page(): void {
	if ( ! current_user_can( 'manage_options' ) ) {
		wp_die( esc_html__( 'Unauthorized.', 'example-settings' ) );
	}
	$label = (string) get_option( 'example_settings_label', '' );
	?>
	<div class="wrap">
		<h1><?php echo esc_html__( 'Example Settings', 'example-settings' ); ?></h1>
		<?php settings_errors( 'example_settings' ); ?>
		<form method="post" action="">
			<?php wp_nonce_field( 'example_settings_save', 'example_settings_nonce' ); ?>
			<table class="form-table" role="presentation">
				<tr>
					<th scope="row">
						<label for="example-settings-label">
							<?php echo esc_html__( 'Label', 'example-settings' ); ?>
						</label>
					</th>
					<td>
						<input type="text" id="example-settings-label"
							name="example_settings_label"
							value="<?php echo esc_attr( $label ); ?>"
							class="regular-text" />
						<p class="description">
							<?php echo esc_html( $label ); ?>
						</p>
					</td>
				</tr>
			</table>
			<?php submit_button( esc_html__( 'Save', 'example-settings' ), 'primary', 'example_settings_submit' ); ?>
		</form>
	</div>
	<?php
}
