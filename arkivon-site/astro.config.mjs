import { defineConfig } from 'astro/config';
import { readFile, writeFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import site from './site.config.mjs';
import services from './src/data/services.mjs';

// The inbox for enquiries is private, so it comes from .env and is only written into send.php.
const env = fileURLToPath(new URL('./.env', import.meta.url));
if (existsSync(env)) process.loadEnvFile(env);
const formTo = process.env.FORM_TO || site.formTo;
if (!process.env.FORM_TO) console.warn(`FORM_TO is not set in .env. Enquiries will go to ${site.formTo}.`);

const php = (s) => String(s).replace(/\\/g, '\\\\').replace(/'/g, "\\'");

const htaccess = `# Made by the build from astro.config.mjs. Do not edit on the server.
DirectoryIndex index.html
Options -Indexes
ErrorDocument 404 /404.html

<IfModule mod_rewrite.c>
RewriteEngine On
RewriteBase /

# Lets the hosting renew the SSL certificate.
RewriteRule ^\\.well-known/ - [L]

# One address only: https, without www.
RewriteCond %{HTTPS} !=on
RewriteCond %{HTTP:X-Forwarded-Proto} !=https
RewriteRule ^ https://${site.domain}%{REQUEST_URI} [R=301,L]
RewriteCond %{HTTP_HOST} ^www\\. [NC]
RewriteRule ^ https://${site.domain}%{REQUEST_URI} [R=301,L]

# Old WordPress addresses are gone. The contact form is the only PHP file that may run.
RewriteRule ^wp-(admin|includes|content|json)(/|$) - [G,L]
RewriteCond %{REQUEST_URI} !^/send\\.php$
RewriteRule \\.php(/|$) - [G,L]
</IfModule>

<IfModule mod_headers.c>
Header always set X-Content-Type-Options "nosniff"
Header always set X-Frame-Options "SAMEORIGIN"
Header always set Referrer-Policy "strict-origin-when-cross-origin"
Header always set Permissions-Policy "camera=(), microphone=(), geolocation=()"
${site.noindex ? 'Header always set X-Robots-Tag "noindex"\n' : ''}<FilesMatch "\\.html$">
Header set Cache-Control "no-cache"
</FilesMatch>
AddType image/avif .avif
<FilesMatch "\\.(webp|avif|jpg|woff2|js|css)$">
Header set Cache-Control "public, max-age=31536000, immutable"
</FilesMatch>
</IfModule>
`;

// Files that are not pages: contact form, server rules, robots.txt and sitemap.
const serverFiles = {
  name: 'server-files',
  hooks: {
    'astro:build:done': async ({ dir, pages }) => {
      const out = fileURLToPath(dir);
      let form = await readFile(new URL('./src/server/send.php', import.meta.url), 'utf8');
      const list = [...services.map((s) => s.name), 'Not sure yet'].map((n) => `'${php(n)}'`).join(', ');
      form = form.replace('%%FORM_TO%%', () => php(formTo)).replace('%%FORM_COPY%%', () => php(site.formCopy === formTo ? '' : site.formCopy)).replace('%%FORM_FROM%%', () => php(site.formFrom))
        .replace('%%BRAND%%', () => php(site.brand)).replace('%%DOMAIN%%', () => php(site.domain)).replace('%%SERVICES%%', () => list);
      await writeFile(out + 'send.php', form);
      await writeFile(out + '.htaccess', htaccess);
      // robots.txt never blocks the site: Google has to open a page to see its noindex.
      await writeFile(out + 'robots.txt', `User-agent: *\nDisallow:\n${site.noindex ? '' : `\nSitemap: https://${site.domain}/sitemap.xml\n`}`);
      if (!site.noindex) {
        const urls = pages.map((p) => p.pathname).filter((p) => !/^(404|thank-you)/.test(p)).sort();
        await writeFile(out + 'sitemap.xml', `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.map((u) => `<url><loc>https://${site.domain}/${u}</loc></url>`).join('\n')}\n</urlset>\n`);
      }
    },
  },
};

export default defineConfig({
  site: `https://${site.domain}`,
  trailingSlash: 'always',
  build: { inlineStylesheets: 'always' },
  devToolbar: { enabled: false },
  integrations: [serverFiles],
});
