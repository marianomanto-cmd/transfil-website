import { defineConfig } from 'astro/config';
import react from '@astrojs/react';
import sitemap from '@astrojs/sitemap';
import vercel from '@astrojs/vercel';

// Última vez que cambió el contenido de cada página. Google usa `lastmod` solo
// si es verdadero: actualizar la fecha al cambiar textos, fotos o datos de una
// página, no en cada publicación.
const UPDATED = {
  '/': '2026-12-29',
  '/en/': '2026-12-29',
  '/pt/': '2026-12-29',
  '/conformado': '2026-12-29',
  '/en/conformado': '2026-12-29',
  '/pt/conformado': '2026-12-29',
  '/mecanizado': '2026-12-29',
  '/en/machining': '2026-12-29',
  '/pt/usinagem': '2026-12-29',
};

// Las mismas rutas que PAGE_PATHS en src/i18n/routes.ts.
const PAGES = [
  { es: '/', en: '/en/', pt: '/pt/' },
  { es: '/conformado', en: '/en/conformado', pt: '/pt/conformado' },
  { es: '/mecanizado', en: '/en/machining', pt: '/pt/usinagem' },
];

// Los catálogos se abren desde un botón, así que un buscador no los encuentra
// siguiendo links: van en el sitemap.
const CATALOGS = [
  'Trans-Fil-Catalogo-General-ES', 'Trans-Fil-Catalog-General-EN', 'Trans-Fil-Catalogo-Geral-PT',
  'Trans-Fil-Catalogo-Filtracion-ES', 'Trans-Fil-Catalog-Filtration-EN', 'Trans-Fil-Catalogo-Filtragem-PT',
  'Trans-Fil-Catalogo-Lavado-ES', 'Trans-Fil-Catalog-Washing-EN', 'Trans-Fil-Catalogo-Lavagem-PT',
].map((name) => `https://www.transfil.com.ar/catalogs/${name}.pdf`);

export default defineConfig({
  site: 'https://www.transfil.com.ar',
  // Default `output: 'static'` is kept so every page is prerendered; only
  // routes that opt out with `export const prerender = false` (the contact
  // API endpoint) run on-demand as Vercel serverless functions.
  adapter: vercel(),
  integrations: [
    react(),
    sitemap({
      customPages: CATALOGS,
      i18n: {
        defaultLocale: 'es',
        locales: { es: 'es', en: 'en', pt: 'pt' },
      },
      // The sitemap has to agree with the canonical each page emits, and
      // canonicals come from `src/i18n/routes.ts`: locale roots keep their
      // trailing slash (`/`, `/en/`, `/pt/`), landings don't (`/conformado`).
      serialize(item) {
        const canonical = (url) => {
          const { pathname } = new URL(url);
          return /^\/(en\/|pt\/)?$/.test(pathname) ? url : url.replace(/\/$/, '');
        };
        const url = canonical(item.url);
        const lastmod = UPDATED[new URL(url).pathname];
        // La landing de mecanizado tiene un slug por idioma y el plugin solo empareja
        // rutas iguales: los tres hreflang salen de esta lista.
        const group = PAGES.find((p) => Object.values(p).some((path) => url.endsWith(`.com.ar${path}`)));
        return {
          ...item,
          url,
          links: group && [
            ...Object.entries(group).map(([lang, path]) => ({ lang, url: `https://www.transfil.com.ar${path}` })),
            { lang: 'x-default', url: `https://www.transfil.com.ar${group.es}` },
          ],
          ...(lastmod ? { lastmod } : {}),
        };
      },
    }),
  ],
  i18n: {
    defaultLocale: 'es',
    locales: ['es', 'en', 'pt'],
    routing: { prefixDefaultLocale: false },
  },
  // The Vercel adapter turns these into platform-level redirects (see
  // `.vercel/output/config.json`), so they cost nothing at runtime.
  redirects: {
    // Legacy campaign URLs → the /conformado landing.
    '/filtracion-conformado-tubos': { status: 301, destination: '/conformado' },
    '/filtracao-conformacao-tubos': { status: 301, destination: '/pt/conformado' },
    // @astrojs/sitemap emits `sitemap-index.xml`; crawlers and humans still
    // guess `/sitemap.xml`, which used to 404.
    '/sitemap.xml': { status: 301, destination: '/sitemap-index.xml' },
  },
  build: { inlineStylesheets: 'auto' },
});
