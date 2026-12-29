/**
 * Arkivon website animations (GSAP + ScrollTrigger + SplitText).
 *
 * Everything is switched on with CSS classes, so it works on plain HTML and in
 * Elementor (Advanced > CSS Classes). See README.md for the list.
 *
 * Safe by default:
 *  - Content is only hidden by this script, so no script means a normal page.
 *  - Visitors who ask for reduced motion get a normal page.
 *  - Content already on screen is left alone unless the page opts in to intro
 *    animations with the `ak-js` class on <html>.
 */
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { SplitText } from 'gsap/SplitText';
import Lenis from 'lenis';

gsap.registerPlugin(ScrollTrigger, SplitText);

const REVEAL_AT = 0.88; // Reveal when the top of an item is 88% down the screen.
// clamp() makes sure items at the very bottom of the page still get revealed.
const START = `clamp(top ${REVEAL_AT * 100}%)`;

const all = (selector) => gsap.utils.toArray(selector);
const isOnScreen = (el) => el.getBoundingClientRect().top < window.innerHeight * REVEAL_AT;
const findInside = (el, selector) => (el.matches(selector) ? el : el.querySelector(selector));

/** Headings: each line slides up from behind a mask. */
function headings(playIntro) {
  const splits = [];

  all('.ak-heading').forEach((el) => {
    const onScreen = isOnScreen(el);
    if (onScreen && !playIntro) return;

    const split = SplitText.create(el, {
      type: 'lines',
      mask: 'lines',
      linesClass: 'ak-line-text',
      autoSplit: true, // Split again if the line breaks change before it plays.
      onSplit: (self) =>
        gsap.from(self.lines, {
          yPercent: 115,
          duration: 0.9,
          ease: 'power4.out',
          stagger: 0.1,
          scrollTrigger: onScreen ? null : { trigger: el, start: START, once: true },
          onComplete: () => self.revert(), // Put the original heading back.
        }),
    });
    splits.push(split);
  });

  return () => splits.forEach((split) => split.revert());
}

/** Text blocks and groups of cards: fade in and move up, one after another. */
function fades(playIntro) {
  const items = [...new Set([...all('.ak-fade'), ...all('.ak-stagger > *')])];
  const onScreen = items.filter(isOnScreen);
  const below = items.filter((el) => !onScreen.includes(el));

  const hide = (els) => gsap.set(els, { opacity: 0, y: 36, transition: 'none' });
  const show = (els, delay = 0) =>
    gsap.to(els, {
      opacity: 1,
      y: 0,
      duration: 0.8,
      delay,
      ease: 'power3.out',
      stagger: 0.1,
      clearProps: 'opacity,transform,transition',
    });

  if (playIntro && onScreen.length) {
    hide(onScreen);
    show(onScreen, 0.35);
  }
  if (below.length) {
    hide(below);
    ScrollTrigger.batch(below, { start: START, once: true, onEnter: (els) => show(els) });
  }
}

/** Images: the frame opens from the top while the photo settles into place. */
function images(playIntro) {
  all('.ak-image').forEach((frame) => {
    const onScreen = isOnScreen(frame);
    if (onScreen && !playIntro) return;

    const img = findInside(frame, 'img');
    const tl = gsap.timeline({
      scrollTrigger: onScreen ? null : { trigger: frame, start: START, once: true },
    });

    // The frame never closes fully: browsers don't lazy-load a photo that is
    // completely clipped.
    tl.fromTo(
      frame,
      { clipPath: 'inset(0% 0% 80% 0%)' },
      { clipPath: 'inset(0% 0% 0% 0%)', duration: 1.1, ease: 'power3.inOut', clearProps: 'clipPath' },
    ).fromTo(frame, { opacity: 0 }, { opacity: 1, duration: 0.4, clearProps: 'opacity' }, 0);

    // Parallax photos already control their own scale.
    if (img && img !== frame && !frame.matches('.ak-parallax')) {
      tl.fromTo(
        img,
        { scale: 1.2, transition: 'none' },
        { scale: 1, duration: 1.4, ease: 'power3.out', clearProps: 'transform,transition' },
        0,
      );
    }
  });
}

/** Parallax: the photo drifts slowly inside its frame as you scroll. */
function parallax() {
  all('.ak-parallax').forEach((frame) => {
    const img = frame.querySelector('img');
    if (!img) return;
    gsap.set(frame, { overflow: 'hidden' });
    gsap.fromTo(
      img,
      { scale: 1.16, yPercent: -7, transition: 'none' },
      {
        yPercent: 7,
        ease: 'none',
        scrollTrigger: { trigger: frame, start: 'top bottom', end: 'bottom top', scrub: true },
      },
    );
  });
}

/** Reading progress bar, and lines that draw themselves as you scroll. */
function scrollLines() {
  all('.ak-progress').forEach((bar) => {
    gsap.fromTo(
      bar,
      { scaleX: 0 },
      { scaleX: 1, ease: 'none', scrollTrigger: { start: 0, end: 'max', scrub: 0.3 } },
    );
  });

  all('.ak-line').forEach((line) => {
    gsap.fromTo(
      line,
      { scaleY: 0, transformOrigin: 'top' },
      {
        scaleY: 1,
        ease: 'none',
        scrollTrigger: { trigger: line.parentElement, start: 'top 70%', end: 'bottom 60%', scrub: 0.5 },
      },
    );
  });
}

/**
 * Lines drawn with CSS (::before) can't be moved directly, so this gives CSS a
 * number from 0 to 1 to draw with: --ak-line.
 */
function cssLines() {
  all('.ak-line-css').forEach((el) => {
    gsap.fromTo(
      el,
      { '--ak-line': 0 },
      {
        '--ak-line': 1,
        ease: 'none',
        scrollTrigger: { trigger: el, start: 'top 80%', end: 'bottom 55%', scrub: 0.5 },
      },
    );
  });
}

/** Drift: the whole element moves slowly against the page as you scroll. */
function drift() {
  all('.ak-drift').forEach((el) => {
    gsap.fromTo(
      el,
      { y: 28 },
      { y: -28, ease: 'none', scrollTrigger: { trigger: el, start: 'top bottom', end: 'bottom top', scrub: true } },
    );
  });
}

/** Buttons: grow slightly on hover or focus, dip on press, nudge the arrow. */
function buttons() {
  const controller = new AbortController();
  const { signal } = controller;
  const canHover = window.matchMedia('(hover: hover) and (pointer: fine)').matches;

  all('.ak-btn').forEach((el) => {
    const btn = findInside(el, 'a, button') || el;
    const arrow = btn.querySelector('.ak-arrow, .elementor-button-icon');
    // Keep the theme's colour changes, but stop it fighting GSAP over movement.
    gsap.set(btn, { transitionProperty: 'color, background-color, border-color, box-shadow' });

    const scaleTo = (scale, duration, ease) =>
      gsap.to(btn, { scale, duration, ease, overwrite: 'auto' });
    const rest = () => {
      scaleTo(1, 0.4, 'power3.out');
      if (arrow) gsap.to(arrow, { x: 0, duration: 0.4, ease: 'power3.out', overwrite: 'auto' });
    };
    const lift = () => {
      scaleTo(1.04, 0.35, 'back.out(2.5)');
      if (arrow) gsap.to(arrow, { x: 6, duration: 0.35, ease: 'power3.out', overwrite: 'auto' });
    };

    if (canHover) {
      btn.addEventListener('pointerenter', lift, { signal });
    }
    btn.addEventListener('pointerleave', rest, { signal });
    btn.addEventListener('pointercancel', rest, { signal });
    btn.addEventListener('pointerdown', () => scaleTo(0.96, 0.12, 'power2.out'), { signal });
    btn.addEventListener('pointerup', () => (canHover ? lift() : rest()), { signal });
    btn.addEventListener('focus', () => btn.matches(':focus-visible') && lift(), { signal });
    btn.addEventListener('blur', rest, { signal });
  });

  return () => controller.abort();
}

/** Late images, sliders and cookie bars change the page height: re-measure. */
function watchPageHeight() {
  let height = document.body.offsetHeight;
  const refresh = gsap.delayedCall(0.2, () => ScrollTrigger.refresh()).pause();
  const observer = new ResizeObserver(() => {
    if (document.body.offsetHeight === height) return;
    height = document.body.offsetHeight;
    refresh.restart(true);
  });
  observer.observe(document.body);
  return () => {
    observer.disconnect();
    refresh.kill();
  };
}

/**
 * Smooth scrolling (Lenis), only on pages with the `ak-smooth` class on <body>
 * or <html>. Lenis runs on GSAP's clock so ScrollTrigger never lags behind it.
 * Phones keep their normal touch scrolling.
 */
function smoothScroll() {
  if (!document.querySelector('html.ak-smooth, body.ak-smooth')) return () => {};

  const lenis = new Lenis({
    anchors: true,
    allowNestedScroll: true, // Pop-ups, chat and menus scroll on their own.
    stopInertiaOnNavigate: true,
  });
  const tick = (time) => lenis.raf(time * 1000);

  lenis.on('scroll', ScrollTrigger.update);
  gsap.ticker.add(tick);
  gsap.ticker.lagSmoothing(0);

  return () => {
    gsap.ticker.remove(tick);
    gsap.ticker.lagSmoothing(500, 33);
    lenis.destroy();
  };
}

async function init() {
  const root = document.documentElement;

  // Wait for web fonts so headings split on the right lines, but not for long.
  await Promise.race([document.fonts?.ready, new Promise((done) => setTimeout(done, 1000))]);

  let playIntro = root.classList.contains('ak-js');

  gsap.matchMedia().add('(prefers-reduced-motion: no-preference)', () => {
    const cleanups = [headings(playIntro), buttons(), watchPageHeight()];
    // The homepage build sets AK_SMOOTH to false, which leaves Lenis out of the file.
    if (AK_SMOOTH) cleanups.push(smoothScroll());
    fades(playIntro);
    images(playIntro);
    parallax();
    scrollLines();
    cssLines();
    drift();
    playIntro = false;
    return () => cleanups.forEach((cleanup) => cleanup());
  });

  root.classList.remove('ak-js');
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', init);
} else {
  init();
}
