#!/usr/bin/env python3
"""
Builds the Contractors & Trades hub page and its first three posts, then wires them
into the blog index, the sitemap, and the Services menus on every page.

Run from the repo root:   python3 tools/build_trades.py

Why this lives in the repo: the earlier Python pipeline for this site lived only in a
temporary workspace and was lost when that workspace was cleared. This script instead
templates from the LIVE pages (an existing post for the article shell, an existing
service page for the service shell), so the shared head/header/footer are always
whatever is currently deployed. It is idempotent: re-running it regenerates the four
pages and leaves already-patched files alone.

Photos (added Dec 2026): every post gets a card thumbnail, a hero image and a social
share image from assets/img/blog/, named <slug>-card.webp (800x400), <slug>-hero.webp
(1520x760) and <slug>-og.jpg (1200x630). The PHOTOS table below is the single list of
which posts have them; add a row (and the three files) when you add a post. The image
files are binary and have to be uploaded through GitHub's web UI; this script only
writes the HTML that references them.

Every Minnesota tax and licensing statement in the content below was taken from the
named primary source on the date shown. Change nothing in those passages without
re-reading the source.
"""
import re, json, pathlib, html

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://mnbookkeepingguys.com"
TODAY = "2026-11-30"
TODAY_LONG = "November 30, 2026"
CATEGORY = "Contractors & Trades"

def read(f):  return (ROOT / f).read_text(encoding="utf-8")
def write(f, s): (ROOT / f).write_text(s, encoding="utf-8")

# ----------------------------------------------------------------------------- shell
def shell(donor):
    s = read(donor)
    return dict(
        pre   = s[: s.index("<head>")],
        head  = s[s.index("<head>") : s.index("</head>") + 7],
        mid   = s[s.index("</head>") + 7 : s.index("<main")],
        tail  = s[s.index("</main>") + 7 :],
    )

def strip_ld(head, types):
    """Remove the donor's JSON-LD blocks of the given @types; keep the business block."""
    def keep(m):
        return not any(f'"@type": "{t}"' in m.group(0) for t in types)
    out, pos = [], 0
    for m in re.finditer(r'<script type="application/ld\+json">.*?</script>\n?', head, re.S):
        out.append(head[pos:m.start()])
        if keep(m): out.append(m.group(0))
        pos = m.end()
    out.append(head[pos:])
    return "".join(out)

def ld(obj):
    return '<script type="application/ld+json">\n' + json.dumps(obj, indent=1, ensure_ascii=False) + '\n</script>'

def build_head(donor_head, *, slug, title, desc, ld_blocks, strip, image=None):
    h = strip_ld(donor_head, strip)
    url = f"{SITE}/{slug}"
    if image: h = set_social_image(h, slug, image)
    def e(x, quote=True):  # house style: plain apostrophes in attributes
        x = x.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        return x.replace('"', "&quot;") if quote else x
    h = re.sub(r"<title>.*?</title>", f"<title>{e(title)}</title>", h, flags=re.S)
    h = re.sub(r'<meta name="description" content="[^"]*"', f'<meta name="description" content="{e(desc, quote=True)}"', h)
    h = re.sub(r'<link rel="canonical" href="[^"]*"', f'<link rel="canonical" href="{url}"', h)
    h = re.sub(r'<meta property="og:title" content="[^"]*"', f'<meta property="og:title" content="{e(title, quote=True)}"', h)
    h = re.sub(r'<meta property="og:description" content="[^"]*"', f'<meta property="og:description" content="{e(desc, quote=True)}"', h)
    h = re.sub(r'<meta property="og:url" content="[^"]*"', f'<meta property="og:url" content="{url}"', h)
    h = re.sub(r'<meta name="twitter:title" content="[^"]*"', f'<meta name="twitter:title" content="{e(title, quote=True)}"', h)
    h = re.sub(r'<meta name="twitter:description" content="[^"]*"', f'<meta name="twitter:description" content="{e(desc, quote=True)}"', h)
    blocks = "\n".join(ld(b) for b in ld_blocks)
    return h.replace("</head>", blocks + "\n</head>")

def crumbs(*items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u}
                                for i, (n, u) in enumerate(items)]}

def words(html_):
    t = re.sub(r"<[^>]+>", " ", html_); t = re.sub(r"&[a-z]+;", " ", t)
    return len(t.split())

def plain(html_):
    t = re.sub(r"<[^>]+>", "", html_)
    return html.unescape(re.sub(r"\s+", " ", t)).strip()

# ----------------------------------------------------------------------------- photos
IMG_DIR = "assets/img/blog"
PHOTOS = {  # slug -> alt text for the hero (the card copy is decorative: its heading carries the meaning)
    # All from Pexels under the Pexels License (free for commercial use, no attribution required);
    # photographer and source recorded anyway. Derivatives are made by tools/make_photos.py.
    "landscaping-bookkeeping-minnesota": dict(alt="A push mower cutting a lawn in low evening sun",
        credit="Magic K", src="https://www.pexels.com/photo/a-person-using-a-lawn-mower-6728919/"),
    "plumbing-heating-contractor-bookkeeping-minnesota": dict(alt="A plumber in work gloves fitting a valve to a radiator",
        credit="Sergei Starostin", src="https://www.pexels.com/photo/professional-plumber-installing-a-radiator-pipe-29226620/"),
    "moving-company-bookkeeping-minnesota": dict(alt="Two movers loading a sofa into the back of a moving van",
        credit="RDNE Stock project", src="https://www.pexels.com/photo/man-in-blue-long-sleeve-shirt-sitting-on-green-car-seat-7464689/"),
    "ramp-company-cards-small-business": dict(alt="A laptop showing a spending summary next to a stack of company cards",
        credit="Nataliya Vaitkevich", src="https://www.pexels.com/photo/businessman-people-laptop-office-8062355/"),
    "bookkeeping-habits-small-business": dict(alt="A hand working through monthly figures with a calculator, notebook and phone on a desk",
        credit="kaboompics", src="https://www.pexels.com/photo/bookkeeper-writing-down-on-paper-while-using-calculator-4476375/"),
    "quickbooks-online-vs-desktop-enterprise": dict(alt="A laptop open to a spreadsheet beside a row of binders",
        credit="Mikhail Nilov", src="https://www.pexels.com/photo/a-person-with-a-laptop-8296982/"),
    "small-business-kpis-to-watch-monthly": dict(alt="A printed page of charts held up next to a laptop and calculator",
        credit="Jakub Zerdzicki", src="https://www.pexels.com/photo/man-hand-with-pencil-holding-sheet-with-graphs-20726163/"),
}
GENERIC_OG = f"{SITE}/assets/img/og-image.png"

def og_url(slug):  return f"{SITE}/{IMG_DIR}/{slug}-og.jpg"

def hero_html(slug, alt):
    """Hero figure for the top of a post. Inline styles only, so it needs no stylesheet change
    (CSS_VER stays at 4) and degrades to a plain full-width image without them."""
    a = alt.replace("&", "&amp;").replace('"', "&quot;")
    return (f'      <figure class="post-hero" style="margin:0 0 1.5rem;">\n'
            f'        <img src="/{IMG_DIR}/{slug}-hero.webp" srcset="/{IMG_DIR}/{slug}-card.webp 800w, /{IMG_DIR}/{slug}-hero.webp 1520w" '
            f'sizes="(min-width: 760px) 720px, calc(100vw - 40px)" width="1520" height="760" alt="{a}" fetchpriority="high" decoding="async" '
            f'style="width:100%;height:auto;border-radius:16px;display:block;" />\n'
            f'      </figure>\n')

def card_img(slug):
    # the wrapper is given display:block inline: as a grid container, .thumb would not let height:100% resolve
    return (f'<img src="/{IMG_DIR}/{slug}-card.webp" width="800" height="400" alt="" loading="lazy" decoding="async" '
            f'style="width:100%;height:100%;object-fit:cover;display:block;" />')

def set_social_image(page, slug, alt):
    """Point og:image, twitter:image, og:image:alt and the Article schema image at the post's own photo.
    The AccountingService block's image is the business's and is left alone."""
    u = og_url(slug); a = alt.replace("&", "&amp;").replace('"', "&quot;")
    page = re.sub(r'(<meta property="og:image" content=")[^"]*(")', rf'\g<1>{u}\g<2>', page)
    page = re.sub(r'(<meta name="twitter:image" content=")[^"]*(")', rf'\g<1>{u}\g<2>', page)
    page = re.sub(r'(<meta property="og:image:alt" content=")[^"]*(")', rf'\g<1>{a}\g<2>', page)
    def fix(m):
        b = m.group(0)
        return b.replace(GENERIC_OG, u) if '"@type": "Article"' in b else b
    return re.sub(r'<script type="application/ld\+json">.*?</script>', fix, page, flags=re.S)

META_ANCHOR = '      <p class="meta">By <a href="/about#paul-mansur">'

def patch_legacy_posts():
    """Give the posts this script does not generate the same hero and social image. Idempotent."""
    changed = []
    for slug, ph in PHOTOS.items():
        if any(p["slug"] == slug for p in POSTS): continue
        f = ROOT / f"{slug}.html"; s = f.read_text(encoding="utf-8")
        if f"{slug}-hero.webp" in s: continue
        assert s.count(META_ANCHOR) == 1, f"{slug}: byline anchor not unique"
        s = s.replace(META_ANCHOR, hero_html(slug, ph["alt"]) + META_ANCHOR)
        s = set_social_image(s, slug, ph["alt"])
        f.write_text(s, encoding="utf-8"); changed.append(slug)
    return changed

def patch_blog_photos():
    """Swap each blog card's icon header for its photo, for every card whose post has one. Idempotent."""
    s = read("blog.html"); n = 0
    def fix(m):
        nonlocal n
        block = m.group(0); slug = re.search(r'<h3><a href="/([^"]+)">', block)
        if not slug or slug.group(1) not in PHOTOS or "-card.webp" in block: return block
        n += 1
        return re.sub(r'<div class="thumb">.*?</div>', lambda _: f'<div class="thumb" style="display:block;">{card_img(slug.group(1))}</div>', block, count=1, flags=re.S)
    s2 = re.sub(r'<article class="card post-card reveal">.*?</article>', fix, s, flags=re.S)
    if n: write("blog.html", s2)
    return n

# ----------------------------------------------------------------------------- posts
AUTHOR_BOX = """      <aside class="author-box">
        <img src="assets/img/logo-140.webp" width="64" height="64" alt="" loading="lazy" />
        <div>
          <b>Paul Mansur, CPA (Inactive)</b>
          <p>Founder of MN Bookkeeping Guy. Paul brings 15+ years of accounting experience to helping Minnesota small-business owners get clean books, clear reporting and a real person to call. <a href="/about">About Paul</a> &middot; <a href="https://www.linkedin.com/in/josephmansur/" rel="noopener" target="_blank">LinkedIn</a></p>
        </div>
      </aside>"""

def post_page(donor, *, slug, title, short, h1, desc, body_html, cta, footnote):
    sh = shell(donor)
    n = words(body_html); mins = max(4, round(n / 200))
    photo = PHOTOS.get(slug); hero = hero_html(slug, photo["alt"]) if photo else ""
    main = f"""<main id="main" tabindex="-1">
  <section class="page-head">
    <div class="container article">
      <p class="crumb"><a href="/">Home</a> / <a href="/blog">Blog</a> / Article</p>
      <h1>{h1}</h1>
    </div>
  </section>

  <section class="section">
    <div class="container article">
{hero}      <p class="meta">By <a href="/about#paul-mansur">Paul Mansur, CPA (Inactive)</a> &middot; <time datetime="{TODAY}">{TODAY_LONG}</time> &middot; {CATEGORY} &middot; {mins} min read</p>

{body_html}

      <p class="mt-2">This article is part of our guide to <a href="/contractor-bookkeeping">bookkeeping for contractors and trades in Minnesota</a>.</p>
{AUTHOR_BOX}
      <p class="mt-2"><a class="btn btn--primary" href="/contact">{cta}</a></p>

      <p class="form-note mt-2">{footnote}</p>
    </div>
  </section>
</main>"""
    url = f"{SITE}/{slug}"
    article = {"@context": "https://schema.org", "@type": "Article", "headline": plain(h1), "description": desc,
               "image": [og_url(slug) if photo else GENERIC_OG],
               "author": {"@type": "Person", "@id": f"{SITE}/about#paul-mansur", "name": "Paul Mansur",
                          "honorificSuffix": "CPA (Inactive)", "url": f"{SITE}/about",
                          "sameAs": ["https://www.linkedin.com/in/josephmansur/"]},
               "publisher": {"@type": "Organization", "@id": f"{SITE}/#business", "name": "MN Bookkeeping Guy",
                             "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/img/logo-primary.png"}},
               "datePublished": TODAY, "dateModified": TODAY, "mainEntityOfPage": url,
               "articleSection": CATEGORY, "inLanguage": "en-US"}
    head = build_head(sh["head"], slug=slug, title=short, desc=desc, strip=["BreadcrumbList", "Article"],
                      ld_blocks=[crumbs(("Home", SITE + "/"), ("Blog", SITE + "/blog"), (plain(h1), url)), article],
                      image=photo and photo["alt"])
    write(f"{slug}.html", sh["pre"] + head + sh["mid"] + main + sh["tail"])
    return n

# --- Post 1: landscaping ------------------------------------------------------------
LANDSCAPING = """      <p>A Minnesota landscaping company earns most of a year's revenue between the last frost and the first one. The trucks, the loan payments and the insurance don't take the winter off. That single fact should shape how the books are built — and in our experience it usually doesn't. The books get set up like a retail shop, with one revenue line and one pile of expenses, and the owner finds out in February what the season actually made.</p>
      <p>This is the version we'd build instead. It covers the three things that matter most for a landscaper in this state: the sales-tax rules that are specific to this trade, the fact that you are almost certainly running two different businesses under one name, and the cash-flow math of a season that has to carry a winter.</p>

      <h2>Mowing is taxable. Plowing isn't.</h2>
      <p>Minnesota taxes some of what a landscaper does and not the rest, and the line runs straight through most companies' service lists. The Department of Revenue's own guide — updated February 2026 — puts it this way: lawn, garden and tree services are taxable when they are provided by someone in the business of providing them. Landscape <em>construction</em> is a different animal: <strong>a landscape construction contract is not taxable.</strong></p>
      <p>Here is roughly how that falls out for a typical company, straight from the Department's list:</p>
      <ul>
        <li><strong>Taxable:</strong> mowing and trimming, aerating, dethatching, fertilizing, weed and insect spraying, spring and fall cleanup, raking, reseeding an existing lawn, spreading mulch on existing beds, seasonal switch-outs of annuals, and tree and shrub trimming, pruning and removal — including stump grinding. The guide specifically notes tree removal is taxable even when it's storm cleanup.</li>
        <li><strong>Not taxable:</strong> an initial landscaping project under a construction contract, initial seeding or sod, planting trees and shrubs (which the Department says is "always considered real property improvement"), installing or repairing irrigation systems — and <strong>snow plowing and shoveling.</strong> Spreading ice melt or sand isn't taxable either, though you owe tax on the salt and sand you use.</li>
      </ul>
      <p>So a company that mows all summer and plows all winter is collecting sales tax for half the year and not the other half. A company that installs a patio and then maintains the beds around it is doing a nontaxable job followed by a taxable one for the same customer. Your invoicing and your accounting system both have to know the difference, item by item. If they don't, you are either collecting tax you shouldn't — which customers can claim back — or failing to collect tax you owe, which the Department will eventually want with interest.</p>
      <p>One thing the guide does <em>not</em> give you: a formula for a single bundled price that covers both. If you sell a spring package that includes a nontaxable planting and a taxable cleanup, get advice before you bundle it — or quote the two pieces separately, which is cleaner for the books anyway.</p>
      <!-- PAUL: a real example of a client who was charging tax on installs (or not charging on maintenance) and what it cost to fix would be ideal here. -->

      <h2>The use-tax trap on materials</h2>
      <p>The materials side has its own rule, and it catches people who are otherwise doing everything right. For taxable maintenance work, you can buy fertilizer, seed, plants and pesticides exempt from sales tax using a Certificate of Exemption (Form ST3). For construction work, the rule flips: <strong>you pay sales or use tax on the plants, trees, shrubs, sod and other materials used to complete the contract</strong>, and you don't charge the customer tax on them.</p>
      <p>The trap is in between. The Department's own example is soil: bought exempt for maintenance, then some of it goes into an installation job. You now owe use tax on the soil that went into the install, and you're supposed to report it on your sales and use tax return. Nobody does this by memory in October for a job in May. It only works if the bookkeeping tracks materials by what they were used for — which is one more reason job costing isn't optional in this trade.</p>

      <h2>You're running two businesses. Your P&amp;L should say so.</h2>
      <p>Recurring maintenance and installation projects have almost nothing in common financially. Maintenance is route-based: the question is whether a given route, with its drive time and its crew, makes money per visit. Installs are job-based: the question is whether the labor, materials, equipment hours and any subcontractors on <em>that</em> patio came in under the quote.</p>
      <p>When both run through one revenue line, the strong side hides the weak one. We've seen plenty of companies where the maintenance book was quietly subsidizing installs priced too thin — or the reverse — and the owner only knew the total. The fix is not complicated: set up <a href="/integrations#quickbooks">QuickBooks</a> with classes or locations for maintenance versus construction, and track installs as jobs with their own costs. From then on the monthly reports show two gross margins instead of one, and pricing decisions get a lot easier.</p>
      <blockquote>If you can't say which of your two businesses made money last month, you don't have a pricing problem yet. You have a bookkeeping problem that's about to become one.</blockquote>

      <h2>Cash flow: the season has to carry the winter</h2>
      <p>Three things make a landscaper's cash different from a year-round business, and all three show up in the books if you let them.</p>
      <p><strong>Prepaid seasonal contracts are not income yet.</strong> When a customer pays for the season in March, that's a liability you work off visit by visit. Record it as deferred revenue and recognize it as the work happens. Companies that treat March's prepayments as March's income have a wonderful spring and a confusing August.</p>
      <p><strong>Winter revenue is weather.</strong> If you plow, you know a brown December. Snow revenue is real but it isn't plannable the way a mowing route is, and it's nontaxable while your mowing is taxable — so it needs its own line. Budget it conservatively and treat a heavy winter as a bonus, not a baseline.</p>
      <p><strong>Know your October number.</strong> Add up every fixed cost from November through March — equipment payments, insurance, the owner's draw, the shop lease, the crew you keep on — and that's the cash you need in the bank when the last mower is winterized. We build a rolling twelve-month cash forecast for seasonal clients precisely so that number is known in June, while there's still time to do something about it.</p>
      <!-- PAUL: the "October number" is the spot for a real figure or a real story — a client who ran short in February, or one who now sets the target in June. -->

      <h2>Crews and payroll</h2>
      <p>Seasonal hiring means the payroll is lumpy, overtime piles up in May and June, and the workers' compensation picture changes with the work — plowing and tree work are rated differently from mowing, and your carrier will care which hours went where. If you bring in seasonal workers on visas, the timing and the paperwork have payroll consequences that need to be planned, not discovered. And for install jobs, labor hours have to be captured by job, or job costing is fiction. A crew that logs hours to a job in the field is worth more to the books than any software.</p>

      <h2>Equipment</h2>
      <p>Mowers, skid steers, trucks and trailers are where a landscaper's balance sheet lives. Each piece is an asset that depreciates, usually with a loan behind it whose payments have to be split between principal and interest in the books. Fuel is a meaningful cost worth tracking by equipment type rather than as one lump. And a maintenance reserve — money set aside monthly for the repair that's coming — turns an emergency into a line item. The tax treatment of equipment purchases, including any accelerated deductions, is a conversation for your tax preparer before year-end, not after; the books just need to make the purchase date, cost and financing obvious.</p>

      <h2>A monthly rhythm that works for landscapers</h2>
      <ul class="checklist">
        <li>Bank, credit card and loan accounts reconciled, and financials in your hands by the 10th</li>
        <li>Sales tax filed on time, with taxable and nontaxable services separated by item</li>
        <li>Gross margin reported separately for maintenance and for installs, with install jobs costed</li>
        <li>Deferred revenue rolled forward as prepaid contracts are worked off</li>
        <li>Accounts receivable aging reviewed — commercial accounts pay slowly and the balance builds</li>
        <li>Cash forecast updated, with the October number front and center</li>
      </ul>
      <p>That rhythm is the whole job. It's what <a href="/services">monthly bookkeeping</a> looks like when it's built for this trade instead of adapted from a template, and it's what the <a href="/controller-services">month-end close</a> delivers when the numbers are the point rather than the paperwork.</p>"""

# --- Post 2: plumbing & heating -----------------------------------------------------
PLUMBING = """      <p>A residential plumbing and heating shop is really two businesses sharing a parking lot. One of them runs service calls: high volume, small tickets, flat-rate pricing and a dispatcher. The other installs furnaces, boilers, water heaters and air conditioners: big tickets, deposits, financing, permits and a different kind of risk. In Minnesota the heating side has a winter it can count on and the cooling side has a summer, and both have shoulder seasons that test the bank account.</p>
      <p>The books for a shop like this have three jobs: get the sales tax right, because this trade has a rule that surprises people; show which of the two businesses is actually making money; and keep the cash honest through the slow months. Here's how we'd build them.</p>

      <h2>Don't put sales tax on that furnace invoice</h2>
      <p>This is the one that catches the most contractors, and the Minnesota Department of Revenue is unusually direct about it. Furnaces, boilers, heating systems, central air conditioning, water heaters and plumbing are all on the Department's list of <strong>building materials</strong> — things that become part of real property when they're installed. And for real-property work, the rule is:</p>
      <ul>
        <li><strong>You pay sales or use tax on the materials when you buy them.</strong> If your supplier didn't charge Minnesota tax, you owe use tax on the purchase.</li>
        <li><strong>Construction labor is not taxable.</strong> Neither is the labor to repair something attached to real property — the Department lists repairing or replacing furnaces, water heaters and central air, and work on plumbing, as improvements to real property.</li>
        <li><strong>On the invoice: pass the tax you paid through as part of the materials cost. Do not itemize sales tax separately. Do not charge sales tax on construction contracts.</strong> That's the Department's wording, not ours.</li>
      </ul>
      <p>The sting is in what happens if you get it wrong the other way. The Department's guide warns that if you improperly charge sales tax on items that become real property and the customer later requests a refund, the Department may assess <em>you</em> for use tax on the materials. You end up paying tax twice and refunding a customer for the privilege. We've seen shops that added tax to every install invoice for years because the software did it by default. It's worth checking yours this week.</p>
      <p>The exception runs the other direction, and it matters for anyone who also sells equipment: a free-standing appliance you sell and deliver — a refrigerator, a washer — is a taxable retail sale, and so is the charge to install it, even if it's billed separately. A built-in dishwasher you install becomes real property and is not. The question is always whether the thing becomes part of the house.</p>
      <!-- PAUL: a real example of a shop that was itemizing sales tax on installs, and what the cleanup involved, would make this section. -->

      <h2>If you sell parts over the counter, you're a contractor-retailer</h2>
      <p>Plenty of shops also sell parts, fixtures or equipment to walk-in customers, which makes them what the Department calls a contractor-retailer, with its own set of rules. The short version: if you know when you buy an item whether it's for a job or for resale, treat it accordingly — pay tax on it for a job, or buy it exempt for resale with a Form ST3. If you don't know, the Department has you decide whether you're <em>primarily</em> a contractor or <em>primarily</em> a retailer based on the prior calendar year — at least half your purchases one way or the other — and that sets how you buy and how you report everything you weren't sure about.</p>
      <p>The bookkeeping consequence is simple to state and tedious to do: the Department expects your records to reflect what every item you purchased was actually used for. An item list in QuickBooks that distinguishes stock-for-jobs from stock-for-resale, and a habit of coding purchases when they land rather than at year-end, is what makes that true.</p>

      <h2>Service and install: two P&amp;Ls, not one</h2>
      <p>Service work makes money on technician efficiency — billable hours per day, parts markup, and whether the flat-rate book actually covers the time the job takes. Install work makes money on job costing — the equipment cost, the labor, the permit, the subcontracted electrical, the crane rental, all against the quoted price. When both land on one revenue line, a strong winter of furnace installs can hide a service department that's losing money on every call, or the reverse.</p>
      <p>Set them up as separate classes in <a href="/integrations#quickbooks">QuickBooks</a>, cost installs as jobs, and the monthly reports will show a gross margin for each. The first month that report exists is usually the month pricing changes.</p>
      <blockquote>A flat-rate price book is a promise about how long a job takes. The books are how you find out whether you're keeping it.</blockquote>

      <h2>Truck stock is inventory, whether or not you count it</h2>
      <p>Every service truck carries a few thousand dollars of parts. Most small shops expense those parts when they're bought, which means the balance sheet says the inventory is zero and the margin on every service call is wrong by whatever came off the truck. It also means shrinkage — parts that walk — is invisible.</p>
      <p>You don't need a perpetual inventory system to fix this. A periodic count by truck, a minimum and maximum stock level for the common parts, and a bookkeeping entry that moves what's on the trucks onto the balance sheet gets you most of the way. The point isn't precision; it's that the service-side margin stops lying to you.</p>

      <h2>Deposits, financing and warranties</h2>
      <p>An install deposit isn't revenue until the equipment is in. Book it as a customer deposit — a liability — and recognize it when the job is done, or your sales will look wonderful in the month you booked the work and terrible in the month you did it.</p>
      <p>Customer financing has a similar trap. When a financing partner pays you for an install, they pay net of their dealer fee. Record the full sale as revenue and the fee as an expense. Recording only the net check understates both your sales and your cost of selling, and it makes your margin look better than it is.</p>
      <p>And every install carries a warranty. Setting aside a small reserve per job for callbacks turns a future surprise into a cost of the work that caused it, which is where it belongs.</p>
      <!-- PAUL: if there's a client who was booking financing payouts net, the before/after on their margin is a good concrete example. -->

      <h2>Technicians, licenses and the things that renew</h2>
      <p>Technician pay in this trade is rarely just hourly — commissions and spiffs on equipment sold, on-call pay, drive time. Each piece has to be captured by person and, for installs, by job. Overtime is governed by both federal and Minnesota law and which rules apply depends on the size of the business; this is one to get right with your payroll provider rather than guess at.</p>
      <p>Plumbing contractors in Minnesota are licensed and bonded through the Department of Labor and Industry, and the license fees, bond premiums, continuing education and permit costs recur every year. They belong in the budget as a line, not as a surprise in the month they come due.</p>

      <h2>Seasonality and the shoulder months</h2>
      <p>December through February belongs to no-heat calls and furnace replacements. June through August belongs to air conditioning. March, April, September and October are where cash gets thin, and a shop that doesn't plan for them finances the gap on a credit card. Two things help: a twelve-month cash forecast that assumes the shoulder months will be soft, and a maintenance-agreement program — annual tune-ups paid in advance — that puts predictable revenue into the quiet months. Those prepaid agreements are deferred revenue, worked off as the tune-ups happen, exactly like a deposit.</p>

      <h2>A monthly rhythm for a plumbing and heating shop</h2>
      <ul class="checklist">
        <li>Bank, credit card and loan accounts reconciled, and financials in your hands by the 10th</li>
        <li>Install invoices checked for improperly itemized sales tax; use tax reported on materials</li>
        <li>Gross margin reported for service and for install separately, with install jobs costed</li>
        <li>Customer deposits and prepaid maintenance agreements rolled forward as liabilities</li>
        <li>Truck stock counted on a schedule and carried on the balance sheet</li>
        <li>Financing payouts recorded gross, with dealer fees as an expense</li>
        <li>Cash forecast updated with the shoulder months in view</li>
      </ul>
      <p>That is what <a href="/services">monthly bookkeeping</a> looks like when it's built for this trade, and what the <a href="/controller-services">month-end close</a> is for. If the invoicing and the truck stock are the part that's eating your week, that's a process problem rather than a bookkeeping one — see <a href="/process-automation">process improvement and automation</a>.</p>"""

# --- Post 3: moving company ---------------------------------------------------------
MOVING = """      <p>A move is a job with a quote, a crew, a truck and a day. The bookkeeping for a moving company should tell you, for every one of those days, whether it made money — and for the company as a whole, whether a Minnesota summer is going to carry a Minnesota winter. Most movers' books do neither. They have a revenue number and an expense number and an owner who's pretty sure the long-distance jobs are the good ones.</p>
      <p>Here's how we'd build the books for a moving company in this state, starting with the thing that has to be in place before the first truck rolls.</p>

      <h2>Before you roll: the permit and the insurance behind it</h2>
      <p>Moving household goods within Minnesota is a regulated business, and the Minnesota Department of Transportation is clear that <strong>you may not legally operate as a motor carrier until you receive your household goods mover permit.</strong> Getting there is a sequence: register the business with the Secretary of State, get a USDOT number through the federal FMCSA (no fee for intrastate-only carriers; a fee if you cross state lines), submit MnDOT's Household Goods Mover Permit application, and have your insurer file two certificates with the state — Form E for liability and Form H for cargo.</p>
      <p>The insurance minimums MnDOT publishes are not small for a startup: public liability of at least $100,000 per person and $300,000 per accident, at least $50,000 for destruction of property, and at least $50,000 in cargo coverage. Two bookkeeping points follow. First, these are recurring costs — the permit renews, the policies renew, and they belong in the budget as a line rather than a surprise. Second, MnDOT requires the business name and address on the insurance certificates to match the permit application exactly. Keep the legal entity name identical across the permit, the policies, the bank account and the accounting file; a mismatch is a problem at the worst possible moment. Fees and renewal periods aren't listed on MnDOT's page, so confirm those directly. Interstate moves are a federal matter under FMCSA, with their own rules.</p>

      <h2>Job costing a move</h2>
      <p>The quote is a guess about four things: how many crew hours the job will take, how long the truck will be tied up, what packing materials it will burn through, and whether anything will go wrong. Job costing is how you find out whether the guess was right. For each move, the books should capture:</p>
      <ul>
        <li>Crew hours by person — including drive time, load, unload and the hour spent waiting for keys</li>
        <li>Truck cost, as an hourly or per-mile rate that covers fuel, maintenance, depreciation and insurance, not just the fuel you bought that day</li>
        <li>Packing materials, boxes and supplies used</li>
        <li>Subcontracted labor, if you use it, and any tolls, parking or equipment rental</li>
      </ul>
      <p>Against the invoice, that produces a margin per move. Run that report for a month and patterns appear fast: the third-floor walk-ups that always run over, the long carries nobody priced, the residential jobs that are quietly better than the commercial ones everyone chases. Pricing stops being a feeling.</p>
      <!-- PAUL: a real per-move margin surprise from a client — the job type everyone assumed was profitable and wasn't — would be the strongest thing on this page. -->

      <h2>Crews: hourly, subcontracted, or both</h2>
      <p>Movers staff crews every way there is — hourly employees, subcontracted crews, and a mix that changes with the season. Whether a crew member is an employee or a contractor is a legal determination with real consequences, and it is worth getting right with qualified advice rather than by habit. Whichever way you staff, the bookkeeping has to capture hours by person and by job, handle overtime in the summer crunch, and deal with tips honestly — if tips run through the company, they're the crew's money and the books need to show that.</p>
      <p>Subcontracted crews bring a payroll process that can swallow a week. One Minnesota moving company we work with runs twelve subcontracted crews. Each crew used to build its own weekly statement, the office checked them, and everything got re-keyed into QuickBooks — about ten hours a week of work. We inverted the process: the company now prepares every subcontractor's statement from the dispatch data, the crews simply review them, and nothing gets re-keyed. It takes four hours at most. That one change is worth more to that owner than any report we produce, and it's the kind of thing <a href="/process-automation">process improvement work</a> exists for.</p>

      <h2>Deposits, storage and the timing of revenue</h2>
      <p>A deposit on a move is a liability until the move happens. A long-distance job paid on delivery is revenue when it's delivered, not when it's booked. If the books record money as income when it arrives, your sales look great in the month the phone rang and dismal in the month the trucks were actually full. Deferred revenue fixes this and it's not optional for a company that books summer moves in April.</p>
      <p>Storage is the opposite and the most valuable line on a mover's P&amp;L: recurring monthly revenue that doesn't depend on the weather or the season. Keep it separate from move revenue so you can see it grow, and bill it on a schedule rather than when someone remembers.</p>
      <p>And every move carries the risk of a claim. Whatever valuation coverage you offer customers creates a potential cost. A small reserve per job, and a record of claims by move, turns damage from a bad month into a cost of the work that caused it — and tells you which crews and which job types generate claims.</p>

      <h2>Trucks</h2>
      <p>The trucks are the balance sheet. Each one is a depreciating asset, usually with a loan whose payments split into principal and interest. Fuel is worth tracking by truck. DOT inspections, tires and the transmission that's coming are better handled as a monthly maintenance reserve than as a crisis. One Minnesota-specific wrinkle: the state posts seasonal weight restrictions on many roads during the spring thaw, which can affect a fully loaded truck's route and schedule — something to plan around in March and April rather than discover at a county line.</p>

      <h2>Summer has to carry winter</h2>
      <p>The moving season in Minnesota runs roughly May through September, and the rest of the year is slow. Which means the single most important number in the business is how much cash is in the bank on October 1 — enough to cover every fixed cost through April, with the trucks parked more than they're moving. We build a rolling twelve-month cash forecast for seasonal clients so that number is known in June, while the summer can still be adjusted. Storage revenue and a lean winter cost structure are what make the number reachable.</p>
      <!-- PAUL: a real "October 1" target from a client, or the year someone didn't have it, belongs here. -->

      <h2>A monthly rhythm for a moving company</h2>
      <ul class="checklist">
        <li>Bank, credit card and loan accounts reconciled, and financials in your hands by the 10th</li>
        <li>Margin per move reported, with crew hours, truck cost and materials costed to each job</li>
        <li>Deposits carried as liabilities and recognized when the move happens</li>
        <li>Storage billed on schedule and reported as its own revenue line</li>
        <li>Subcontractor statements prepared from dispatch data, not rebuilt by hand</li>
        <li>Permit, insurance and license renewals tracked with their dates</li>
        <li>Cash forecast updated with the October 1 number front and center</li>
      </ul>
      <p>That is <a href="/services">monthly bookkeeping</a> built for this trade, and the <a href="/controller-services">month-end close</a> that makes the per-move numbers real. If it's the weekly paperwork that's eating the office, start with <a href="/process-automation">process improvement and automation</a> instead.</p>"""

# ----------------------------------------------------------------------------- hub
FAQS = [
 ("Do you work in QuickBooks, and can you set up job costing?",
  "Yes. We work inside QuickBooks Online and QuickBooks Desktop Enterprise, and job costing is the first thing we set up for a trades client — jobs, classes for the lines of business, and an item list that matches how you actually sell. If your file is already set up and just needs cleaning, that's <a href=\"/catch-up-bookkeeping\">catch-up and cleanup</a> work."),
 ("Do I charge Minnesota sales tax on my labor?",
  "For work that improves real property — installing a furnace, planting trees, building a patio — the Minnesota Department of Revenue says construction labor is not taxable, and that you pay tax on the materials when you buy them rather than charging it to the customer. For maintenance services like mowing or tree trimming, the service itself is taxable. The line between the two is specific to your trade; our guides for landscapers and for plumbing and heating contractors walk through it, and we'll set up your invoicing so the distinction is built in."),
 ("How do you handle a seasonal business?",
  "Most Minnesota trades businesses earn the year in six or seven months. We build a rolling twelve-month cash forecast so you know in June what you need in the bank by October, record prepaid seasonal contracts and deposits as liabilities rather than income, and report snow or winter work on its own line so it doesn't distort the summer."),
 ("What about my crew's payroll?",
  "We work with ADP, Paychex, Gusto and UKG, and we make sure hours are captured by person and by job so that job costing is real. Overtime, seasonal hiring, subcontracted crews and tips each have their own handling. Whether a worker is an employee or a contractor is a legal determination we'll point you to the right advice on rather than guess at."),
 ("What if my books are a mess right now?",
  "That's common, and it's where most trades clients start. We clean up and reconcile the past before building the monthly rhythm going forward — see <a href=\"/catch-up-bookkeeping\">catch-up and cleanup bookkeeping</a>. If the problem is less the books and more the weekly paperwork around them, <a href=\"/process-automation\">process improvement</a> is usually the faster fix."),
 ("What does it cost?",
  "It depends on volume — how many transactions, jobs and crew members a month — and we'd rather look at your business than quote blind. Tell us what you do and how the books look today, and we'll come back with a scope and a monthly number. There's no long-term contract."),
]

def hub_page(donor):
    slug = "contractor-bookkeeping"; url = f"{SITE}/{slug}"
    title = "Bookkeeping for Contractors & Trades in Minnesota | MN Bookkeeping Guy"
    desc = ("Job costing, crew payroll, seasonal cash flow and Minnesota sales-tax rules — "
            "bookkeeping for landscapers, plumbers, movers and other trades.")
    faq_html = "\n".join(f"""        <details class="faq">
          <summary>{q}</summary>
          <p>{a}</p>
        </details>""" for q, a in FAQS)
    main = f"""<main id="main" tabindex="-1">
  <section class="page-head">
    <div class="container">
      <p class="crumb"><a href="/">Home</a> / <a href="/services">Services</a> / Contractors &amp; Trades</p>
      <h1>Bookkeeping for Contractors &amp; Trades in Minnesota</h1>
      <p class="lede">Job costing, crew payroll, equipment, deposits, seasonal cash flow and the sales-tax rules that are specific to your trade — handled by a bookkeeper who understands why a contractor's books shouldn't look like a retail shop's.</p>
    </div>
  </section>

  <section class="section">
    <div class="container">
      <div class="feature-row">
        <div>
          <p class="eyebrow">Why trades are different</p>
          <h2>Your business is a series of jobs. Your books should be too.</h2>
          <p class="mt-1">A trades business earns money one job, one route or one move at a time, with a crew and equipment behind each one. Generic bookkeeping gives you a revenue total and an expense total and leaves the only question that matters — <em>which work made money</em> — unanswered. We build the books around the job.</p>
          <p class="mt-1">And in Minnesota, the trades carry rules that a general bookkeeper rarely sees: sales tax that applies to some services and not others, use tax on materials, deposits and prepaid contracts that aren't income yet, and a season that has to pay for a winter.</p>
        </div>
        <div class="media-frame">
          <p class="eyebrow">What we set up</p>
          <ul class="checklist">
            <li>Job costing — labor, materials, equipment and subs against every quote</li>
            <li>Separate margins for each line of business: service vs. install, maintenance vs. construction</li>
            <li>Crew payroll with hours captured by person and by job</li>
            <li>Deposits, retainage and prepaid contracts carried correctly until the work is done</li>
            <li>Equipment, loans and a maintenance reserve on the balance sheet</li>
            <li>A rolling twelve-month cash forecast built for a seasonal year</li>
            <li>Invoicing that applies Minnesota sales tax where it belongs — and nowhere else</li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <section class="section section--mist">
    <div class="container">
      <p class="eyebrow">The rule that trips up more contractors than any other</p>
      <h2>Minnesota taxes some of what you do, and not the rest</h2>
      <p class="lede">The Department of Revenue's rules for contractors are specific and the mistakes are expensive in both directions. Three that come up constantly:</p>
      <div class="grid grid--3 mt-2">
        <div class="card card--accent">
          <h3>Mowing is taxable. Plowing isn't.</h3>
          <p>Lawn, garden and tree maintenance is a taxable service in Minnesota. Landscape construction — and snow plowing — is not. A company that does both is collecting tax on half its work. <a href="/landscaping-bookkeeping-minnesota">The landscaper's guide →</a></p>
        </div>
        <div class="card card--accent">
          <h3>Don't itemize tax on that furnace install</h3>
          <p>Furnaces, water heaters and plumbing become real property. You pay tax on the materials; the labor isn't taxable; and the Department says not to itemize sales tax on the invoice at all. <a href="/plumbing-heating-contractor-bookkeeping-minnesota">The plumbing &amp; heating guide →</a></p>
        </div>
        <div class="card card--accent">
          <h3>Materials bought exempt, then used on a job</h3>
          <p>Buy soil or parts tax-free for resale or for taxable work, use some on a construction job, and you owe use tax on it. The only way to get this right is bookkeeping that tracks what each item was used for.</p>
        </div>
      </div>
      <p class="form-note mt-2">These summaries follow the Minnesota Department of Revenue's published industry guides as of their most recent updates. Tax rules change and depend on your facts — confirm with the Department or your tax advisor before relying on them.</p>
    </div>
  </section>

  <section class="section">
    <div class="container">
      <p class="eyebrow">Trades we work with</p>
      <h2>Guides for the trades we know best</h2>
      <p class="lede">Each one covers the bookkeeping, the Minnesota-specific rules and the monthly rhythm for that business. More are coming.</p>
      <div class="grid grid--3 mt-2">
        <div class="card reveal">
          <h3><a href="/landscaping-bookkeeping-minnesota">Landscaping companies</a></h3>
          <p>Seasonality, the mowing-versus-plowing tax line, the use-tax trap on materials, and running maintenance and installs as two businesses.</p>
          <p class="mt-1"><a class="more" href="/landscaping-bookkeeping-minnesota">Read the guide →</a></p>
        </div>
        <div class="card reveal">
          <h3><a href="/plumbing-heating-contractor-bookkeeping-minnesota">Plumbing &amp; heating contractors</a></h3>
          <p>Service versus install, truck stock as inventory, deposits and financing payouts, and why you shouldn't put sales tax on an install invoice.</p>
          <p class="mt-1"><a class="more" href="/plumbing-heating-contractor-bookkeeping-minnesota">Read the guide →</a></p>
        </div>
        <div class="card reveal">
          <h3><a href="/moving-company-bookkeeping-minnesota">Moving companies</a></h3>
          <p>The MnDOT permit and insurance you need before you roll, costing a move, subcontracted crews, storage revenue and making summer carry winter.</p>
          <p class="mt-1"><a class="more" href="/moving-company-bookkeeping-minnesota">Read the guide →</a></p>
        </div>
      </div>
      <p class="mt-2">Tree care, excavation and sitework, HVAC, electrical, remodeling — the same principles apply, and we work with those trades too. If yours isn't listed yet, <a href="/contact">tell us about it</a>.</p>
    </div>
  </section>

  <section class="section section--mist">
    <div class="container">
      <p class="eyebrow">A real example</p>
      <h2>Twelve crews, ten hours a week, down to four</h2>
      <p class="lede">A Minnesota moving company with twelve subcontracted crews was spending about ten hours a week building, checking and re-keying crew statements into QuickBooks. We rebuilt the process so the office prepares every statement from dispatch data and the crews simply review them. It now takes four hours at most, and nothing is re-keyed. <a href="/process-automation">Read how that project worked →</a></p>
    </div>
  </section>

  <section class="section">
    <div class="container">
      <p class="eyebrow">How we work with trades businesses</p>
      <h2>The same services, built around the job</h2>
      <div class="grid grid--2 mt-2">
        <div class="card"><h3><a href="/services">Monthly bookkeeping</a></h3><p>Job-costed, reconciled and in your hands by the 10th, with margins by line of business.</p></div>
        <div class="card"><h3><a href="/controller-services">Controller &amp; month-end close</a></h3><p>The close that makes per-job numbers real, plus budget-versus-actual and a cash forecast.</p></div>
        <div class="card"><h3><a href="/catch-up-bookkeeping">Catch-up &amp; cleanup</a></h3><p>Where most trades clients start: the past reconciled before the monthly rhythm begins.</p></div>
        <div class="card"><h3><a href="/process-automation">Process improvement &amp; automation</a></h3><p>When the weekly paperwork — crew pay, invoicing, statements — is the real problem.</p></div>
      </div>
    </div>
  </section>

  <section class="section">
    <div class="container">
      <p class="eyebrow">Questions we hear from contractors</p>
      <h2>Frequently asked</h2>
      <div class="faq-list mt-1">
{faq_html}
      </div>
    </div>
  </section>

  <section class="section section--mist">
    <div class="container">
      <div class="cta-band">
        <h2>Tell us what you build, fix, plant or move</h2>
        <p class="mt-1">A short conversation about your trade, your crews and what the books look like today — and we'll come back with a plan and a number.</p>
        <p class="mt-1"><a class="btn btn--white btn--lg" href="/contact">Get started</a></p>
      </div>
    </div>
  </section>
</main>"""
    sh = shell(donor)
    service = {"@context": "https://schema.org", "@type": "Service", "name": "Bookkeeping for Contractors & Trades",
               "serviceType": "Bookkeeping for construction and trades businesses",
               "provider": {"@id": f"{SITE}/#business"}, "areaServed": {"@type": "State", "name": "Minnesota"},
               "description": desc, "url": url}
    faq = {"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in FAQS]}
    head = build_head(sh["head"], slug=slug, title=title, desc=desc, strip=["BreadcrumbList", "FAQPage", "Service"],
                      ld_blocks=[crumbs(("Home", SITE + "/"), ("Services", SITE + "/services"), ("Contractors & Trades", url)), faq, service])
    write(f"{slug}.html", sh["pre"] + head + sh["mid"] + main + sh["tail"])
    return words(main)

# ----------------------------------------------------------------------------- wiring
HUB_LI = '<li><a href="/contractor-bookkeeping">Contractors &amp; Trades</a></li>'
AUTO_LI = '<li><a href="/process-automation">Process Improvement &amp; Automation</a></li>'

def patch_menus():
    """Insert the hub link directly after Process Improvement in the nav dropdown and the footer, on every page that has them."""
    changed = []
    for f in sorted(ROOT.glob("*.html")):
        s = f.read_text(encoding="utf-8")
        if AUTO_LI not in s or HUB_LI in s: continue
        n = s.count(AUTO_LI)
        s = s.replace(AUTO_LI + "\n          ", AUTO_LI + "\n          " + HUB_LI + "\n          ")
        assert s.count(HUB_LI) == n, f"{f.name}: expected {n} insertions"
        f.write_text(s, encoding="utf-8"); changed.append(f.name)
    return changed

POSTS = [  # slug, title (<title>/schema), h1, description, card blurb, cta, footnote
 dict(slug="landscaping-bookkeeping-minnesota",
      title="Bookkeeping for Minnesota Landscaping Companies: Seasonality, Sales Tax and Job Costing",
      h1="Bookkeeping for Minnesota Landscaping Companies: Seasonality, Sales Tax and Job Costing",
      short="Bookkeeping for Minnesota Landscaping Companies",
      desc="Mowing is taxable, plowing isn't, and the season has to carry a winter. How a Minnesota landscaping company's books should be built.",
      blurb="Mowing is taxable, plowing isn't, and a season has to carry a winter. How a landscaper's books should actually be built.",
      cta="Let's build books for your season", body=LANDSCAPING,
      footnote="Sales and use tax statements in this article follow the Minnesota Department of Revenue's Landscape Maintenance Services industry guide (last updated February 3, 2026) and its Contractors and Other Property Installers guide. Rules change and depend on your facts; confirm with the Department or your tax advisor before relying on them. This article is general information, not tax or legal advice."),
 dict(slug="plumbing-heating-contractor-bookkeeping-minnesota",
      title="Bookkeeping for Minnesota Plumbing & Heating Contractors: Service vs. Install, Truck Stock and Sales Tax",
      h1="Bookkeeping for Minnesota Plumbing &amp; Heating Contractors: Service vs. Install, Truck Stock and Sales Tax",
      short="Bookkeeping for Minnesota Plumbing & Heating Contractors",
      desc="Don't put sales tax on that furnace invoice. Service vs. install, truck stock and deposits — bookkeeping for a Minnesota plumbing and heating shop.",
      blurb="Don't put sales tax on that furnace invoice. Service vs. install, truck stock, deposits and financing — books built for a Minnesota shop.",
      cta="Let's get your install invoicing right", body=PLUMBING,
      footnote="Sales and use tax statements in this article follow the Minnesota Department of Revenue's Contractors and Other Property Installers industry guide (General Contractors and Subcontractors section last updated June 18, 2024), its Contractor-Retailer guidelines and Sales Tax Fact Sheet 152. Rules change and depend on your facts; confirm with the Department or your tax advisor before relying on them. Licensing requirements are set by the Minnesota Department of Labor and Industry. This article is general information, not tax or legal advice."),
 dict(slug="moving-company-bookkeeping-minnesota",
      title="Bookkeeping for Minnesota Moving Companies: Job Costing, Crews and the Permit You Need Before You Roll",
      h1="Bookkeeping for Minnesota Moving Companies: Job Costing, Crews and the Permit You Need Before You Roll",
      short="Bookkeeping for Minnesota Moving Companies",
      desc="The MnDOT permit and insurance you need before you roll, how to cost a move, subcontracted crews, storage revenue and making summer carry winter.",
      blurb="The permit and insurance you need before you roll, costing a move, subcontracted crews, storage revenue and making summer carry winter.",
      cta="Let's cost your moves properly", body=MOVING,
      footnote="Permit and insurance requirements in this article are as published on the Minnesota Department of Transportation's Household Goods Movers page; fees and renewal periods are not listed there and should be confirmed with MnDOT. Interstate moves are regulated federally by the FMCSA. Whether a worker is an employee or an independent contractor is a legal determination. This article is general information, not tax or legal advice."),
]

def patch_blog(post_cards):
    s = read("blog.html")
    marker = '<div class="grid grid--3 mt-2">'  # the post grid on the blog index
    assert s.count(marker) == 1, "blog grid marker not unique"
    if "/landscaping-bookkeeping-minnesota" in s: return False
    s = s.replace(marker, marker + "\n" + post_cards, 1)
    # the index was built for four posts; the "coming soon" note is now stale
    s = s.replace('      <p class="form-note mt-2" style="text-align:center;">More articles coming soon.</p>\n', "")
    write("blog.html", s); return True

def card(p):
    return f"""        <article class="card post-card reveal">
          <div class="thumb" style="display:block;">{card_img(p["slug"])}</div>
          <div class="body">
            <p class="meta">{CATEGORY} &middot; <time datetime="{TODAY}">Nov 30, 2026</time></p>
            <h3><a href="/{p['slug']}">{p['h1']}</a></h3>
            <p>{p['blurb']}</p>
            <p class="mt-1"><a class="more" href="/{p['slug']}">Read more →</a></p>
          </div>
        </article>"""

def patch_sitemap():
    s = read("sitemap.xml")
    if "/contractor-bookkeeping" in s: return False
    def url(loc, pri): return f"  <url>\n    <loc>{SITE}/{loc}</loc>\n    <lastmod>{TODAY}</lastmod>\n    <priority>{pri}</priority>\n  </url>\n"
    add = url("contractor-bookkeeping", "0.9") + "".join(url(p["slug"], "0.6") for p in POSTS)
    s = s.replace("</urlset>", add + "</urlset>")
    write("sitemap.xml", s); return True

if __name__ == "__main__":
    counts = {}
    for p in POSTS:
        counts[p["slug"]] = post_page("ramp-company-cards-small-business.html", slug=p["slug"], title=p["title"], short=p["short"], h1=p["h1"],
                                      desc=p["desc"], body_html=p["body"], cta=p["cta"], footnote=p["footnote"])
    counts["contractor-bookkeeping"] = hub_page("process-automation.html")
    menus = patch_menus()
    blog = patch_blog("\n".join(card(p) for p in POSTS))
    sm = patch_sitemap()
    legacy = patch_legacy_posts(); cards = patch_blog_photos()
    for k, v in counts.items(): print(f"  {v:5} words  {k}.html")
    print(f"  menus patched on {len(menus)} pages; blog index {'updated' if blog else 'already current'}; sitemap {'updated' if sm else 'already current'}")
    print(f"  photos: {len(legacy)} older posts given a hero + social image; {cards} blog cards switched to photos")
