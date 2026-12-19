<?php
/**
 * Plugin Name: Example Search
 * Description: Instant client-side search/filter shortcode (benchmark).
 * Version: 0.1.0
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Render the instant search/filter shortcode.
 *
 * Filtering is client-side only: no endpoint, no state change, so no
 * nonce or capability check applies. All output is escaped.
 *
 * @param array $atts Shortcode attributes; 'items' is a comma list.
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
