# bootcamp2020
Basic Website for bootcamp2020

## Animations (GSAP + ScrollTrigger)

- `src/`: the animation code. Edit this.
- `dist/`: the built files the website loads. Run `npm run build` after each edit and commit the result.
- `demo/index.html`: a page showing every animation.

```bash
npm install
npm run dev   # then open http://localhost:8000/demo/
```

Add a class to an element to animate it. In Elementor, use Advanced > CSS Classes.

| Class | Effect |
| --- | --- |
| `ak-heading` | Heading slides up line by line |
| `ak-fade` | Fades in and moves up |
| `ak-stagger` | Put on a group: its items appear one after another |
| `ak-image` | Photo opens from the top |
| `ak-parallax` | Put on the photo's wrapper: photo drifts as you scroll |
| `ak-btn` | Button grows on hover, dips on press |
| `ak-arrow` | Arrow inside a button: moves on hover |
| `ak-progress` | Empty `div`: progress bar at the top of the page |
| `ak-line-css` | Gives CSS a `--ak-line` number from 0 to 1 as you scroll, for lines drawn in CSS |
| `ak-drift` | Element moves slowly against the page as you scroll |
| `ak-smooth` | Put on `body`: smooth scrolling with Lenis (off unless added) |
| `ak-line` | Empty element inside a list wrapper: line draws as you scroll |

Content on the first screen does not animate unless the page has the small
`ak-js` script in its `<head>` (see the demo). Leave it out on pages where
Google speed scores matter: it delays the main heading.
Animations are off for visitors who choose reduced motion.

## React components

The live site is WordPress (Elementor + Astra), which does not use React. These
components are built here into plain files that a WordPress page can load.

- `src/components/ui`: shadcn/ui (button, input, textarea, label, native select, accordion)
- `src/components/magicui`: Magic UI (marquee, border beam, shine border)
- `src/components/reactbits`: React Bits (spotlight card, count up)
- `src/components/aceternity`: Aceternity UI (card hover effect, recoloured to the brand)
- `src/ui/ark-ui.css`: Tailwind and brand colours. Styles only work inside an element with the class `ark-ui`, so they cannot change the rest of a page.
- `demo/components.html`: test page showing them all.

Rules:

- Keep `wpforms-form-14` as the quote form. Lead tracking, spam checks and emails depend on it.
- Keep headings, text and links in the WordPress HTML, not only in React, so Google can read them.
- Check the types with `npm run typecheck`.

## Homepage

`wordpress/ark-home-trial.php` runs the animations on the live homepage. It is
installed in `wp-content/mu-plugins`, with `dist/ak-home.js` (no Lenis) and
`dist/ak-animations.css` in the `ark-home-trial` folder beside it.

To switch it off: set `ARK_TRIAL_LIVE` to `false` in the installed file, then
clear the LiteSpeed cache. The old homepage animations come back by themselves.
