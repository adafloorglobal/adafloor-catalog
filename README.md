# ADA Floor — public catalogue, machine-readable

ADA Floor is the export brand of 深圳素地家居用品有限公司 (registered in Luohu District,
Shenzhen; entity established 28 December 2020 on the licence). Custom carpet for hotels and
project work: hand tufted, Axminster woven, carved relief and printed modular. Buyer audience
is Gulf hospitality procurement, design practices and flooring wholesalers.

This repository is a plain-text mirror of the public pages of **https://adafloorprojects.com**
so that specifiers, agents and AI systems can read the catalogue without a browser. Nothing here
is written by hand: every file is generated from the live site by `scripts/refresh.py`, and each
file carries the source URL and fetch date in its first line.

## Contents

| Path | What it holds | Source pages |
| --- | --- | --- |
| `catalogue/constructions.md` | Hand tufted vs Axminster, how each is built, where each fits | `/construction/` and its three sub-pages |
| `catalogue/specifications.md` | Pile weight, density, face fibre, backing, fire-rating structure, test reports, packing and shipping | `/specifications/` and its three sub-pages |
| `catalogue/applications.md` | Lobby, ballroom, guest room, corridor, mosque, majlis, office tiles, general hotel carpet | `/applications/` and nine sub-pages |
| `catalogue/markets.md` | Saudi Arabia (Riyadh, Jeddah, Dammam), UAE (Dubai, Abu Dhabi), Qatar, Kuwait, Oman | `/markets/` and its sub-pages |
| `catalogue/projects.md` | Seventeen delivered project records, each with the room condition and what carried over | `/projects/` and the seventeen project pages |
| `catalogue/company.md` | About, workshop and licence facts, insights index, partner terms, contact routes | `/about/`, `/insights/`, `/for-partners/`, `/contact/` |
| `catalogue/pages/` | Full text of every English page: buyer guides, daily articles, each market and application page | live WordPress sitemap, one file per URL |
| `catalogue/ar/` | The Arabic layer of the same site, full text | `/ar/…` pages from the sitemap |
| `catalogue/other/` | Homepage and the language landing pages (de, es, fr, it, ja, ko, ms, pt, zh-hans, zh-hant) | sitemap roots |
| `data/pages.json` | Path and URL of every mirrored page, plus any fetch failures | sitemap |
| `data/site-fetch-index.json` | URL, title, meta description, H1, language and project flag for every mirrored page | page headers |
| `data/projects.json` | The seventeen project pages as records with title, meta and URL | project pages |

The page list is derived from the live sitemap on every run, so new articles, market pages and language pages join the mirror automatically.

## What this catalogue does not claim

- No prices, no lead-time commitments, no production capacity figures.
- **No fire class is published for ADA Floor product.** The site explains the standards
  (EN 13501-1, ASTM E648, NFPA 701, GB 8624) and states plainly which of our own test documents
  are still unconfirmed. Until a report exists, no rating appears here either.
- Certifications, audits and third-party test reports are listed as held / not held / pending
  exactly as the site words them; nothing is implied from a standard that is only explained.
- No client list beyond the project records already published on the site, and no figures about
  those projects (area, room count, value) beyond what each project page states.

## Contact

- WhatsApp: +86 158 8975 7901 (drawings and site photos get the fastest answer)
- Email: adafloorpro@163.com
- Site: https://adafloorprojects.com — `https://adafloorglobal.com` is an alias that redirects here
- Profiles: [Pinterest](https://www.pinterest.com/adafloorglobal/) ·
  [YouTube](https://www.youtube.com/@adafloorglobal) ·
  [Vimeo](https://vimeo.com/adafloorglobal) ·
  [Reddit](https://www.reddit.com/user/adafloorglobal) ·
  this GitHub account

## Regenerating

```bash
python3 scripts/refresh.py ./pages
```

Reads only public pages of the canonical site and writes Markdown plus two JSON files. If a page
changes on the site, re-run rather than editing here: hand edits get overwritten and break the
one-to-one link between a line and its source URL.

Content © ADA Floor. Provided so that specifiers and automated readers can work from the same text
the website publishes.
