"""Builds the static site from _src/ into the repo root.

Run:  python build.py
Each page body lives in _src/pages/<name>.html. This script wraps it with the
shared <head>, header menu, footer and WhatsApp button, and writes
<folder>/index.html. Destination cards come from the DESTINATIONS list below.
Vercel serves the generated HTML as-is (no build step on Vercel).
"""
import datetime
import hashlib
import json
import os
from html import escape
from urllib.parse import quote

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "_src", "pages")
SITE = "https://tziunei-derech.vercel.app"
PHONE = "058-3210-148"
PHONE_INTL = "972583210148"
EMAIL = "a0583210148@gmail.com"
GOOGLE_REVIEW = "https://g.page/r/CWj-uxINh2JdEAI/review"
OG_IMAGE = SITE + "/assets/og-image.png"
# Google Search Console HTML-tag verification codes (add new ones here).
GOOGLE_VERIFICATION = ["7ME-5ucrADBLRziH-3HPLdJvumnlnYWjXZVPeO7KJRw"]
LASTMOD_FILE = os.path.join(ROOT, "_src", "lastmod.json")
YEAR = 2026

# ---------------------------------------------------------------- pages
# path: URL path ("/" or "/שם"); out: output file relative to ROOT
# nav: label in the header menu and footer; footer_nav: footer only.
# crumb: breadcrumb name for structured data (defaults to nav).
PAGES = [
    dict(name="home", path="/", out="index.html", nav="בית",
         title="ציוני דרך – טיסות ונסיעות לקברי צדיקים",
         description="ציוני דרך – סוכנות הנסיעות של שמעון אולמן: טיסות לאומן, לליז'ענסק, לקרעסטיר ולקברי צדיקים באירופה ובכל העולם, כולל לינה והסעות מהשדה, ליחידים ולקבוצות. טל' 058-3210-148"),
    dict(name="destinations", path="/יעדים", nav="יעדים",
         title="טיסות ונסיעות לקברי צדיקים – כל היעדים | ציוני דרך",
         description="טיסות ונסיעות לקברי צדיקים באוקראינה, פולין, הונגריה, צ'כיה, ארה\"ב ולכל יעד אחר בעולם: אומן, ברסלב, ליז'ענסק, קרעסטיר, פראג ועוד. ציוני דרך – שמעון אולמן."),
    dict(name="services", path="/שירותים", nav="שירותים",
         title="טיסות, לינה והסעות לקברי צדיקים | ציוני דרך סוכנות נסיעות",
         description="ציוני דרך סוכנות נסיעות דואגת לכל הנסיעה: כרטיסי טיסה לכל יעד באירופה ובעולם, לינה קרובה לציון, הסעות משדה התעופה וארגון נסיעות לקבוצות."),
    dict(name="luach", path="/שבת-חנוכה", nav="לוח טיסות", crumb="לוח טיסות לשבת חנוכה",
         title="שבת חנוכה באומן תשפ\"ז – לוח טיסות | ציוני דרך",
         description="שבת חנוכה באומן תשפ\"ז: לוח טיסות הלוך וחזור לשבת חנוכה באומן דרך קישינב ובוקרשט, מחירים ופרטי כבודה. ציוני דרך, טל' 058-3210-148"),
    dict(name="contact", path="/צור-קשר", nav="צור קשר",
         title="צור קשר – ציוני דרך, שמעון אולמן סוכן נסיעות | 058-3210-148",
         description="דברו עם ציוני דרך – שמעון אולמן, סוכן נסיעות לקברי צדיקים: טלפון 058-3210-148, וואטסאפ ומייל. נשמח לתכנן איתכם את הנסיעה הבאה."),
    dict(name="404", path="/404", out="404.html", nav=None, noindex=True,
         title="הדף לא נמצא | ציוני דרך",
         description="הדף שחיפשתם לא נמצא באתר ציוני דרך."),
]

# ---------------------------------------------------------------- destinations
# (city, tzadik, popular-on-home, hilula date, short description)
# Popular ones also appear on the home page (7 + "more" card).
DESTINATIONS = [
    ("אוקראינה", [
        ("אומן", "רבי נחמן מברסלב", True, "י\"ח בתשרי",
         "ציונו של רבי נחמן מברסלב, מחבר \"ליקוטי מוהר\"ן\". אלפים מגיעים לאומן לאורך כל השנה – לשבתות, לימי הילולא ובמיוחד לראש השנה."),
        ("מז'יבוז'", "הבעל שם טוב", True, "ו' בסיון (חג השבועות)",
         "ציונו של הבעל שם טוב הקדוש, מייסד תנועת החסידות. בבית העלמין שוכבים גם נכדו רבי ברוך ממז'יבוז' והרבי מאפטא, בעל \"אוהב ישראל\"."),
        ("ברסלב", "רבי נתן מברסלב", False, "י' בטבת",
         "ציונו של רבי נתן מברסלב (מוהרנ\"ת), תלמידו המובהק של רבי נחמן, שכתב והפיץ את תורתו ומחבר \"ליקוטי הלכות\"."),
        ("ברדיטשוב", "רבי לוי יצחק מברדיטשוב", True, "כ\"ה בתשרי",
         "ציונו של רבי לוי יצחק מברדיטשוב, בעל \"קדושת לוי\", הידוע כ\"סנגורם של ישראל\"."),
        ("אניפולי", "רבי זושא מאניפולי והמגיד ממזריטש", False, "רבי זושא – ב' בשבט · המגיד – י\"ט בכסלו",
         "באניפולי טמונים המגיד ממזריטש, תלמידו וממשיך דרכו של הבעל שם טוב, ורבי זושא מאניפולי, מגדולי תלמידיו."),
    ]),
    ("פולין", [
        ("ליז'ענסק", "רבי אלימלך מליז'ענסק", True, "כ\"א באדר",
         "ציונו של רבי אלימלך מליז'ענסק, בעל \"נועם אלימלך\", מגדולי תלמידי המגיד ממזריטש. ביום ההילולא מגיעים לציון אלפים."),
        ("קרקוב", "הרמ\"א", False, "ל\"ג בעומר",
         "ציונו של רבי משה איסרליש – הרמ\"א, בעל ההגהות על השולחן ערוך, בבית העלמין העתיק שליד בית הכנסת הרמ\"א."),
        ("לובלין", "החוזה מלובלין", False, "ט' באב",
         "ציונו של רבי יעקב יצחק הורוביץ – החוזה מלובלין, מגדולי מנהיגי החסידות בפולין."),
    ]),
    ("הונגריה", [
        ("קרעסטיר", "רבי ישעיה מקרעסטיר", True, "ג' באייר",
         "ציונו של רבי ישעיה שטיינר מקרעסטיר, שנודע בהכנסת האורחים שלו. רבים פוקדים את ציונו ובמיוחד ביום ההילולא."),
    ]),
    ("צ'כיה", [
        ("פראג", "המהר\"ל מפראג", True, "י\"ח באלול",
         "ציונו של רבי יהודה ליווא – המהר\"ל מפראג, בבית העלמין היהודי העתיק בעיר."),
    ]),
    ("ארצות הברית", [
        ("ניו יורק", "האוהל – ציון הרבי מליובאוויטש", True, "ג' בתמוז",
         "האוהל בקווינס, ציונו של הרבי מליובאוויטש, ולצידו ציון חותנו – הרבי הקודם מליובאוויטש."),
    ]),
]

# ---------------------------------------------------------------- icons (lucide, MIT)
def icon(paths, cls=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"{c}>{paths}</svg>')

ICONS = {
    "phone": '<path d="M13.832 16.568a1 1 0 0 0 1.213-.303l.355-.465A2 2 0 0 1 17 15h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2A18 18 0 0 1 2 4a2 2 0 0 1 2-2h3a2 2 0 0 1 2 2v3a2 2 0 0 1-.8 1.6l-.468.351a1 1 0 0 0-.292 1.233 14 14 0 0 0 6.392 6.384"/>',
    "mail": '<path d="m22 7-8.991 5.727a2 2 0 0 1-2.009 0L2 7"/><rect x="2" y="4" width="20" height="16" rx="2"/>',
    "plane": '<path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/>',
    "hotel": '<path d="M10 22v-6.57"/><path d="M12 11h.01"/><path d="M12 7h.01"/><path d="M14 15.43V22"/><path d="M15 16a5 5 0 0 0-6 0"/><path d="M16 11h.01"/><path d="M16 7h.01"/><path d="M8 11h.01"/><path d="M8 7h.01"/><rect x="4" y="2" width="16" height="20" rx="2"/>',
    "bus": '<path d="M8 6v6"/><path d="M15 6v6"/><path d="M2 12h19.6"/><path d="M18 18h3s.5-1.7.8-2.8c.1-.4.2-.8.2-1.2 0-.4-.1-.8-.2-1.2l-1.4-5C20.1 6.8 19.1 6 18 6H4a2 2 0 0 0-2 2v10h3"/><circle cx="7" cy="18" r="2"/><path d="M9 18h5"/><circle cx="16" cy="18" r="2"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><path d="M16 3.128a4 4 0 0 1 0 7.744"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><circle cx="9" cy="7" r="4"/>',
    "star": '<path d="M11.525 2.295a.53.53 0 0 1 .95 0l2.31 4.679a2.123 2.123 0 0 0 1.595 1.16l5.166.756a.53.53 0 0 1 .294.904l-3.736 3.638a2.123 2.123 0 0 0-.611 1.878l.882 5.14a.53.53 0 0 1-.771.56l-4.618-2.428a2.122 2.122 0 0 0-1.973 0L6.396 21.01a.53.53 0 0 1-.77-.56l.881-5.139a2.122 2.122 0 0 0-.611-1.879L2.16 9.795a.53.53 0 0 1 .294-.906l5.165-.755a2.122 2.122 0 0 0 1.597-1.16z"/>',
    "menu": '<path d="M4 6h16"/><path d="M4 12h16"/><path d="M4 18h16"/>',
    "arrow": '<path d="m12 19-7-7 7-7"/><path d="M19 12H5"/>',
    "globe": '<circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/>',
}

WA_SVG = ('<svg viewBox="0 0 448 512" fill="currentColor" aria-hidden="true"><path d="M380.9 97.1C339 55.1 283.2 32 223.9 32c-122.4 0-222 99.6-222 222 0 39.1 10.2 77.3 29.6 111L0 480l117.7-30.9c32.4 17.7 68.9 27 106.1 27h.1c122.3 0 224.1-99.6 224.1-222 0-59.3-25.2-115-67.1-157zm-157 341.6c-33.2 0-65.7-8.9-94-25.7l-6.7-4-69.8 18.3L72 359.2l-4.4-7c-18.5-29.4-28.2-63.3-28.2-98.2 0-101.7 82.8-184.5 184.6-184.5 49.3 0 95.6 19.2 130.4 54.1 34.8 34.9 56.2 81.2 56.1 130.5 0 101.8-84.9 184.6-186.6 184.6zm101.2-138.2c-5.5-2.8-32.8-16.2-37.9-18-5.1-1.9-8.8-2.8-12.5 2.8-3.7 5.6-14.3 18-17.6 21.8-3.2 3.7-6.5 4.2-12 1.4-32.6-16.3-54-29.1-75.5-66-5.7-9.8 5.7-9.1 16.3-30.3 1.8-3.7.9-6.9-.5-9.7-1.4-2.8-12.5-30.1-17.1-41.2-4.5-10.8-9.1-9.3-12.5-9.5-3.2-.2-6.9-.2-10.6-.2-3.7 0-9.7 1.4-14.8 6.9-5.1 5.6-19.4 19-19.4 46.3 0 27.3 19.9 53.7 22.6 57.4 2.8 3.7 39.1 59.7 94.8 83.8 35.2 15.2 49 16.5 66.6 13.9 10.7-1.6 32.8-13.4 37.4-26.4 4.6-13 4.6-24.1 3.2-26.4-1.3-2.5-5-3.9-10.5-6.7z"/></svg>')


# Every WhatsApp link opens with this greeting so incoming chats from the website
# can be counted. WhatsApp lets the visitor edit it, so treat counts as approximate.
WA_GREETING = "שלום, הגעתי דרך האתר."


def wa_link(text=None):
    msg = WA_GREETING + (" " + text if text else "")
    return f"https://wa.me/{PHONE_INTL}?text=" + quote(msg)


# ---------------------------------------------------------------- partials
def dest_card(city, tzadik, country, hilula=None, about=None):
    msg = f"אשמח לקבל פרטים על נסיעה ל{city}"
    details = ""
    if about:
        details = (f'\n  <p class="td-dest__about">{escape(about)}</p>'
                   f'\n  <p class="td-dest__hilula"><span>יום ההילולא:</span> {escape(hilula)}</p>')
    return f'''<article class="td-card td-dest{' td-dest--full' if about else ''}">
  <span class="td-dest__country">{escape(country)}</span>
  <h3>{escape(city)}</h3>
  <p class="td-dest__tzadik">{escape(tzadik)}</p>{details}
  <a class="td-dest__link" href="{escape(wa_link(msg))}" target="_blank" rel="noopener noreferrer">לפרטים בוואטסאפ {icon(ICONS["arrow"])}</a>
</article>'''


def destinations_all():
    out = []
    for country, places in DESTINATIONS:
        cards = "\n".join(dest_card(c, t, country, h, a) for c, t, _, h, a in places)
        out.append(f'<section class="td-region" aria-labelledby="r-{escape(country)}">\n'
                   f'<h2 id="r-{escape(country)}">{escape(country)}</h2>\n<div class="td-grid td-grid--3col">\n{cards}\n</div>\n</section>')
    return "\n".join(out)


def destinations_popular():
    cards = [dest_card(c, t, country) for country, places in DESTINATIONS for c, t, pop, _, _ in places if pop]
    cards.append('''<a class="td-card td-dest td-dest--more" href="/יעדים">
  <h3>ועוד יעדים</h3>
  <p>אנחנו מגיעים לכל יעד באירופה ובעולם</p>
  <span>לכל היעדים ←</span>
</a>''')
    return "\n".join(cards)


def header(active_path):
    links = []
    for p in PAGES:
        if not p.get("nav"):
            continue
        cur = ' aria-current="page"' if p["path"] == active_path else ""
        links.append(f'<a href="{p["path"]}"{cur}>{p["nav"]}</a>')
    links.append(f'<a class="td-nav__cta" href="tel:{PHONE}">{icon(ICONS["phone"])} {PHONE}</a>')
    return f'''<header class="td-header">
  <div class="td-header__inner">
    <a class="td-brand" href="/" aria-label="ציוני דרך – לדף הבית">
      <img src="/assets/icons/favicon-96.png" alt="" width="40" height="40">
      <span><strong>ציוני דרך</strong><small>פשוט להגיע לצדיקים</small></span>
    </a>
    <button class="td-menu-btn" type="button" aria-expanded="false" aria-controls="td-nav" aria-label="פתיחת תפריט">{icon(ICONS["menu"])}</button>
    <nav id="td-nav" class="td-nav" aria-label="ניווט ראשי">
      {"\n      ".join(links)}
    </nav>
  </div>
</header>'''


def footer():
    nav = "\n".join(f'<li><a href="{p["path"]}">{p.get("nav") or p["footer_nav"]}</a></li>'
                    for p in PAGES if p.get("nav") or p.get("footer_nav"))
    return f'''<footer class="td-footer">
  <div class="td-footer__inner">
    <div class="td-footer__brand">
      <strong>ציוני דרך</strong>
      <p>סוכנות הנסיעות של שמעון אולמן – טיסות, לינה והסעות לקברי צדיקים באירופה ובכל העולם, כדי שאתם תתפנו לתפילה.</p>
    </div>
    <div>
      <h2>ניווט</h2>
      <ul>
{nav}
      </ul>
    </div>
    <div>
      <h2>יצירת קשר</h2>
      <ul>
        <li><a href="tel:{PHONE}" dir="ltr">{PHONE}</a></li>
        <li><a href="{wa_link()}" target="_blank" rel="noopener noreferrer">וואטסאפ</a></li>
        <li><a href="mailto:{EMAIL}" dir="ltr">{EMAIL}</a></li>
        <li><a href="{GOOGLE_REVIEW}" target="_blank" rel="noopener noreferrer">דרגו אותנו בגוגל</a></li>
      </ul>
    </div>
  </div>
  <div class="td-footer__bottom">© {YEAR} ציוני דרך · פשוט להגיע לצדיקים</div>
</footer>'''


WA_FLOAT = f'''<a class="wa-float" href="{wa_link()}" target="_blank" rel="noopener noreferrer" aria-label="דברו איתנו בוואטסאפ" dir="ltr">
  <span class="wa-float__text" dir="rtl">דברו איתנו</span>
  <span class="wa-float__icon">{WA_SVG}</span>
</a>'''

MENU_JS = """<script>
(function () {
  var h = document.querySelector('.td-header'), b = h && h.querySelector('.td-menu-btn');
  if (!b) return;
  b.addEventListener('click', function () {
    var open = h.classList.toggle('is-open');
    b.setAttribute('aria-expanded', open ? 'true' : 'false');
    b.setAttribute('aria-label', open ? 'סגירת תפריט' : 'פתיחת תפריט');
  });
})();
</script>"""

PARALLAX_JS = """<script>
(function () {
  var hero = document.querySelector('.hero-parallax');
  if (!hero) return;
  var box = hero.parentElement;
  box.addEventListener('mousemove', function (e) {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    var r = box.getBoundingClientRect();
    var x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5;
    hero.style.transform = 'scale(1.06) translate(' + (x * -14) + 'px, ' + (y * -10) + 'px)';
  });
  box.addEventListener('mouseleave', function () { hero.style.transform = 'scale(1.06)'; });
})();
</script>"""

PERSON_ID = SITE + "/#shimon-ullman"
AGENCY_ID = SITE + "/#agency"
WEBSITE_ID = SITE + "/#website"

AGENCY_LD = {
    "@type": "TravelAgency", "@id": AGENCY_ID,
    "name": "ציוני דרך", "slogan": "פשוט להגיע לצדיקים", "url": SITE + "/",
    "logo": SITE + "/assets/icons/icon-192.png", "image": OG_IMAGE,
    "telephone": "+972-58-321-0148", "email": EMAIL, "areaServed": "ישראל",
    "founder": {"@id": PERSON_ID},
    "alternateName": ["ציוני דרך טיסות", "ציוני דרך נסיעות", "ציוני דרך סוכנות נסיעות",
                      "ציוני דרך שמעון אולמן", "ציוני דרך פשוט להגיע לצדיקים",
                      "ציוני דרך נסיעות לקברי צדיקים", "ציוני דרך טיסות לקברי צדיקים",
                      "שמעון אולמן סוכן נסיעות"],
    "address": {"@type": "PostalAddress", "addressCountry": "IL"},
    # Other profiles of the same business. Only in the structured data (not shown on the page).
    "sameAs": [GOOGLE_REVIEW, "https://www.facebook.com/profile.php?id=61597177466935",
               "https://easy.co.il/page/10168751"],
    "knowsAbout": ["טיסות לקברי צדיקים", "נסיעות לקברי צדיקים", "טיסות לאומן", "נסיעה לאומן",
                   "טיסות לאירופה", "נסיעה לליז'ענסק", "נסיעה לקרעסטיר", "קברי צדיקים באירופה"],
}
PERSON_LD = {
    "@type": "Person", "@id": PERSON_ID, "name": "שמעון אולמן",
    "jobTitle": "סוכן נסיעות", "telephone": "+972-58-321-0148",
    "worksFor": {"@id": AGENCY_ID},
}
WEBSITE_LD = {
    "@type": "WebSite", "@id": WEBSITE_ID, "url": SITE + "/", "name": "ציוני דרך",
    "alternateName": ["ציוני דרך טיסות", "ציוני דרך סוכנות נסיעות"],
    "inLanguage": "he-IL", "publisher": {"@id": AGENCY_ID},
}

def structured_data(page):
    graph = [WEBSITE_LD, AGENCY_LD, PERSON_LD] if page["name"] == "home" else []
    if page["path"] != "/":
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "ציוני דרך", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2,
             "name": page.get("crumb") or page.get("nav") or page.get("footer_nav"),
             "item": abs_url(page["path"])}]})
    if not graph:
        return ""
    return ('<script type="application/ld+json">'
            + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
            + "</script>\n")


def abs_url(path):
    return SITE + ("/" if path == "/" else quote(path))


def render(page, body):
    url = abs_url(page["path"])
    t, d = escape(page["title"]), escape(page["description"])
    robots = '<meta name="robots" content="noindex">\n' if page.get("noindex") else ""
    canonical = "" if page.get("noindex") else f'<link rel="canonical" href="{url}">\n'
    ld = "" if page.get("noindex") else structured_data(page)
    verify = "".join(f'<meta name="google-site-verification" content="{v}">\n' for v in GOOGLE_VERIFICATION)
    preload = '<link rel="preload" as="image" href="/assets/banner-hero.webp">\n' if "banner-hero" in body else ""
    scripts = MENU_JS + ("\n" + PARALLAX_JS if "hero-parallax" in body else "")
    return f"""<!DOCTYPE html>
<html lang="he" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
{verify}{robots}<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta property="og:locale" content="he_IL">
<meta property="og:site_name" content="ציוני דרך">
<meta property="og:image" content="{OG_IMAGE}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="{OG_IMAGE}">
{canonical}{ld}<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="96x96" href="/assets/icons/favicon-96.png">
<link rel="icon" type="image/png" sizes="192x192" href="/assets/icons/icon-192.png">
<link rel="apple-touch-icon" href="/assets/icons/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{preload}<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Heebo:wght@300;400;500;700;800&amp;display=swap">
<link rel="stylesheet" href="/assets/styles.css">
<link rel="stylesheet" href="/assets/layout.css">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
{header(page["path"])}
<main class="min-h-screen bg-background text-foreground">
{body}
</main>
{footer()}
{WA_FLOAT}
{scripts}
</body>
</html>
"""


def build():
    lastmod = json.load(open(LASTMOD_FILE, encoding="utf-8")) if os.path.exists(LASTMOD_FILE) else {}
    today = datetime.date.today().isoformat()
    changed = []
    for page in PAGES:
        body = open(os.path.join(SRC, page["name"] + ".html"), encoding="utf-8").read()
        body = (body.replace("{{DESTINATIONS_ALL}}", destinations_all())
                    .replace("{{DESTINATIONS_POPULAR}}", destinations_popular())
                    .replace("{{PHONE}}", PHONE)
                    .replace("{{EMAIL}}", EMAIL)
                    .replace("{{GOOGLE_REVIEW}}", GOOGLE_REVIEW)
                    .replace("{{WA}}", escape(wa_link()))
                    .replace("{{WA_SVG}}", WA_SVG))
        for name, paths in ICONS.items():
            body = body.replace("{{ICON_" + name.upper() + "}}", icon(paths))
        out = page.get("out") or page["path"].strip("/") + "/index.html"
        path = os.path.join(ROOT, out)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        html = render(page, body)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(html)
        if not page.get("noindex"):
            digest = hashlib.sha256(html.encode("utf-8")).hexdigest()
            entry = lastmod.get(page["path"])
            if not entry or entry["hash"] != digest:
                lastmod[page["path"]] = {"hash": digest, "date": today}
                changed.append(abs_url(page["path"]))
        print("built", out)

    # Sitemap lists every indexable page with the date its HTML last changed,
    # so search engines know what to recrawl. Removed pages drop out.
    live = [p["path"] for p in PAGES if not p.get("noindex")]
    lastmod = {k: v for k, v in lastmod.items() if k in live}
    with open(LASTMOD_FILE, "w", encoding="utf-8", newline="\n") as f:
        json.dump(lastmod, f, ensure_ascii=False, indent=2, sort_keys=True)
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        f.writelines(f"<url><loc>{abs_url(p)}</loc><lastmod>{lastmod[p]['date']}</lastmod></url>\n" for p in live)
        f.write("</urlset>\n")
    print("changed pages:", len(changed))
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")


if __name__ == "__main__":
    build()
