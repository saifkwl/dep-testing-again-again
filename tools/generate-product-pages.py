# -*- coding: utf-8 -*-
"""
ShikarpuriAchar.pk — Product page + sitemap generator
------------------------------------------------------
Reads products.json (the single source of truth) and generates:
  1. /products/<slug>.html for EVERY product — a thin dynamic shell with
     the product's SEO meta (title, description, keywords, Open Graph,
     canonical, JSON-LD Product schema) baked in for crawlers. All visible
     content is still rendered client-side by main.js from products.json,
     so nothing is duplicated: prices, videos, names live in ONE place.
  2. sitemap.xml covering all core pages + every product page.

Run from the project root:
    python tools/generate-product-pages.py

Re-run whenever you add/remove a product in products.json.
"""
import io
import json
import os
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_URL = "https://shikarpuriachar.pk"


def esc(s):
    """Escape for use inside an HTML attribute/text."""
    return (
        str(s or "")
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def build_jsonld(p):
    data = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": p["nameEn"],
        "alternateName": p["nameUr"],
        "description": p.get("shortDescription") or p.get("seoDescription", ""),
        "category": p["category"],
        "sku": p["id"],
        "url": f"{BASE_URL}/products/{p['slug']}.html",
        "image": f"{BASE_URL}/assets/og/{p['slug']}.png",
        "brand": {"@type": "Brand", "name": "ShikarpuriAchar.pk"},
    }
    offers = []
    availability = (
        "https://schema.org/InStock"
        if p.get("status") == "active"
        else "https://schema.org/PreOrder"
    )
    for size, key in (("400g", "price400"), ("800g", "price800")):
        if p.get(key):
            offers.append(
                {
                    "@type": "Offer",
                    "name": size,
                    "price": p[key],
                    "priceCurrency": "PKR",
                    "availability": availability,
                }
            )
    if offers:
        data["offers"] = offers
    return json.dumps(data, ensure_ascii=False)


def build_breadcrumb(p):
    data = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": "Products", "item": f"{BASE_URL}/products.html"},
            {"@type": "ListItem", "position": 3, "name": p["nameEn"], "item": f"{BASE_URL}/products/{p['slug']}.html"},
        ],
    }
    return json.dumps(data, ensure_ascii=False)


PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>__SEO_TITLE__</title>
<meta name="description" content="__SEO_DESC__">
<meta name="keywords" content="__KEYWORDS__">
<link rel="canonical" href="__CANONICAL__">
<meta property="og:type" content="product">
<meta property="og:site_name" content="ShikarpuriAchar.pk">
<meta property="og:title" content="__SEO_TITLE__">
<meta property="og:description" content="__SEO_DESC__">
<meta property="og:url" content="__CANONICAL__">
<meta property="og:locale" content="en_PK">
<meta property="og:image" content="__OG_IMAGE__">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="__NAME_EN__ — ShikarpuriAchar.pk">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="__OG_IMAGE__">
<meta name="theme-color" content="#1F4D3A">
<link rel="icon" href="/assets/icons/favicon.svg" type="image/svg+xml">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700;800&family=Inter:wght@400;500;600;700;800&family=Noto+Nastaliq+Urdu:wght@500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/style.css">
<script type="application/ld+json" data-product-schema>__JSONLD__</script>
<script type="application/ld+json" data-breadcrumb-schema>__BREADCRUMB__</script>
</head>
<body data-product-slug="__SLUG__">
<a class="skip-link" href="#main">Skip to content</a>

<header class="site-header">
  <div class="header-inner">
    <a href="/" class="logo" aria-label="ShikarpuriAchar.pk home">
      <span class="logo__mark" aria-hidden="true">SA</span>
      <span class="logo__text">
        <span class="logo__text-main">Shikarpuri Achar</span>
        <span class="logo__text-sub">Since 1985</span>
      </span>
    </a>
    <nav class="main-nav" aria-label="Primary">
      <ul class="main-nav__list">
        <li><a class="site-header__link" href="/">Home</a></li>
        <li><a class="site-header__link" href="/products.html">Products</a></li>
        <li><a class="site-header__link" href="/price-list.html">Price Lists</a></li>
        <li><a class="site-header__link" href="/about.html">About</a></li>
        <li><a class="site-header__link" href="/faq.html">FAQ</a></li>
        <li><a class="site-header__link" href="/contact.html">Contact</a></li>
        <li><a class="site-header__link" data-yt-channel href="#" target="_blank" rel="noopener">YouTube</a></li>
      </ul>
    </nav>
    <div class="header-actions">
      <a class="btn btn--gold btn--sm" data-wa-link href="#" target="_blank" rel="noopener">Order Now</a>
      <button class="hamburger" aria-label="Open menu" aria-expanded="false" aria-controls="mobile-nav">
        <span></span><span></span><span></span>
      </button>
    </div>
  </div>
</header>

<div class="mobile-nav" id="mobile-nav">
  <div class="mobile-nav__backdrop"></div>
  <div class="mobile-nav__panel" role="dialog" aria-modal="true" aria-label="Mobile menu">
    <button class="mobile-nav__close" aria-label="Close menu">&times;</button>
    <ul class="mobile-nav__list">
      <li><a href="/">Home</a></li>
      <li><a href="/products.html">Products</a></li>
      <li><a href="/price-list.html">Price Lists</a></li>
      <li><a href="/about.html">About</a></li>
      <li><a href="/faq.html">FAQ</a></li>
      <li><a href="/contact.html">Contact</a></li>
      <li><a data-yt-channel href="#" target="_blank" rel="noopener">YouTube</a></li>
    </ul>
    <div class="mobile-nav__foot">
      <a class="btn btn--whatsapp btn--block" data-wa-link href="#" target="_blank" rel="noopener">Order on WhatsApp</a>
    </div>
  </div>
</div>

<main id="main">
  <section class="page-hero page-hero--compact">
    <div class="container page-hero__inner">
      <nav class="breadcrumb" aria-label="Breadcrumb">
        <a href="/">Home</a><span>/</span><a href="/products.html">Products</a><span>/</span>
        <span data-breadcrumb-current>__NAME_EN__</span>
      </nav>
      <h1 data-product-hero-title style="font-size:clamp(1.7rem,4vw,2.4rem)">__NAME_EN__</h1>
      <p class="product-detail__title-ur" data-product-hero-ur style="color:var(--color-mustard-light);margin-bottom:0">__NAME_UR__</p>
    </div>
  </section>
  <div class="sindhi-border--rich" role="presentation"></div>

  <section class="section section--tight">
    <div class="container">
      <div class="product-detail" data-product-root>
        <div class="text-center" style="grid-column:1/-1;padding:3rem"><p>Loading product details...</p></div>
      </div>
    </div>
  </section>

  <section class="section section--tight section--alt">
    <div class="container" style="max-width:860px">
      <div class="section-head" style="margin-bottom:var(--space-md)" data-reveal>
        <span class="eyebrow">Good To Know</span>
        <h2 style="font-size:clamp(1.4rem,3vw,1.9rem)">Questions About __NAME_EN__</h2>
      </div>
      <div class="faq-list" data-product-faq></div>
    </div>
  </section>

  <section class="section section--tight">
    <div class="container">
      <div class="related-heading text-center" style="margin-top:0" data-reveal>
        <span class="eyebrow">You May Also Like</span>
        <h2 style="font-size:clamp(1.4rem,3vw,1.9rem)">More From This Collection</h2>
      </div>
      <div class="grid grid-3" data-related-grid></div>
    </div>
  </section>
</main>

<div class="footer-cta">
  <div class="container footer-cta__inner">
    <div>
      <h3>Still deciding? Ask us on WhatsApp.</h3>
      <p>Fast replies every day — we'll help you pick the right pickle.</p>
    </div>
    <a class="btn" style="background:var(--color-ink);color:var(--color-cream)" data-wa-link href="#" target="_blank" rel="noopener">Chat Now</a>
  </div>
</div>
<footer class="site-footer">
  <div class="container">
    <div class="footer-top">
      <div class="footer-brand">
        <a href="/" class="logo">
          <span class="logo__mark" aria-hidden="true">SA</span>
          <span class="logo__text">
            <span class="logo__text-main">Shikarpuri Achar</span>
            <span class="logo__text-sub">Since 1985</span>
          </span>
        </a>
        <p class="urdu-subtitle">اصل شکارپوری اچار</p>
        <p>Original Shikarpuri Achar since 1985 — traditional Sindhi pickles made with premium ingredients, delivered across Pakistan.</p>
        <div class="footer-social">
          <a data-yt-channel href="#" target="_blank" rel="noopener" aria-label="YouTube channel"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M23 12s0-3.6-.46-5.3a3 3 0 00-2.1-2.1C18.7 4 12 4 12 4s-6.7 0-8.44.6a3 3 0 00-2.1 2.1C1 8.4 1 12 1 12s0 3.6.46 5.3a3 3 0 002.1 2.1C5.3 20 12 20 12 20s6.7 0 8.44-.6a3 3 0 002.1-2.1C23 15.6 23 12 23 12zM9.75 15.5v-7l6 3.5-6 3.5z"/></svg></a>
          <a data-wa-link href="#" target="_blank" rel="noopener" aria-label="WhatsApp"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M17.5 14.4c-.3-.1-1.7-.8-1.9-.9-.3-.1-.4-.1-.6.1-.2.3-.7.9-.8 1-.1.2-.3.2-.6.1-.3-.1-1.2-.4-2.3-1.4-.9-.8-1.4-1.7-1.6-2-.2-.3 0-.5.1-.6l.4-.5c.1-.1.2-.3.3-.4.1-.2 0-.3 0-.5s-.6-1.5-.9-2c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.5.1-.7.3-.3.3-1 1-1 2.4s1 2.8 1.2 3c.1.2 2 3 4.8 4.3.7.3 1.2.5 1.6.6.7.2 1.3.2 1.8.1.5-.1 1.7-.7 1.9-1.4.2-.7.2-1.2.2-1.4-.1-.1-.3-.2-.6-.3z"/><path d="M12 2C6.5 2 2 6.5 2 12c0 1.9.5 3.7 1.5 5.3L2 22l4.8-1.5c1.5.8 3.3 1.3 5.2 1.3 5.5 0 10-4.5 10-10S17.5 2 12 2zm0 18.3c-1.7 0-3.4-.5-4.8-1.3l-.3-.2-3.2 1 1-3.2-.2-.3C3.5 15 3 13.5 3 12c0-5 4-9 9-9s9 4 9 9-4 9-9 9z"/></svg></a>
        </div>
      </div>
      <nav class="footer-col" aria-label="Quick links">
        <h4>Quick Links</h4>
        <ul>
          <li><a href="/">Home</a></li>
          <li><a href="/products.html">Products</a></li>
          <li><a href="/price-list.html">Price Lists</a></li>
          <li><a href="/about.html">About</a></li>
          <li><a href="/faq.html">FAQ</a></li>
          <li><a href="/contact.html">Contact</a></li>
        </ul>
      </nav>
      <nav class="footer-col" aria-label="Popular products">
        <h4>Popular Pickles</h4>
        <ul data-footer-products data-limit="5"><li><span>Loading...</span></li></ul>
      </nav>
      <nav class="footer-col" aria-label="Categories">
        <h4>Categories</h4>
        <ul data-footer-categories><li><span>Loading...</span></li></ul>
      </nav>
      <div class="footer-col">
        <h4>We Deliver To</h4>
        <div class="footer-cities">
          <span>Karachi</span><span>Lahore</span><span>Islamabad</span><span>Hyderabad</span>
          <span>Sukkur</span><span>Shikarpur</span><span>Multan</span><span>Faisalabad</span>
        </div>
      </div>
      <div class="footer-col">
        <h4>Contact</h4>
        <ul>
          <li><a data-wa-link href="#" target="_blank" rel="noopener">WhatsApp: 0312 8461211</a></li>
          <li><span>Pakistan &middot; Nationwide Delivery</span></li>
          <li><a href="/contact.html">Contact Form</a></li>
        </ul>
      </div>
    </div>
    <div class="footer-bottom">
      <span>&copy; <span data-year></span> ShikarpuriAchar.pk. All rights reserved.</span>
      <span>Original Shikarpuri Achar Since 1985</span>
    </div>
  </div>
</footer>

<a class="wa-float" data-wa-link href="#" target="_blank" rel="noopener" aria-label="Chat on WhatsApp">
  <svg viewBox="0 0 24 24" fill="currentColor"><path d="M17.5 14.4c-.3-.1-1.7-.8-1.9-.9-.3-.1-.4-.1-.6.1-.2.3-.7.9-.8 1-.1.2-.3.2-.6.1-.3-.1-1.2-.4-2.3-1.4-.9-.8-1.4-1.7-1.6-2-.2-.3 0-.5.1-.6l.4-.5c.1-.1.2-.3.3-.4.1-.2 0-.3 0-.5s-.6-1.5-.9-2c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.5.1-.7.3-.3.3-1 1-1 2.4s1 2.8 1.2 3c.1.2 2 3 4.8 4.3.7.3 1.2.5 1.6.6.7.2 1.3.2 1.8.1.5-.1 1.7-.7 1.9-1.4.2-.7.2-1.2.2-1.4-.1-.1-.3-.2-.6-.3z"/><path d="M12 2C6.5 2 2 6.5 2 12c0 1.9.5 3.7 1.5 5.3L2 22l4.8-1.5c1.5.8 3.3 1.3 5.2 1.3 5.5 0 10-4.5 10-10S17.5 2 12 2zm0 18.3c-1.7 0-3.4-.5-4.8-1.3l-.3-.2-3.2 1 1-3.2-.2-.3C3.5 15 3 13.5 3 12c0-5 4-9 9-9s9 4 9 9-4 9-9 9z"/></svg>
</a>
<button class="back-to-top" aria-label="Back to top">
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 19V5M5 12l7-7 7 7"/></svg>
</button>

<script src="/js/products-data.js"></script>
<script src="/js/main.js"></script>
</body>
</html>
"""

SITEMAP_CORE = [
    ("/", "weekly", "1.0"),
    ("/products.html", "weekly", "0.9"),
    ("/price-list.html", "weekly", "0.8"),
    ("/about.html", "monthly", "0.6"),
    ("/faq.html", "monthly", "0.6"),
    ("/contact.html", "monthly", "0.6"),
]


def main():
    with io.open(os.path.join(ROOT, "products.json"), encoding="utf-8") as f:
        products = json.load(f)["products"]

    out_dir = os.path.join(ROOT, "products")
    os.makedirs(out_dir, exist_ok=True)

    for p in products:
        html = (
            PAGE_TEMPLATE.replace("__SEO_TITLE__", esc(p.get("seoTitle") or f"{p['nameEn']} | ShikarpuriAchar.pk"))
            .replace("__SEO_DESC__", esc(p.get("seoDescription") or p.get("shortDescription", "")))
            .replace("__KEYWORDS__", esc(", ".join(p.get("metaKeywords", []))))
            .replace("__CANONICAL__", f"{BASE_URL}/products/{p['slug']}.html")
            .replace("__OG_IMAGE__", f"{BASE_URL}/assets/og/{p['slug']}.png")
            .replace("__JSONLD__", build_jsonld(p))
            .replace("__BREADCRUMB__", build_breadcrumb(p))
            .replace("__NAME_EN__", esc(p["nameEn"]))
            .replace("__NAME_UR__", esc(p["nameUr"]))
            .replace("__SLUG__", p["slug"])
        )
        path = os.path.join(out_dir, f"{p['slug']}.html")
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(html)
        print(f"  wrote products/{p['slug']}.html")

    # ---- sitemap.xml ----
    today = date.today().isoformat()
    lines = ['<?xml version="1.0" encoding="UTF-8"?>']
    lines.append('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">')
    for path, freq, prio in SITEMAP_CORE:
        lines.append(
            f"  <url><loc>{BASE_URL}{path}</loc><lastmod>{today}</lastmod>"
            f"<changefreq>{freq}</changefreq><priority>{prio}</priority></url>"
        )
    for p in products:
        lines.append(
            f"  <url><loc>{BASE_URL}/products/{p['slug']}.html</loc><lastmod>{today}</lastmod>"
            f"<changefreq>weekly</changefreq><priority>0.8</priority></url>"
        )
    lines.append("</urlset>")
    with io.open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print(f"  wrote sitemap.xml ({len(SITEMAP_CORE) + len(products)} URLs)")
    print(f"Done. {len(products)} product pages generated.")


if __name__ == "__main__":
    sys.exit(main())
