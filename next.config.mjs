import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { dirname, join } from 'node:path'

const here = dirname(fileURLToPath(import.meta.url))

// tools/clean_urls.py owns the public URL shape. Read it here so the routing
// table and the links inside the HTML can never drift apart.
const urlMap = JSON.parse(readFileSync(join(here, 'tools/url-map.json'), 'utf8'))

// clean path (e.g. /sip-calculator) -> static file (e.g. /site/tools/sip-calculator.html)
const cleanRewrites = Object.entries(urlMap).map(([clean, file]) => ({ source: clean, destination: file }))

// The same table, inverted, retires the .html URLs that Google already has.
const htmlRedirects = Object.entries(urlMap).map(([clean, file]) => ({
  source: file,
  destination: clean,
  permanent: true,
}))

// Calculators that were published and then retired (see tools/clean_urls.py).
// Their clean URL and its .html twin both redirect to the surviving page, so a
// URL Google has already indexed consolidates instead of 404ing.
const retired = JSON.parse(readFileSync(join(here, 'tools/retired-urls.json'), 'utf8'))
const retiredRedirects = Object.entries(retired).flatMap(([from, to]) => [
  { source: from, destination: to, permanent: true },
  { source: `/site/tools${from}.html`, destination: to, permanent: true },
])

/** The static pages under /site are the site of record, so they win over the
 * unused App Router blog scaffold that also declares /blog. */
/** Content Security Policy.
 *
 * The site is a set of static pages with their logic inline, so 'unsafe-inline'
 * is required for scripts and styles; hashes would have to be regenerated for
 * all 111 files on every edit. The policy still blocks the important classes of
 * attack: no framing (clickjacking), no object embeds, and no form posts to
 * another origin.
 *
 * Google AdSense and its Google-certified consent message need their own
 * script, frame, image and connect origins, or the loader is blocked and no ad
 * ever renders. `img-src` has to allow plain `https:` because ad creatives are
 * served from whichever advertiser CDN wins the auction. */
const csp = [
  "default-src 'self'",
  "script-src 'self' 'unsafe-inline' https://www.googletagmanager.com https://*.googlesyndication.com https://*.doubleclick.net https://*.googleadservices.com https://*.googletagservices.com https://adservice.google.com https://*.adtrafficquality.google https://*.google.com https://fundingchoicesmessages.google.com",
  "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com",
  "font-src 'self' https://fonts.gstatic.com",
  "img-src 'self' data: https:",
  // script.google.com is the contact form's Apps Script endpoint; it
  // answers from script.googleusercontent.com after the redirect.
  "connect-src 'self' https://www.google-analytics.com https://analytics.google.com https://region1.google-analytics.com https://*.google-analytics.com https://www.googletagmanager.com https://script.google.com https://script.googleusercontent.com https://*.googlesyndication.com https://*.doubleclick.net https://*.googleadservices.com https://adservice.google.com https://*.adtrafficquality.google https://*.google.com https://fundingchoicesmessages.google.com",
  // Ad units and the consent message render inside third-party iframes.
  "frame-src https://*.doubleclick.net https://*.googlesyndication.com https://*.googleadservices.com https://*.googletagservices.com https://*.adtrafficquality.google https://*.google.com https://fundingchoicesmessages.google.com",
  // The PWA needs to load its manifest and its service worker.
  "manifest-src 'self'",
  "worker-src 'self'",
  "frame-ancestors 'none'",
  "base-uri 'self'",
  "form-action 'self'",
  "object-src 'none'",
  "upgrade-insecure-requests",
].join('; ')

const securityHeaders = [
  { key: 'Content-Security-Policy', value: csp },
  { key: 'X-Frame-Options', value: 'DENY' },
  { key: 'X-Content-Type-Options', value: 'nosniff' },
  { key: 'Referrer-Policy', value: 'strict-origin-when-cross-origin' },
  { key: 'Permissions-Policy', value: 'camera=(), microphone=(), geolocation=(), payment=()' },
]

/** @type {import('next').NextConfig} */
const nextConfig = {
  typescript: {
    ignoreBuildErrors: true,
  },
  images: {
    unoptimized: true,
  },
  async headers() {
    return [{ source: '/:path*', headers: securityHeaders }]
  },
  async rewrites() {
    return {
      // beforeFiles keeps a clean URL in the address bar; afterFiles would
      // resolve the destination first and expose /site/*.html again.
      beforeFiles: [
        { source: '/', destination: '/site/index.html' },
        ...cleanRewrites,
      ],
      afterFiles: [],
      fallback: [],
    }
  },
  async redirects() {
    return [
      ...retiredRedirects,
      ...htmlRedirects,
      // /site/index.html is served directly as well as /, which is the same
      // page twice. The canonical tag already points home, but a redirect is
      // stronger: it stops Google spending crawl budget on a duplicate and
      // consolidates every signal on /.
      { source: '/site/index.html', destination: '/', permanent: true },
      // The bare /site path also served the home page, byte for byte the same
      // document as /. Exact matches only: /site/style.css and friends must
      // keep working, so this is not a /site/:path* wildcard.
      { source: '/site', destination: '/', permanent: true },
      { source: '/site/', destination: '/', permanent: true },
      // Static blog posts live at the root now.
      { source: '/site/blog-:slug.html', destination: '/:slug', permanent: true },
      { source: '/calculators', destination: '/', permanent: true },
      // The five Day-1 keyword pages first shipped as /keyword-<slug>, which
      // matched neither the plan's URL nor the query, and Google never indexed
      // any of them (all five read "URL is unknown to Google"). The pages now
      // live at /<slug>; the old prefix consolidates onto them.
      { source: '/keyword-shark-tank-valuation-calculator-in-crores',
        destination: '/shark-tank-valuation-calculator-in-crores', permanent: true },
      { source: '/keyword-how-much-equity-to-give-for-1-crore',
        destination: '/how-much-equity-to-give-for-1-crore', permanent: true },
      { source: '/keyword-boat-valuation-shark-tank',
        destination: '/boat-valuation-shark-tank', permanent: true },
      { source: '/keyword-burn-rate-calculator-india',
        destination: '/burn-rate-calculator-india', permanent: true },
      { source: '/keyword-royalty-deal-calculator-shark-tank',
        destination: '/royalty-deal-calculator-shark-tank', permanent: true },
      // /digital-products was the product hub. It is retired: the
      // product page is now the only page that sells and delivers the
      // model, so the old URL redirects rather than competing with it.
      { source: '/digital-products',
        destination: '/digital-products/indian-business-financial-model',
        permanent: true },
      { source: '/site/digital-products.html',
        destination: '/digital-products/indian-business-financial-model',
        permanent: true },
    ]
  },
}

export default nextConfig
