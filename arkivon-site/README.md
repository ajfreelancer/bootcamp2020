# Carpentry website with a 3D house

Static site made with Astro. One contact form in PHP, no database, no cookies.

- **Change the name, domain, contact details or test mode:** `site.config.mjs`
- **Change where enquiries go:** put `FORM_TO=name@example.com` in a file called `.env` next to `package.json`, then build again. This file is private and never goes to GitHub.
- **Change who the site belongs to:** `mode` in `site.config.mjs`. `trading` is the Daraa name with Arkivon Group Ltd named as the company behind it, `real` is the Arkivon Group name, `test` is a made-up business.
- **Change the services and questions:** `src/data/services.mjs`
- **Change what visitors can choose in the 3D house (colours, sizes, walls):** `src/house/options.js`. Codes in old emails stop working if you change the order or the number of options, so add new ones at the end.
- **Change the shape of the house or the furniture:** `src/house/model.js`. Light, camera and buttons: `src/house/main.js`.
- **Open a design a customer sent:** paste the design code from the email on the contact page.
- **Change the guide prices:** `src/data/prices.mjs`. To hide every price, set `showPrices: false` in `site.config.mjs`.
- **Change the North West London areas:** `src/data/areas.mjs`
- **Change or add a West London page:** `src/data/west.mjs`. Each area needs its own text, picture and design. `npm test` stops you if two pages are too alike. Check the council facts once a year.
- **Change a picture:** replace the file in `src/images/` and keep the same name. When they are all real job photos, update the `alt` text and set `illustrations: false` in `site.config.mjs`.

```bash
npm install
npm run build
npm test
```

The finished site is in `dist/`. `noindex` in `site.config.mjs` is `false`, so Google may list the pages and `sitemap.xml` is made. Set it to `true` to hide the whole site again. `robots.txt` stays open so Google can read that.
