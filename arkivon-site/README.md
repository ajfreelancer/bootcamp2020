# Building company website

Static site made with Astro. One contact form in PHP, no database, no cookies.

- **Change the name, domain, contact details or test mode:** `site.config.mjs`
- **Switch between the made-up test business and the real one:** `useTestBusiness` in `site.config.mjs`
- **Change the services, prices and questions:** `src/data/services.mjs`
- **Change the areas:** `src/data/areas.mjs`
- **Change a picture:** replace the file in `src/images/` and keep the same name. When they are all real job photos, update the `alt` text and set `illustrations: false` in `site.config.mjs`.

```bash
npm install
npm run build
npm test
```

The finished site is in `dist/`. While `noindex` is `true`, every page tells Google not to list it. `robots.txt` stays open so Google can read that.
