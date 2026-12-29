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
| `ak-line` | Empty element inside a list wrapper: line draws as you scroll |

Content on the first screen does not animate unless the page has the small
`ak-js` script in its `<head>` (see the demo). Leave it out on pages where
Google speed scores matter: it delays the main heading.
Animations are off for visitors who choose reduced motion.
