<?php
/**
 * Plugin Name: Example Search
 * Description: Instant client-side search/filter shortcode (benchmark).
 * Version: 0.1.0
 *
 * @package ExampleSearch
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Render the instant search/filter shortcode.
 *
 * AJAX search is wired end-to-end (SPEC-17); client filter is the
 * fallback. All output is escaped.
 *
 * @param array<string, string> $atts Shortcode attributes; 'items' is a comma list.
 * @return string Escaped HTML.
 */
function example_search_shortcode( $atts ) {
	$atts  = shortcode_atts( array( 'items' => 'Alpha,Beta,Gamma' ), $atts );
	$items = array_filter( array_map( 'trim', explode( ',', $atts['items'] ) ) );

	wp_enqueue_script(
		'example-search',
		plugins_url( 'search.js', __FILE__ ),
		array(),
		'0.1.0',
		true
	);
	wp_localize_script(
		'example-search',
		'exampleSearch',
		array(
			'nonce'   => wp_create_nonce( 'example_search_nonce' ),
			'ajaxUrl' => admin_url( 'admin-ajax.php' ),
		)
	);

	$html  = '<div class="example-search">';
	$html .= '<label>' . esc_html__( 'Search', 'example-search' ) . ' ';
	$html .= '<input type="search" data-search-input placeholder="'
		. esc_attr__( 'Type to filter', 'example-search' ) . '"></label>';
	$html .= '<ul data-search-list>';
	foreach ( $items as $item ) {
		$html .= '<li data-search-item>' . esc_html( $item ) . '</li>';
	}
	$html .= '</ul>';
	$html .= '<p data-search-empty hidden>'
		. esc_html__( 'No matches.', 'example-search' ) . '</p>';
	$html .= '</div>';
	return $html;
}
add_shortcode( 'example_search', 'example_search_shortcode' );

/**
 * AJAX instant search for logged-in users only (no nopriv handler).
 *
 * Nonce and capability are verified before any query; the query is
 * sanitised, restricted to published posts, and every result field
 * is escaped before it leaves the server.
 */
function example_search_ajax_handler(): void {
	check_ajax_referer( 'example_search_nonce' );
	if ( ! current_user_can( 'read' ) ) {
		wp_send_json_error( esc_html__( 'Unauthorized.', 'example-search' ), 403 );
	}
	$query   = isset( $_REQUEST['q'] ) // phpcs:ignore WordPress.Security.NonceVerification.Recommended -- nonce verified above.
		? sanitize_text_field( wp_unslash( $_REQUEST['q'] ) ) // phpcs:ignore WordPress.Security.NonceVerification.Recommended -- nonce verified above.
		: '';
	$posts   = new WP_Query(
		array(
			'post_type'      => 'post',
			'post_status'    => 'publish',
			's'              => $query,
			'posts_per_page' => 10,
			'no_found_rows'  => true,
		)
	);
	$results = array();
	foreach ( $posts->posts as $post ) {
		$results[] = array(
			'title' => esc_html( get_the_title( $post ) ),
			'url'   => esc_url( get_permalink( $post ) ),
		);
	}
	wp_send_json_success( $results );
}
add_action( 'wp_ajax_example_search', 'example_search_ajax_handler' );
