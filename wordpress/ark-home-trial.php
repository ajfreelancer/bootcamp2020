<?php
/**
 * Plugin Name: Arkivon homepage animation trial
 * Description: GSAP animations on one private copy of the homepage only. To remove: delete this file, the ark-home-trial folder and the private page.
 */
if ( ! defined( 'ABSPATH' ) ) { exit; }

const ARK_TRIAL_PAGE = 5052; // ID of the private copy. 0 = off.

function ark_trial_is_page() { return ARK_TRIAL_PAGE && is_page( ARK_TRIAL_PAGE ); }

// ark-home.php styles the page whose ID is in this option. Answer it here, so nothing is saved in the database.
if ( ARK_TRIAL_PAGE ) {
	add_filter( 'pre_option_ark_home_preview', function () { return ARK_TRIAL_PAGE; } );
}

add_action( 'wp_head', function () {
	if ( ! ark_trial_is_page() ) { return; }
	$css = file_get_contents( __DIR__ . '/ark-home-trial/ak-animations.css' );
	echo '<style id="ark-trial">' . $css
		. '.hx-how ol::before{transform:scaleX(var(--ak-line,1))}'
		. '@media(max-width:767px){.hx-how ol::before{transform:scaleY(var(--ak-line,1))}}</style>' . "\n";
}, 60 );

// After arkivon-motion.php (99) and ark-home.php (100).
add_action( 'wp_footer', function () {
	if ( ! ark_trial_is_page() ) { return; }
	$file = __DIR__ . '/ark-home-trial/ak-animations.js';
	$src  = plugins_url( 'ark-home-trial/ak-animations.js', __FILE__ ) . '?v=' . filemtime( $file );
	?>
<script data-no-optimize="1" data-no-defer="1">
(function(){
var add=function(sel,cls){document.querySelectorAll(sel).forEach(function(e){e.classList.add(cls)})};
if(!matchMedia('(prefers-reduced-motion: reduce)').matches){
// Turn off the old fade-ins in the sections this trial animates.
['hxsvc','hxwork','hxhow','ehu4gmn','hxcta'].forEach(function(id){var s=document.querySelector('.elementor-element-'+id);if(s)s.classList.remove('ark-rv')});
add('.hx-svc','ak-stagger');
add('.hx-work>a','ak-image');
add('.hx-how ol','ak-stagger');
add('.hx-how ol','ak-line-css');
add('.elementor-element-hxsvc h2,.elementor-element-hxwork h2,.hx-how h2,.elementor-element-1c34c9a h2,.hx-cta h2','ak-heading');
add('.elementor-element-hxsvc .lead,.elementor-element-hxwork .lead','ak-fade');
add('.elementor-element-09d2f59','ak-drift');
add('.hx-cta .bt .btn:first-child','ak-btn');
}
// Add ?smooth=1 to the address to try smooth scrolling.
if(/[?&]smooth=1/.test(location.search))document.body.classList.add('ak-smooth');
})();
</script>
<script data-no-optimize="1" data-no-defer="1" defer src="<?php echo esc_url( $src ); ?>"></script>
	<?php
}, 101 );
