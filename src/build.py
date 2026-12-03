#!/usr/bin/env python3
"""Builds the Divyesh Eye Hospital website into ../public (English at /, Gujarati at /gu/).
Run:  python3 src/build.py
Edit facts in src/clinic.json, reviews in src/reviews.json, page text in src/content.py.
"""
import json, os, html, datetime
from urllib.parse import quote
from content import SERVICES, ORDER, OTHER, LEARN

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "public"))
C = json.load(open(os.path.join(HERE, "clinic.json"), encoding="utf-8"))
R = json.load(open(os.path.join(HERE, "reviews.json"), encoding="utf-8"))["reviews"]
DOMAIN = C["domain"].rstrip("/")
LANG = "en"
YEAR = datetime.date.today().year
YEARS = YEAR - C["practising_since"]


def g(x):
    """Pick the current language from an (en, gu) pair; plain strings pass through."""
    if isinstance(x, (tuple, list)) and len(x) == 2 and all(isinstance(i, str) for i in x):
        return x[0] if LANG == "en" else x[1]
    if isinstance(x, dict) and "en" in x:
        return x[LANG]
    return x


def e(s):
    return html.escape(g(s), quote=True)


def url(slug, lang=None):
    lang = lang or LANG
    base = "/" if lang == "en" else "/gu/"
    return base + slug if slug else base


_DIM = {}


def dims(fn):
    if fn not in _DIM:
        from PIL import Image
        with Image.open(os.path.join(OUT, "assets", "img", fn)) as im:
            _DIM[fn] = im.size
    return _DIM[fn]


def img(name, alt, cls="", eager=False, sizes="(max-width:820px) 100vw, 50vw"):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    (w1, h1), (w2, _) = dims(name + ".webp"), dims(name + "s.webp")
    srcset = f"/assets/img/{name}s.webp {w2}w, /assets/img/{name}.webp {w1}w" if w1 != w2 else f"/assets/img/{name}.webp {w1}w"
    return (f'<img src="/assets/img/{name}.webp" srcset="{srcset}" width="{w1}" height="{h1}" '
            f'sizes="{sizes}" alt="{e(alt)}" {load} decoding="async"{(" class=" + chr(34) + cls + chr(34)) if cls else ""}>')


ICON = {
    "phone": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>',
    "wa": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21l1.7-5A8.5 8.5 0 1 1 8 19.4z"/><path d="M9 9.5c0 3 2.5 5.5 5.5 5.5l1-1.5-2-1-1 1c-1-.4-1.6-1-2-2l1-1-1-2z"/></svg>',
    "cal": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg>',
}


def wa_link(text=None):
    text = text or g(("Hello, I would like to book an appointment at Divyesh Eye Hospital.",
                      "નમસ્તે, મારે દિવ્યેશ આઈ હોસ્પિટલમાં એપોઇન્ટમેન્ટ લેવી છે."))
    return f"https://wa.me/{C['whatsapp']}?text={quote(text)}"


T = {  # shared labels
    "book": ("Book a visit", "એપોઇન્ટમેન્ટ લો"),
    "call": ("Call", "ફોન કરો"),
    "wa": ("WhatsApp", "વોટ્સએપ"),
    "treat": ("Treatments", "સારવાર"),
    "about": ("About", "અમારા વિશે"),
    "reviews": ("Reviews", "રિવ્યૂ"),
    "learn": ("Learn", "જાણકારી"),
    "contact": ("Contact", "સંપર્ક"),
    "all": ("All services", "બધી સેવાઓ"),
    "home": ("Home", "હોમ"),
    "menu": ("Menu", "મેનુ"),
    "close": ("Close", "બંધ કરો"),
    "skip": ("Skip to content", "મુખ્ય લખાણ પર જાઓ"),
    "faq": ("questions", "પ્રશ્નો"),
    "read": ("Read more", "વધુ વાંચો"),
}


def nav_items():
    return [(SERVICES[s]["nav"], url(s)) for s in ORDER] + [(T["all"], url("services"))]


def head(page):
    other = "gu" if LANG == "en" else "en"
    slug = page["slug"]
    canon = DOMAIN + url(slug)
    title = g(page["title"])
    full_title = title if page.get("bare_title") else f"{title} | {g(C['name'])}"
    fonts = ("https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400;500;600&display=swap" if LANG == "en" else
             "https://fonts.googleapis.com/css2?family=Anek+Gujarati:wght@400;500;600&family=Schibsted+Grotesk:wght@400;500;600&display=swap")
    schema = "".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in page.get("schema", []))
    ogimg = DOMAIN + "/assets/img/" + page.get("og", "otforest") + ".webp"
    return f"""<!doctype html>
<html lang="{'en-IN' if LANG == 'en' else 'gu-IN'}" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full_title)}</title>
<meta name="description" content="{e(page['desc'])}">
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="en-IN" href="{DOMAIN + url(slug, 'en')}">
<link rel="alternate" hreflang="gu-IN" href="{DOMAIN + url(slug, 'gu')}">
<link rel="alternate" hreflang="x-default" href="{DOMAIN + url(slug, 'en')}">
<meta property="og:type" content="website">
<meta property="og:title" content="{html.escape(full_title)}">
<meta property="og:description" content="{e(page['desc'])}">
<meta property="og:image" content="{ogimg}">
<meta property="og:url" content="{canon}">
<meta property="og:locale" content="{'en_IN' if LANG == 'en' else 'gu_IN'}">
<meta name="theme-color" content="#F7F4EF">
<link rel="icon" href="/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/assets/img/icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{fonts}">
<link rel="stylesheet" href="/assets/style.css">
<script src="/assets/config.js"></script>
<script src="/assets/main.js" defer></script>
{schema}
</head>
<body>
<a class="skip" href="#main">{e(T['skip'])}</a>"""


def header(page):
    slug = page["slug"]
    other = "gu" if LANG == "en" else "en"
    lang_label = "ગુજરાતી" if LANG == "en" else "English"
    cur = lambda s: ' aria-current="page"' if s == slug else ""
    dd = "".join(f'<a href="{u}">{e(t)}</a>' for t, u in nav_items())
    ov = "".join(f'<a class="sub" href="{u}">{e(t)}</a>' for t, u in nav_items())
    return f"""
<header class="hdr">
 <div class="wrap">
  <a class="logo" href="{url('')}" aria-label="{e(C['name'])}, {e(T['home'])}"><img src="/assets/img/logo.png" alt="{e(C['name'])}" width="541" height="336"></a>
  <nav class="nav" aria-label="Main">
   <div class="dd"><button type="button" aria-expanded="false" aria-haspopup="true">{e(T['treat'])} ▾</button><div class="dd-menu">{dd}</div></div>
   <a href="{url('about')}"{cur('about')}>{e(T['about'])}</a>
   <a href="{url('sureoptic')}"{cur('sureoptic')}>Sure Optic</a>
   <a href="{url('reviews')}"{cur('reviews')}>{e(T['reviews'])}</a>
   <a href="{url('learn')}"{cur('learn')}>{e(T['learn'])}</a>
   <a href="{url('contact')}"{cur('contact')}>{e(T['contact'])}</a>
  </nav>
  <div class="hdr-actions">
   <a class="lang" href="{url(slug, other)}" hreflang="{other}" lang="{other}">{lang_label}</a>
   <a class="btn btn-ink" href="{url('contact')}#book">{e(T['book'])}</a>
   <button class="menu-btn" type="button" data-menu="open" aria-controls="ovl">{e(T['menu'])}</button>
  </div>
 </div>
</header>
<div class="ovl" id="ovl" role="dialog" aria-modal="true" aria-label="{e(T['menu'])}">
 <div class="ovl-top"><a class="logo" href="{url('')}"><img src="/assets/img/logo.png" alt="{e(C['name'])}" width="541" height="336" style="height:42px;width:auto"></a><button class="menu-btn" style="display:inline-block" type="button" data-menu="close">{e(T['close'])}</button></div>
 <nav aria-label="Mobile">
  <a href="{url('')}">{e(T['home'])}</a>
  <a href="{url('services')}">{e(T['treat'])}</a>{ov}
  <a href="{url('about')}">{e(T['about'])}</a>
  <a href="{url('sureoptic')}">Sure Optic</a>
  <a href="{url('reviews')}">{e(T['reviews'])}</a>
  <a href="{url('learn')}">{e(T['learn'])}</a>
  <a href="{url('contact')}">{e(T['contact'])}</a>
  <a href="{url(slug, other)}" hreflang="{other}" lang="{other}">{lang_label}</a>
 </nav>
</div>
<main id="main">"""


def footer():
    a = C["address"]
    addr = a["gu"] if LANG == "gu" else f"{a['street']}, {a['city']}, {a['region']} {a['postal']}"
    so = C["sure_optic"]
    links = "".join(f'<li><a href="{u}">{e(t)}</a></li>' for t, u in nav_items())
    return f"""
</main>
<footer class="ftr">
 <div class="wrap">
  <div class="ftr-grid">
   <div>
    <p class="big">{e(C['name'])}</p>
    <p>{html.escape(addr)}</p>
    <p><a href="tel:{C['phone_main']}">{C['phone_main_display']}</a> ({e(('call or WhatsApp', 'ફોન અથવા વોટ્સએપ'))})<br>
    <a href="mailto:{C['email']}">{C['email']}</a></p>
   </div>
   <div><h4>{e(('hours', 'સમય'))}</h4><p>{e(C['hours'])}</p><p><a href="{C['google_maps_url']}" target="_blank" rel="noopener">{e(('Directions on Google Maps', 'ગૂગલ મેપ્સ પર રસ્તો'))} ↗</a></p></div>
   <div><h4>{e(T['treat'])}</h4><ul>{links}</ul></div>
   <div><h4>{e(('more', 'વધુ'))}</h4><ul>
    <li><a href="{url('about')}">{e(T['about'])}</a></li>
    <li><a href="{url('reviews')}">{e(T['reviews'])}</a></li>
    <li><a href="{url('learn')}">{e(T['learn'])}</a></li>
    <li><a href="{url('contact')}">{e(T['contact'])}</a></li>
    <li><a href="{url('sureoptic')}">Sure Optic</a>: <a href="tel:{so['phone']}">{so['phone_display']}</a></li>
   </ul></div>
  </div>
  <div class="ftr-bottom"><span>© {YEAR} {e(C['name'])}, {e(('Surat', 'સુરત'))}</span><span>{e(('Information on this site is general. For advice about your eyes, please see the doctor.', 'આ સાઇટ પરની માહિતી સામાન્ય છે. તમારી આંખ માટે સલાહ લેવા ડૉક્ટરને મળો.'))}</span></div>
 </div>
</footer>
<nav class="mbar" aria-label="{e(('Quick actions', 'ઝડપી સંપર્ક'))}">
 <a href="tel:{C['phone_main']}">{ICON['phone']}{e(T['call'])}</a>
 <a class="wa" href="{wa_link()}" target="_blank" rel="noopener">{ICON['wa']}{e(T['wa'])}</a>
 <a class="bk" href="{url('contact')}#book">{ICON['cal']}{e(T['book'])}</a>
</nav>
</body>
</html>"""


def contact_buttons(book=True):
    b = f'<a class="btn btn-wa" href="{wa_link()}" target="_blank" rel="noopener">{ICON["wa"]}{e(("WhatsApp us", "વોટ્સએપ કરો"))}</a>'
    b += f'<a class="btn btn-line" href="tel:{C["phone_main"]}">{ICON["phone"]}{C["phone_main_display"]}</a>'
    if book:
        b += f'<a class="btn btn-ink" href="{url("contact")}#book">{ICON["cal"]}{e(("Book online", "ઓનલાઇન બુક કરો"))}</a>'
    return f'<div class="btns">{b}</div>'


def cta():
    return f"""
<section class="cta"><div class="wrap">
 <span class="tag rv">{e(('next step', 'આગળનું પગલું'))}</span>
 <h2 class="rv"><a href="{url('contact')}#book">{e(('Book a visit.', 'મુલાકાત નક્કી કરો.'))}</a></h2>
 <div class="rv rv-d1">{contact_buttons(book=False)}</div>
 <p class="small rv rv-d2" style="margin-top:18px">{e(C['hours'])}</p>
</div></section>"""


def marquee(items, cls=""):
    spans = "".join(f"<span>{html.escape(i)}</span>" for i in items)
    return f'<div class="marquee {cls}" aria-hidden="true"><div class="marquee-track">{spans}{spans}</div></div>'


# ---------- schema ----------
def clinic_schema():
    a = C["address"]
    return {
        "@context": "https://schema.org", "@type": "MedicalClinic", "@id": DOMAIN + "/#hospital",
        "name": C["name"]["en"], "alternateName": C["name"]["gu"], "url": DOMAIN + "/",
        "telephone": C["phone_main"], "email": C["email"],
        "image": [DOMAIN + "/assets/img/otforest.webp", DOMAIN + "/assets/img/lounge.webp"],
        "logo": DOMAIN + "/assets/img/logo.png",
        "address": {"@type": "PostalAddress", "streetAddress": a["street"], "addressLocality": a["city"],
                    "addressRegion": a["region"], "postalCode": a["postal"], "addressCountry": a["country"]},
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": C["hours"]["days"],
                                       "opens": o, "closes": c} for o, c in C["hours"]["slots"]],
        "hasMap": C["google_maps_url"],
        "geo": {"@type": "GeoCoordinates", "latitude": a["lat"], "longitude": a["lng"]},
        "sameAs": C.get("same_as", []) + [C["google_maps_url"]],
        "availableService": [{"@type": "MedicalProcedure", "name": SERVICES[s]["nav"][0], "url": DOMAIN + "/" + s} for s in ORDER],
        "employee": {"@id": DOMAIN + "/about#doctor"},
    }


def doctor_schema():
    return {"@context": "https://schema.org", "@type": "Person", "@id": DOMAIN + "/about#doctor",
            "name": "Dr Divyesh Shah", "jobTitle": "Ophthalmologist and eye surgeon",
            "honorificSuffix": "MBBS, MS (Ophthalmology)", "alumniOf": "B.J. Medical College",
            "image": DOMAIN + "/assets/img/drdivyesh.webp", "worksFor": {"@id": DOMAIN + "/#hospital"}}


def faq_schema(faqs):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": g(q), "acceptedAnswer": {"@type": "Answer", "text": g(a)}} for q, a in faqs]}


def optic_schema():
    so = C["sure_optic"]; a = C["address"]
    return {"@context": "https://schema.org", "@type": "Optician", "name": "Sure Optic", "telephone": so["phone"], "email": so["email"],
            "url": DOMAIN + "/sureoptic", "image": DOMAIN + "/assets/img/sureopticlogo.png",
            "address": {"@type": "PostalAddress", "streetAddress": so["street"], "addressLocality": a["city"],
                        "addressRegion": a["region"], "postalCode": a["postal"], "addressCountry": a["country"]}}


# ---------- reviews ----------
def rating_block():
    if not C.get("google_rating"):
        return ""
    stars = "★" * round(float(C["google_rating"]))
    checked = C.get("google_rating_checked_on", "")
    return (f'<div class="rating rv"><b>{C["google_rating"]}</b><span class="stars" aria-hidden="true">{stars}</span>'
            f'<span class="muted">{e(("from", ""))} {C["google_review_count"]} {e(("Google reviews", "ગૂગલ રિવ્યૂ"))}'
            f'{(" · " + e(("checked", "તારીખ")) + " " + html.escape(checked)) if checked else ""}</span></div>')


def review_cards(limit=None):
    items = R[:limit] if limit else R
    if not items:
        return ""
    out = []
    for i, r in enumerate(items):
        stars = "★" * int(r.get("stars", 5))
        link = f' <a href="{html.escape(r["link"])}" target="_blank" rel="noopener">{e(("on Google", "ગૂગલ પર"))} ↗</a>' if r.get("link") else ""
        out.append(f'<figure class="rev rv rv-d{i % 3}"><span class="stars" aria-label="{r.get("stars", 5)} stars">{stars}</span>'
                   f'<p>{html.escape(r["text"])}</p><figcaption class="who">{html.escape(r["name"])}, {html.escape(r.get("date", ""))}{link}</figcaption></figure>')
    return f'<div class="revs">{"".join(out)}</div>'


def google_buttons():
    read = C["google_maps_url"]
    return (f'<div class="btns"><a class="btn btn-ink" href="{read}" target="_blank" rel="noopener">{e(("Read all reviews on Google", "ગૂગલ પર બધા રિવ્યૂ વાંચો"))} ↗</a>'
            f'<a class="btn btn-line" href="/review" target="_blank" rel="noopener">{e(("Write a review", "રિવ્યૂ લખો"))} ↗</a></div>')


# ---------- forms ----------
def field(name, label, kind="text", required=False, options=None, full=False, auto=""):
    req = " required" if required else ""
    star = " *" if required else ""
    lab = g(label)
    attrs = f'id="f-{name}" name="{name}" data-label="{html.escape(lab)}"{req}'
    if auto:
        attrs += f' autocomplete="{auto}"'
    if kind == "select":
        opts = "".join(f"<option>{e(o)}</option>" for o in options)
        ctl = f"<select {attrs}>{opts}</select>"
    elif kind == "textarea":
        ctl = f"<textarea {attrs}></textarea>"
    elif kind == "tel":
        ctl = f'<input type="tel" inputmode="tel" pattern="[0-9+ -]{{10,15}}" {attrs}>'
    else:
        ctl = f'<input type="{kind}" {attrs}>'
    return f'<div{" class=full" if full else ""}><label for="f-{name}">{html.escape(lab)}{star}</label>{ctl}</div>'


def form_attrs():
    return (f'data-ok="{e(("Thank you. We have your request and will call or WhatsApp you to confirm a time.", "આભાર. તમારી વિનંતી મળી ગઈ છે. સમય નક્કી કરવા અમે ફોન કે વોટ્સએપ કરીશું."))}" '
            f'data-wa="{e(("Prefer WhatsApp? Send it there too.", "વોટ્સએપ વધુ ફાવે? ત્યાં પણ મોકલો."))}" '
            f'data-err="{e(("This did not go through. Please send it on", "આ મોકલાયું નથી. કૃપા કરીને મોકલો"))}"')


def book_form():
    problems = [("Blurred vision or cataract", "ઝાંખું દેખાવું કે મોતિયો"), ("Eye check-up or glasses", "આંખની તપાસ કે ચશ્માં"),
                ("Glaucoma", "ઝામર"), ("Diabetes or retina", "ડાયાબિટીસ કે પડદો"), ("Child's eyes or squint", "બાળકની આંખ કે ત્રાંસી આંખ"),
                ("LASIK, SMILE or ICL", "LASIK, SMILE કે ICL"), ("Artificial eye", "કૃત્રિમ આંખ"),
                ("Watering eye, eyelid or other", "આંખમાંથી પાણી, પોપચાં કે બીજું")]
    days = [("Any day", "કોઈ પણ દિવસ"), ("Monday", "સોમવાર"), ("Tuesday", "મંગળવાર"), ("Wednesday", "બુધવાર"),
            ("Thursday", "ગુરુવાર"), ("Friday", "શુક્રવાર"), ("Saturday", "શનિવાર")]
    times = [("Morning, 10 am to 1 pm", "સવારે 10 થી બપોરે 1"), ("Evening, 5 pm to 8 pm", "સાંજે 5 થી રાત્રે 8"), ("Either", "ગમે ત્યારે")]
    return f"""<form class="form" data-kind="appointment" {form_attrs()}>
 {field('name', ('Patient name', 'દર્દીનું નામ'), required=True, auto='name')}
 {field('mobile', ('Mobile number', 'મોબાઇલ નંબર'), 'tel', required=True, auto='tel')}
 {field('age', ('Patient age', 'દર્દીની ઉંમર'), 'number')}
 {field('problem', ('What is the problem?', 'શું તકલીફ છે?'), 'select', options=problems)}
 {field('day', ('Preferred day', 'અનુકૂળ દિવસ'), 'select', options=days)}
 {field('time', ('Preferred time', 'અનુકૂળ સમય'), 'select', options=times)}
 {field('message', ('Anything else we should know?', 'બીજું કંઈ જણાવવું છે?'), 'textarea', full=True)}
 <div class="hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>
 <label class="check full"><input type="checkbox" name="consent" required> {e(('I agree to be contacted on this number about my appointment.', 'એપોઇન્ટમેન્ટ માટે આ નંબર પર સંપર્ક કરવા હું સંમતિ આપું છું.'))}</label>
 <div class="full"><button class="btn btn-ink" type="submit">{ICON['cal']}{e(('Send request', 'વિનંતી મોકલો'))}</button></div>
 <p class="small full">{e(('This is a request. We will call or WhatsApp you to confirm the time. Requests after 8 pm are answered the next working day. For an urgent eye problem, please call.', 'આ એક વિનંતી છે. સમય નક્કી કરવા અમે ફોન કે વોટ્સએપ કરીશું. રાત્રે 8 પછીની વિનંતીનો જવાબ પછીના કામકાજના દિવસે મળશે. આંખની તાત્કાલિક તકલીફ હોય તો ફોન કરો.'))}</p>
 <div class="form-msg" role="status" aria-live="polite"></div>
</form>"""


def feedback_form():
    return f"""<form class="form" data-kind="feedback" {form_attrs().replace('call or WhatsApp you to confirm a time', 'read it carefully').replace('સમય નક્કી કરવા અમે ફોન કે વોટ્સએપ કરીશું', 'ધ્યાનથી વાંચીશું')}>
 {field('name', ('Your name (optional)', 'તમારું નામ (વૈકલ્પિક)'), auto='name')}
 {field('mobile', ('Mobile, if you want a reply', 'જવાબ જોઈએ તો મોબાઇલ'), 'tel', auto='tel')}
 {field('message', ('Your message to Dr Divyesh Shah', 'ડૉ. દિવ્યેશ શાહ માટે તમારો સંદેશ'), 'textarea', required=True, full=True)}
 <div class="hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>
 <div class="full"><button class="btn btn-ink" type="submit">{e(('Send to Dr Shah', 'ડૉ. શાહને મોકલો'))}</button></div>
 <div class="form-msg" role="status" aria-live="polite"></div>
</form>"""


# ---------- pages ----------
def page_home():
    rows = ""
    for i, s in enumerate(ORDER):
        d = SERVICES[s]
        rows += (f'<a class="row rv" href="{url(s)}"><span class="num">0{i + 1}</span><h3>{e(d["nav"])}</h3>'
                 f'<p>{e(d["short"])}</p>'
                 f'<span class="thumb">{img(d["thumb"], d["img_alt"], sizes="180px")}</span></a>')
    steps = [
        (("Book", "બુકિંગ"), ("WhatsApp, call or use the form. Tell us the problem so the right tests are ready.", "વોટ્સએપ, ફોન કે ફોર્મથી. તકલીફ જણાવો જેથી જરૂરી તપાસ તૈયાર રહે.")),
        (("Come in", "મુલાકાત"), ("Bring old glasses, reports and your list of medicines. Dilating drops blur vision for a few hours, so bring someone to drive.", "જૂનાં ચશ્માં, રિપોર્ટ અને દવાઓની યાદી લાવો. ટીપાં પછી થોડા કલાક ઝાંખું દેખાય, એટલે વાહન ચલાવનાર કોઈને સાથે લાવો.")),
        (("Understand", "સમજણ"), ("Dr Shah explains what he found and the options before anything is done, and answers your questions.", "કંઈ પણ કરતા પહેલાં ડૉ. શાહ શું જણાયું અને કયા વિકલ્પો છે તે સમજાવે છે, અને તમારા પ્રશ્નોના જવાબ આપે છે.")),
        (("Treatment", "સારવાર"), ("Day-care surgery for most procedures, with written aftercare and follow-up visits.", "મોટા ભાગની સારવારમાં એ જ દિવસે રજા, લેખિત સૂચનાઓ અને ફોલો-અપ તપાસ સાથે.")),
    ]
    step_html = "".join(f'<div class="step rv rv-d{i}"><span class="tag">0{i + 1}</span><h3>{e(t)}</h3><p>{e(p)}</p></div>' for i, (t, p) in enumerate(steps))
    so = C["sure_optic"]
    revs = review_cards(3)
    has_vm = os.path.exists(os.path.join(OUT, "assets", "img", "visumax.webp"))
    vm_visual = (f'<div class="doc-img rv">{img("visumax", ("ZEISS VisuMax 800 laser used for SMILE pro", "SMILE pro માટે વપરાતું ZEISS VisuMax 800 લેસર"))}</div>' if has_vm else
                 '<div class="vm-panel rv" aria-hidden="true"><span>ZEISS</span><b>VisuMax<br>800</b><i>SMILE pro</i></div>')
    smile_sec = f"""
<section class="sec sec-dark"><div class="wrap doc">
 {vm_visual}
 <div>
  <span class="tag rv">smile pro</span>
  <h2 class="rv">{e(('Glasses-free vision with SMILE pro on the ZEISS VisuMax 800.', 'ZEISS VisuMax 800 પર SMILE proથી ચશ્માંથી છુટકારો.'))}</h2>
  <p class="rv rv-d1" style="font-size:1.12rem;color:#e7e3f0">{e(('SMILE pro is the newest keyhole laser method for minus numbers and astigmatism. The laser step takes seconds per eye, with no flap. Dr Divyesh Shah performs it at Spectrum Eye Max on the VisuMax 800; your suitability check and follow-up happen here at Divyesh Eye Hospital.', 'SMILE pro માઇનસ અને સિલિન્ડર નંબર માટેની સૌથી નવી કીહોલ લેસર પદ્ધતિ છે. લેસરનો ભાગ દરેક આંખ માટે થોડી સેકન્ડ ચાલે છે, પડ કાપ્યા વગર. ડૉ. દિવ્યેશ શાહ સ્પેક્ટ્રમ આઈ મેક્સમાં VisuMax 800 પર તે કરે છે; યોગ્યતાની તપાસ અને ફોલો-અપ અહીં દિવ્યેશ આઈ હોસ્પિટલમાં થાય છે.'))}</p>
  <div class="btns rv rv-d2"><a class="btn btn-line" style="color:#fff;border-color:#fff" href="{url('lasik')}#smilepro">{e(('Am I suitable?', 'શું હું યોગ્ય છું?'))} →</a></div>
 </div>
</div></section>"""
    review_sec = f"""
<section class="sec"><div class="wrap">
 <div class="sec-head"><div><span class="tag rv">{e(('patients on google', 'ગૂગલ પર દર્દીઓ'))}</span><h2 class="rv">{e(('Read what patients write, in their own words.', 'દર્દીઓ પોતાના શબ્દોમાં શું લખે છે તે વાંચો.'))}</h2></div>
 <p class="rv rv-d1">{e(('Every review here is copied from our Google Business Profile, unedited. You can check each one on Google.', 'અહીંનો દરેક રિવ્યૂ અમારી ગૂગલ પ્રોફાઇલ પરથી, ફેરફાર વગર લીધેલો છે. દરેક તમે ગૂગલ પર તપાસી શકો.'))}</p></div>
 {rating_block()}{revs}
 <div class="rv" style="margin-top:28px">{google_buttons()}</div>
</div></section>"""
    return f"""
<section class="hero"><div class="wrap">
 <span class="tag rv">{e(('eye hospital · new adajan · surat', 'આંખની હોસ્પિટલ · ન્યુ અડાજણ · સુરત'))}</span>
 <h1 class="rv">{g(('<span>Operating since 1997.</span> <span>More than <em>1 lakh</em> surgeries.</span> <span>One eye surgeon.</span>', '<span>1997થી સર્જન.</span> <span><em>1 લાખ</em>થી વધુ ઓપરેશન.</span> <span>એક જ આંખના સર્જન.</span>'))}</h1>
 <div class="hero-row">
  <div class="rv rv-d1"><p class="lead">{e(('Cataract, glaucoma, retina and diabetes, squint and children’s eyes, glasses-free vision and artificial eyes, under Dr Divyesh Shah, MS (Ophthalmology).', 'મોતિયો, ઝામર, પડદો અને ડાયાબિટીસ, ત્રાંસી આંખ અને બાળકોની આંખ, ચશ્માંથી છુટકારો અને કૃત્રિમ આંખ: ડૉ. દિવ્યેશ શાહ, MS (આંખ) હેઠળ.'))}</p>{contact_buttons()}</div>
  <div class="stats rv rv-d2">
   <div class="stat"><b>{C['operating_since']}</b><span>{e(('the year Dr Shah began operating', 'ડૉ. શાહે ઓપરેશન શરૂ કર્યાં તે વર્ષ'))}</span></div>
   <div class="stat"><b>{e(C['surgeries'])}</b><span>{e(('eye surgeries by an NMC-registered surgeon', 'NMC-રજિસ્ટર્ડ સર્જન દ્વારા આંખનાં ઓપરેશન'))}</span></div>
   <div class="stat"><b>{e(('6 days', '6 દિવસ'))}</b><span>{e(('a week · OPD 10–1 and 5–8', 'અઠવાડિયે · OPD 10–1 અને 5–8'))}</span></div>
  </div>
 </div>
 <figure class="hero-img" style="margin-left:0;margin-right:0;margin-bottom:0">{img('otforest', ('The operation theatre at Divyesh Eye Hospital', 'દિવ્યેશ આઈ હોસ્પિટલનું ઓપરેશન થિયેટર'), eager=True, sizes='100vw')}</figure>
 <p class="cap">{e(('The operation theatre, New Adajan.', 'ઓપરેશન થિયેટર, ન્યુ અડાજણ.'))}</p>
</div></section>
{marquee([g(SERVICES[s]['nav']) for s in ORDER] + [g(o[0]) for o in OTHER[1:4]])}
<section class="sec" style="padding-top:0"><div class="wrap">
 <div class="sec-head"><div><span class="tag rv">{e(('what we treat', 'અમે શું સારવાર કરીએ છીએ'))}</span><h2 class="rv">{e(('Six things most people come to us for.', 'મોટા ભાગના લોકો આ છ કારણે આવે છે.'))}</h2></div>
 <p class="rv rv-d1">{e(('Each page explains the problem, the tests, the treatment and what recovery looks like, so you can come in knowing what to ask.', 'દરેક પાના પર તકલીફ, તપાસ, સારવાર અને સાજા થવાની વાત છે, જેથી તમે શું પૂછવું તે જાણીને આવો.'))}</p></div>
 <div class="rows">{rows}</div>
 <p class="rv" style="margin-top:24px"><a class="btn btn-line" href="{url('services')}">{e(('Cornea, eyelid, tear duct and more', 'કોર્નિયા, પોપચાં, આંસુની નળી અને વધુ'))} →</a></p>
</div></section>
{smile_sec}
<section class="sec sec-dark" style="padding-top:0"><div class="wrap doc">
 <div class="doc-img rv">{img('drdivyesh', ('Dr Divyesh Shah', 'ડૉ. દિવ્યેશ શાહ'))}</div>
 <div>
  <span class="tag rv">{e(('the surgeon', 'સર્જન'))}</span>
  <h2 class="rv">{e(C['doctor'])}</h2>
  <p class="rv rv-d1" style="font-size:1.15rem;color:#e7e3f0">{e(('He has run Divyesh Eye Hospital in New Adajan since 2006. The doctor who examines you is the doctor who operates on you and sees you at every follow-up.', 'તેઓ 2006થી ન્યુ અડાજણમાં દિવ્યેશ આઈ હોસ્પિટલ ચલાવે છે. જે ડૉક્ટર તમારી તપાસ કરે છે તે જ ઓપરેશન કરે છે અને દરેક ફોલો-અપમાં મળે છે.'))}</p>
  <ul class="creds rv rv-d2">
   <li><b>{e(('Qualifications', 'લાયકાત'))}</b><span>MBBS, MS (Ophthalmology), B.J. Medical College</span></li>
   <li><b>{e(('Experience', 'અનુભવ'))}</b><span>{e(('Operating since 1997, at this hospital since 2006', '1997થી ઓપરેશન, 2006થી આ હોસ્પિટલમાં'))}</span></li>
   <li><b>{e(('Surgeries', 'ઓપરેશન'))}</b><span>{e(('More than 1 lakh, as an NMC-registered surgeon', '1 લાખથી વધુ, NMC-રજિસ્ટર્ડ સર્જન તરીકે'))}</span></li>
  </ul>
  <a class="btn btn-line rv" style="color:#fff;border-color:#fff" href="{url('about')}">{e(('About Dr Shah and the hospital', 'ડૉ. શાહ અને હોસ્પિટલ વિશે'))} →</a>
 </div>
</div></section>
<section class="sec"><div class="wrap">
 <div class="sec-head"><div><span class="tag rv">{e(('inside the hospital', 'હોસ્પિટલની અંદર'))}</span><h2 class="rv">{e(('What you will see when you walk in.', 'અંદર આવતાં તમે આ જોશો.'))}</h2></div>
 <p class="rv rv-d1">{e(('Photographs of our own rooms, theatre and patients. No stock images.', 'અમારા પોતાના રૂમ, થિયેટર અને દર્દીઓના ફોટા. કોઈ સ્ટોક ફોટા નહીં.'))}</p></div>
 <div class="gal">
  <figure class="g-l rv">{img('lounge', ('Waiting lounge', 'વેઇટિંગ લાઉન્જ'))}<figcaption>{e(('Waiting lounge', 'વેઇટિંગ લાઉન્જ'))}</figcaption></figure>
  <figure class="g-p rv rv-d1">{img('otportrait', ('Operating table and microscope', 'ઓપરેશન ટેબલ અને માઇક્રોસ્કોપ'))}<figcaption>{e(('Operation theatre', 'ઓપરેશન થિયેટર'))}</figcaption></figure>
  <figure class="g-p rv">{img('clinicportrait', ('Examination room', 'તપાસ રૂમ'))}<figcaption>{e(('Examination room', 'તપાસ રૂમ'))}</figcaption></figure>
  <figure class="g-l rv rv-d1">{img('reception', ('Reception desk', 'રિસેપ્શન'))}<figcaption>{e(('Reception', 'રિસેપ્શન'))}</figcaption></figure>
  <figure class="g-h rv">{img('selfie1', ('Dr Divyesh Shah with a young patient in the clinic', 'ક્લિનિકમાં નાના દર્દી સાથે ડૉ. દિવ્યેશ શાહ'))}<figcaption>{e(('With a young patient', 'નાના દર્દી સાથે'))}</figcaption></figure>
  <figure class="g-h rv rv-d1">{img('selfie2', ('Dr Divyesh Shah with a young patient after a check-up', 'તપાસ પછી નાના દર્દી સાથે ડૉ. દિવ્યેશ શાહ'))}<figcaption>{e(('After a check-up', 'તપાસ પછી'))}</figcaption></figure>
 </div>
 <p class="cap rv">{e(('Patient photos are shared with the families’ consent.', 'દર્દીઓના ફોટા પરિવારોની સંમતિથી મૂકેલા છે.'))}</p>
</div></section>
<section class="sec sec-sage"><div class="wrap">
 <div class="sec-head"><div><span class="tag rv">{e(('your visit', 'તમારી મુલાકાત'))}</span><h2 class="rv">{e(('How a visit works.', 'મુલાકાત કેવી રીતે થાય છે.'))}</h2></div></div>
 <div class="steps">{step_html}</div>
</div></section>
{review_sec}
<section class="sec" style="padding-top:0"><div class="wrap two" style="align-items:center">
 <div><span class="tag rv">sure optic</span><h2 class="rv" style="font-size:clamp(2rem,4.4vw,3.6rem)">{e(('Glasses made in the same building.', 'ચશ્માં એ જ બિલ્ડિંગમાં બને છે.'))}</h2>
 <p class="rv rv-d1 muted">{e(('Sure Optic, our optical store at 104 in the same complex, makes up your prescription with frames and lenses from known brands.', 'એ જ કોમ્પ્લેક્સમાં 104 નંબરમાં આવેલો અમારો ઓપ્ટિકલ સ્ટોર, શ્યોર ઓપ્ટિક, જાણીતી બ્રાન્ડની ફ્રેમ અને લેન્સથી તમારા નંબરના ચશ્માં બનાવે છે.'))}</p>
 <a class="btn btn-line rv" href="{url('sureoptic')}">{e(('Visit Sure Optic', 'શ્યોર ઓપ્ટિક જુઓ'))} →</a></div>
 <div class="rv"><img class="so-logo" src="/assets/img/sureopticlogo.png" alt="Sure Optic" width="500" height="261" loading="lazy" style="max-width:340px;margin:auto"></div>
</div>
{marquee(so['brands'], 'brands')}
</section>
{cta()}"""


def page_service(slug):
    d = SERVICES[slug]
    signs = "".join(f"<li>{e(s)}</li>" for s in d["signs"])
    steps = "".join(f'<div class="step rv rv-d{i}"><span class="tag">0{i + 1}</span><h3>{e(t)}</h3><p>{e(p)}</p></div>' for i, (t, p) in enumerate(d["steps"]))
    extra = "".join(f'<div class="rv" id="{aid}" style="margin-bottom:32px"><h2 style="font-size:clamp(1.6rem,3vw,2.4rem);margin-bottom:14px">{e(t)}</h2><p class="muted" style="max-width:62ch">{e(p)}</p></div>' for t, p, aid in d["extra"])
    ba = ""
    if d.get("beforeafter"):
        figs = "".join(f'<figure class="rv rv-d{i % 3}">{img(n, (f"Patient {i + 1}, before and after", f"દર્દી {i + 1}, પહેલાં અને પછી"), sizes="(max-width:820px) 100vw, 33vw")}<figcaption>{e(("Before (left) and after (right).", "પહેલાં (ડાબે) અને પછી (જમણે)."))}</figcaption></figure>' for i, n in enumerate(d["beforeafter"]))
        ba = f"""<section class="sec" style="padding-top:0"><div class="wrap">
 <div class="sec-head"><div><span class="tag rv">{e(('results', 'પરિણામ'))}</span><h2 class="rv">{e(d.get('ba_title', ('Before and after.', 'પહેલાં અને પછી.')))}</h2></div>
 <p class="rv rv-d1">{e(('Our own patients, published with their written consent (or a parent’s, for children). Results differ from person to person.', 'અમારા પોતાના દર્દીઓ, તેમની (બાળકો માટે માતા-પિતાની) લેખિત સંમતિથી પ્રકાશિત. દરેક વ્યક્તિમાં પરિણામ જુદું હોય છે.'))}</p></div>
 <div class="ba">{figs}</div></div></section>"""
    consent = ""
    if d.get("cap"):
        consent = f'<p class="cap">{e(d["cap"])}</p>'
    elif slug in ("prosthetic", "squint"):
        consent = f'<p class="cap">{e(("Published with the patients’ written consent.", "દર્દીઓની લેખિત સંમતિથી પ્રકાશિત."))}</p>'
    faqs = "".join(f'<details><summary>{e(q)}</summary><div class="ans"><p>{e(a)}</p></div></details>' for q, a in d["faqs"])
    rel = "".join(f'<a class="row rv" href="{url(r)}"><span class="num">→</span><h3>{e(SERVICES[r]["nav"])}</h3><p>{e(SERVICES[r]["short"])}</p><span class="thumb">{img(SERVICES[r]["thumb"], SERVICES[r]["img_alt"], sizes="180px")}</span></a>' for r in d["related"])
    return f"""
<section><div class="wrap svc-hero">
 <div>
  <p class="crumb rv"><a href="{url('')}">{e(T['home'])}</a> / <a href="{url('services')}">{e(T['treat'])}</a> / {e(d['nav'])}</p>
  <span class="tag rv">{e(d['tag'])}</span>
  <h1 class="rv">{e(d['h1'])}</h1>
  <p class="lead rv rv-d1" style="margin-top:24px">{e(d['lead'])}</p>
  <div class="rv rv-d2">{contact_buttons()}</div>
 </div>
 <figure class="rv rv-d1" style="margin:0"><div class="img">{img(d['img'], d['img_alt'], eager=True)}</div>{consent}</figure>
</div></section>
<section class="sec" style="padding-top:clamp(24px,4vw,48px)"><div class="wrap two">
 <div><span class="tag rv">{e(('signs', 'સંકેતો'))}</span><h2 class="rv">{e(d['signs_title'])}</h2></div>
 <ul class="ticks rv rv-d1">{signs}</ul>
</div></section>
<section class="sec sec-sage"><div class="wrap">
 <div class="sec-head"><div><span class="tag rv">{e(('treatment', 'સારવાર'))}</span><h2 class="rv">{e(d['steps_title'])}</h2></div></div>
 <div class="steps">{steps}</div>
</div></section>
{('<section class="sec"><div class="wrap">' + extra + '</div></section>') if extra else ''}
{ba}
<section class="sec" style="{'padding-top:0' if extra or ba else ''}"><div class="wrap two">
 <div><span class="tag rv">{e(T['faq'])}</span><h2 class="rv">{e(('What patients usually ask.', 'દર્દીઓ સામાન્ય રીતે શું પૂછે છે.'))}</h2></div>
 <div class="faq rv rv-d1">{faqs}</div>
</div></section>
<section class="sec" style="padding-top:0"><div class="wrap">
 <span class="tag rv">{e(('related', 'સંબંધિત'))}</span>
 <div class="rows">{rel}</div>
</div></section>
{cta()}"""


def page_services():
    rows = ""
    for i, s in enumerate(ORDER):
        d = SERVICES[s]
        rows += (f'<a class="row rv" href="{url(s)}"><span class="num">0{i + 1}</span><h3>{e(d["nav"])}</h3>'
                 f'<p>{e(d["short"])}</p>'
                 f'<span class="thumb">{img(d["thumb"], d["img_alt"], sizes="180px")}</span></a>')
    other = "".join(f'<div class="step rv rv-d{i % 3}" style="border-right:0;padding-left:0"><h3>{e(t)}</h3><p>{e(p)}</p></div>' for i, (t, p) in enumerate(OTHER))
    return f"""
<section class="hero" style="padding-bottom:clamp(32px,5vw,64px)"><div class="wrap">
 <p class="crumb rv"><a href="{url('')}">{e(T['home'])}</a> / {e(T['treat'])}</p>
 <span class="tag rv">{e(('services', 'સેવાઓ'))}</span>
 <h1 class="rv">{e(('Everything we treat, in one place.', 'અમે જે સારવાર કરીએ છીએ, એક જ જગ્યાએ.'))}</h1>
</div></section>
<section class="sec" style="padding-top:0"><div class="wrap"><div class="rows">{rows}</div></div></section>
<section class="sec sec-sage"><div class="wrap">
 <div class="sec-head"><div><span class="tag rv">{e(('also at the hospital', 'હોસ્પિટલમાં આ પણ'))}</span><h2 class="rv">{e(('Other services.', 'બીજી સેવાઓ.'))}</h2></div></div>
 <div class="steps" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:0 32px">{other}</div>
</div></section>
{cta()}"""


def page_about():
    equip = [("Operating microscope", "ઓપરેટિંગ માઇક્રોસ્કોપ"), ("Phaco machine for cataract surgery", "મોતિયાના ઓપરેશન માટે ફેકો મશીન"),
             ("Optical biometer, to calculate lens power", "લેન્સનો પાવર ગણવા ઓપ્ટિકલ બાયોમીટર"),
             ("Autorefractor and keratometer", "ઓટોરિફ્રેક્ટર અને કેરાટોમીટર"), ("Auto lensmeter, to read your current glasses", "હાલનાં ચશ્માંના નંબર માપવા ઓટો લેન્સમીટર"),
             ("General anaesthesia set-up for children", "બાળકોને બેભાન કરવા માટેની વ્યવસ્થા"), ("Autoclave sterilisation of instruments", "સાધનોનું ઓટોક્લેવ દ્વારા જંતુમુક્તિકરણ")]
    eq = "".join(f"<li>{e(x)}</li>" for x in equip)
    arch = "".join(f'<figure class="g-m rv rv-d{(i - 1) % 3}">{img(f"archive{i}", ("From the hospital archive", "હોસ્પિટલના જૂના ફોટામાંથી"), sizes="(max-width:820px) 50vw, 33vw")}</figure>' for i in range(1, 7))
    return f"""
<section><div class="wrap svc-hero">
 <div>
  <p class="crumb rv"><a href="{url('')}">{e(T['home'])}</a> / {e(T['about'])}</p>
  <span class="tag rv">{e(('about', 'અમારા વિશે'))}</span>
  <h1 class="rv">{e(C['doctor'])}</h1>
  <p class="lead rv rv-d1" style="margin-top:24px">{e(('Eye surgeon since 1997. MBBS and MS (Ophthalmology) from B.J. Medical College. Running Divyesh Eye Hospital in New Adajan, Surat, since 2006.', '1997થી આંખના સર્જન. બી.જે. મેડિકલ કોલેજમાંથી MBBS અને MS (આંખ). 2006થી ન્યુ અડાજણ, સુરતમાં દિવ્યેશ આઈ હોસ્પિટલ ચલાવે છે.'))}</p>
 </div>
 <div class="img rv rv-d1">{img('drdivyesh', ('Dr Divyesh Shah', 'ડૉ. દિવ્યેશ શાહ'), eager=True)}</div>
</div></section>
<section class="sec" style="padding-top:clamp(24px,4vw,48px)"><div class="wrap two">
 <div><span class="tag rv">{e(('the surgeon', 'સર્જન'))}</span><h2 class="rv">{e(('One doctor, from first check to last follow-up.', 'પહેલી તપાસથી છેલ્લા ફોલો-અપ સુધી એક જ ડૉક્ટર.'))}</h2></div>
 <div class="rv rv-d1">
  <p>{e(('Dr Divyesh Shah has been operating on eyes since 1997 and has run Divyesh Eye Hospital since 2006. As an NMC-registered eye surgeon, he has performed more than one lakh eye surgeries. He is the hospital’s surgeon. The doctor who examines you is the doctor who operates and who sees you after surgery.', 'ડૉ. દિવ્યેશ શાહ 1997થી આંખનાં ઓપરેશન કરે છે અને 2006થી દિવ્યેશ આઈ હોસ્પિટલ ચલાવે છે. NMC-રજિસ્ટર્ડ આંખના સર્જન તરીકે તેમણે 1 લાખથી વધુ આંખનાં ઓપરેશન કર્યાં છે. તેઓ હોસ્પિટલના સર્જન છે. જે ડૉક્ટર તપાસ કરે છે તે જ ઓપરેશન કરે છે અને ઓપરેશન પછી મળે છે.'))}</p>
  <p>{e(('His work covers cataract surgery in adults and children, glaucoma, retina and diabetic eye disease, squint, cornea, eyelid and tear duct problems, and artificial eyes.', 'તેમનું કામ પુખ્ત અને બાળકોમાં મોતિયાનું ઓપરેશન, ઝામર, પડદો અને ડાયાબિટીસની આંખની બીમારી, ત્રાંસી આંખ, કોર્નિયા, પોપચાં અને આંસુની નળીની તકલીફો, અને કૃત્રિમ આંખ સુધી ફેલાયેલું છે.'))}</p>
  <ul class="creds">
   <li><b>{e(('Qualifications', 'લાયકાત'))}</b><span>MBBS, MS (Ophthalmology)</span></li>
   <li><b>{e(('Trained at', 'અભ્યાસ'))}</b><span>B.J. Medical College</span></li>
   <li><b>{e(('Operating since', 'ઓપરેશન'))}</b><span>{e(('1997', '1997થી'))}</span></li>
   <li><b>{e(('At this hospital', 'આ હોસ્પિટલમાં'))}</b><span>{e(('Since 2006', '2006થી'))}</span></li>
   <li><b>{e(('Surgeries', 'ઓપરેશન'))}</b><span>{e(('More than 1 lakh, as an NMC-registered surgeon', '1 લાખથી વધુ, NMC-રજિસ્ટર્ડ સર્જન તરીકે'))}</span></li>
  </ul>
 </div>
</div></section>
<section class="sec sec-sage" id="equipment"><div class="wrap two">
 <div><span class="tag rv">{e(('the hospital', 'હોસ્પિટલ'))}</span><h2 class="rv">{e(('Equipment you can ask about.', 'સાધનો, જેના વિશે તમે પૂછી શકો.'))}</h2>
 <p class="rv rv-d1 muted">{e(('The hospital has its own operation theatre, examination rooms and waiting lounge at Modheshwari Complex, with Sure Optic in the same building.', 'મોઢેશ્વરી કોમ્પ્લેક્સમાં હોસ્પિટલનું પોતાનું ઓપરેશન થિયેટર, તપાસ રૂમ અને વેઇટિંગ લાઉન્જ છે, અને એ જ બિલ્ડિંગમાં શ્યોર ઓપ્ટિક છે.'))}</p></div>
 <ul class="ticks rv rv-d1">{eq}</ul>
</div></section>
<section class="sec" id="inside"><div class="wrap">
 <div class="sec-head"><div><span class="tag rv">{e(('inside', 'અંદરથી'))}</span><h2 class="rv">{e(('The rooms and the theatre.', 'રૂમ અને થિયેટર.'))}</h2></div></div>
 <div class="gal">
  <figure class="g-w rv">{img('otwide', ('Operation theatre', 'ઓપરેશન થિયેટર'), sizes='(max-width:820px) 100vw, 66vw')}<figcaption>{e(('Operation theatre', 'ઓપરેશન થિયેટર'))}</figcaption></figure>
  <figure class="g-m rv rv-d1">{img('otmachines', ('Surgical equipment', 'ઓપરેશનનાં સાધનો'))}<figcaption>{e(('Theatre equipment', 'થિયેટરનાં સાધનો'))}</figcaption></figure>
  <figure class="g-m rv">{img('clinicroom', ('Examination room', 'તપાસ રૂમ'))}<figcaption>{e(('Examination room', 'તપાસ રૂમ'))}</figcaption></figure>
  <figure class="g-w rv rv-d1">{img('corridor', ('Examination area', 'તપાસ વિભાગ'), sizes='(max-width:820px) 100vw, 66vw')}<figcaption>{e(('Examination area', 'તપાસ વિભાગ'))}</figcaption></figure>
  <figure class="g-l rv">{img('lobby', ('Waiting area', 'બેસવાની જગ્યા'))}<figcaption>{e(('Waiting area', 'બેસવાની જગ્યા'))}</figcaption></figure>
  <figure class="g-p rv rv-d1">{img('exam', ('Dr Shah examining a patient', 'દર્દીની તપાસ કરતા ડૉ. શાહ'))}<figcaption>{e(('At the slit lamp', 'સ્લિટ લેમ્પ પર'))}</figcaption></figure>
 </div>
</div></section>
<section class="sec" style="padding-top:0"><div class="wrap">
 <div class="sec-head"><div><span class="tag rv">{e(('archive', 'જૂના ફોટા'))}</span><h2 class="rv">{e(('From the hospital’s early years.', 'હોસ્પિટલનાં શરૂઆતનાં વર્ષોમાંથી.'))}</h2></div></div>
 <div class="gal gal-sm">{arch}</div>
</div></section>
{cta()}"""


def page_sureoptic():
    so = C["sure_optic"]
    brands = "".join(f"<li>{html.escape(b)}</li>" for b in so["brands"])
    addr = so["gu"] if LANG == "gu" else f"{so['street']}, {C['address']['city']} {C['address']['postal']}"
    return f"""
<section><div class="wrap svc-hero">
 <div>
  <p class="crumb rv"><a href="{url('')}">{e(T['home'])}</a> / Sure Optic</p>
  <span class="tag rv">{e(('optical store', 'ઓપ્ટિકલ સ્ટોર'))}</span>
  <h1 class="rv">{e(('Sure Optic. Your glasses, made next door to your eye check.', 'શ્યોર ઓપ્ટિક. આંખની તપાસની બાજુમાં જ તમારા ચશ્માં.'))}</h1>
  <p class="lead rv rv-d1" style="margin-top:24px">{e(('Sure Optic is the optical store linked to Divyesh Eye Hospital, at shop 104 in the same complex. Bring your prescription from the hospital and choose frames and lenses in one visit.', 'શ્યોર ઓપ્ટિક દિવ્યેશ આઈ હોસ્પિટલ સાથે જોડાયેલો ઓપ્ટિકલ સ્ટોર છે, એ જ કોમ્પ્લેક્સમાં દુકાન નંબર 104. હોસ્પિટલનો નંબર લઈને એક જ મુલાકાતમાં ફ્રેમ અને લેન્સ પસંદ કરો.'))}</p>
  <div class="btns rv rv-d2"><a class="btn btn-ink" href="tel:{so['phone']}">{ICON['phone']}{so['phone_display']}</a><a class="btn btn-line" href="mailto:{so['email']}">{so['email']}</a></div>
 </div>
 <div class="rv rv-d1" style="background:#fff;border-radius:var(--radius);aspect-ratio:4/3;display:grid;place-items:center;border:1px solid var(--line)"><img src="/assets/img/sureopticlogo.png" alt="Sure Optic logo" width="500" height="261" style="max-width:70%" fetchpriority="high"></div>
</div></section>
{marquee(so['brands'], 'brands')}
<section class="sec" style="padding-top:0"><div class="wrap two">
 <div><span class="tag rv">{e(('at the store', 'સ્ટોરમાં'))}</span><h2 class="rv">{e(('What you can get here.', 'અહીં શું મળે છે.'))}</h2></div>
 <ul class="ticks rv rv-d1">
  <li>{e(('Prescription spectacles for distance, reading and computer use', 'દૂર, વાંચવા અને કમ્પ્યુટર માટે નંબરના ચશ્માં'))}</li>
  <li>{e(('Progressive lenses for people who need both distance and reading power', 'દૂર અને નજીક બંને નંબર માટે પ્રોગ્રેસિવ લેન્સ'))}</li>
  <li>{e(('Anti-glare and photochromic (darken in sunlight) lenses', 'એન્ટી-ગ્લેર અને તડકામાં કાળા થતા (ફોટોક્રોમિક) લેન્સ'))}</li>
  <li>{e(('Children’s frames, and sunglasses', 'બાળકોની ફ્રેમ અને સનગ્લાસ'))}</li>
 </ul>
</div></section>
<section class="sec sec-sage"><div class="wrap two">
 <div><span class="tag rv">{e(('brands', 'બ્રાન્ડ'))}</span><h2 class="rv">{e(('Brands at Sure Optic.', 'શ્યોર ઓપ્ટિકની બ્રાન્ડ.'))}</h2><p class="muted rv rv-d1">{e(('Stock changes, so call ahead if you want a particular frame.', 'સ્ટોક બદલાતો રહે છે, ચોક્કસ ફ્રેમ જોઈતી હોય તો પહેલાં ફોન કરો.'))}</p></div>
 <ul class="ticks rv rv-d1" style="columns:2;column-gap:32px">{brands}</ul>
</div></section>
<section class="sec"><div class="wrap two">
 <div><span class="tag rv">{e(('find us', 'સરનામું'))}</span><h2 class="rv">{e(('Shop 104, same building as the hospital.', 'દુકાન 104, હોસ્પિટલવાળી જ બિલ્ડિંગમાં.'))}</h2></div>
 <ul class="info rv rv-d1">
  <li><b>{e(('Address', 'સરનામું'))}</b><span>{html.escape(addr)}</span></li>
  <li><b>{e(('Phone', 'ફોન'))}</b><span><a href="tel:{so['phone']}">{so['phone_display']}</a></span></li>
  <li><b>{e(('Email', 'ઈમેલ'))}</b><span><a href="mailto:{so['email']}">{so['email']}</a></span></li>
 </ul>
</div></section>
{cta()}"""


def page_learn():
    toc = "".join(f'<li><a href="#{aid}">{e(t)}</a></li>' for aid, t, _ in LEARN)
    arts = "".join(f'<article id="{aid}" class="rv" style="scroll-margin-top:100px"><h2>{e(t)}</h2>' + "".join(f"<p>{e(p)}</p>" for p in ps) + "</article>" for aid, t, ps in LEARN)
    return f"""
<section class="hero" style="padding-bottom:clamp(24px,4vw,48px)"><div class="wrap">
 <p class="crumb rv"><a href="{url('')}">{e(T['home'])}</a> / {e(T['learn'])}</p>
 <span class="tag rv">{e(('patient information', 'દર્દીઓ માટે માહિતી'))}</span>
 <h1 class="rv">{e(('Short answers about your eyes.', 'આંખ વિશે ટૂંકા જવાબો.'))}</h1>
</div></section>
<section class="sec" style="padding-top:0"><div class="wrap two" style="grid-template-columns:.6fr 1.4fr">
 <nav aria-label="{e(('On this page', 'આ પાના પર'))}"><ul class="ticks" style="position:sticky;top:100px">{toc}</ul></nav>
 <div class="prose">{arts}<p class="note">{e(('This is general information. It does not replace an eye examination.', 'આ સામાન્ય માહિતી છે. તે આંખની તપાસની જગ્યા લેતી નથી.'))}</p></div>
</div></section>
{cta()}"""


def page_reviews():
    revs = review_cards()
    empty = "" if revs else f'<p class="lead rv">{e(("We are adding reviews from our Google profile here. Until then, you can read every review directly on Google.", "અમારી ગૂગલ પ્રોફાઇલ પરના રિવ્યૂ અહીં ઉમેરી રહ્યા છીએ. ત્યાં સુધી બધા રિવ્યૂ સીધા ગૂગલ પર વાંચી શકો છો."))}</p>'
    return f"""
<section class="hero" style="padding-bottom:clamp(24px,4vw,48px)"><div class="wrap">
 <p class="crumb rv"><a href="{url('')}">{e(T['home'])}</a> / {e(T['reviews'])}</p>
 <span class="tag rv">{e(('reviews', 'રિવ્યૂ'))}</span>
 <h1 class="rv">{e(('What patients say, on Google.', 'દર્દીઓ ગૂગલ પર શું કહે છે.'))}</h1>
 <p class="lead rv rv-d1" style="margin-top:24px">{e(('Reviews below are copied word for word from our Google Business Profile. We do not edit them, pick them for money or gifts, or write them ourselves.', 'નીચેના રિવ્યૂ અમારી ગૂગલ પ્રોફાઇલ પરથી શબ્દશઃ લીધેલા છે. અમે તેમાં ફેરફાર કરતા નથી, પૈસા કે ભેટ માટે પસંદ કરતા નથી, કે જાતે લખતા નથી.'))}</p>
</div></section>
<section class="sec" style="padding-top:0"><div class="wrap">
 {rating_block()}{revs}{empty}
 <div class="rv" style="margin-top:28px">{google_buttons()}</div>
</div></section>
<section class="sec sec-sage" id="write"><div class="wrap two">
 <div><span class="tag rv">{e(('after your visit', 'મુલાકાત પછી'))}</span><h2 class="rv">{e(('Please tell others how it went.', 'તમારો અનુભવ બીજાને જણાવો.'))}</h2></div>
 <div class="rv rv-d1"><p>{e(('A few honest lines on Google help other families in Surat choose where to take their parents and children. Good, bad or mixed, we would like to hear it.', 'ગૂગલ પર થોડી પ્રામાણિક લીટીઓ સુરતના બીજા પરિવારોને માતા-પિતા અને બાળકો માટે હોસ્પિટલ પસંદ કરવામાં મદદ કરે છે. સારો, ખરાબ કે મિશ્ર, દરેક અનુભવ અમારે સાંભળવો છે.'))}</p>
 <a class="btn btn-ink" href="/review" target="_blank" rel="noopener">{e(('Write a Google review', 'ગૂગલ રિવ્યૂ લખો'))} ↗</a></div>
</div></section>
<section class="sec" id="feedback"><div class="wrap two">
 <div><span class="tag rv">{e(('direct to the doctor', 'સીધું ડૉક્ટરને'))}</span><h2 class="rv">{e(('Or tell Dr Divyesh Shah directly.', 'અથવા સીધું ડૉ. દિવ્યેશ શાહને જણાવો.'))}</h2>
 <p class="muted rv rv-d1">{e(('Something we should fix, or someone on the staff you want to thank? This message goes to Dr Shah. It is in addition to Google, and you are always welcome to post there as well.', 'કંઈ સુધારવા જેવું છે, કે સ્ટાફમાં કોઈનો આભાર માનવો છે? આ સંદેશ ડૉ. શાહ સુધી પહોંચે છે. તે ગૂગલ ઉપરાંત છે, ત્યાં પણ લખવા તમારું હંમેશા સ્વાગત છે.'))}</p></div>
 <div class="rv rv-d1">{feedback_form()}</div>
</div></section>
{cta()}"""


def page_contact():
    a = C["address"]
    addr = a["gu"] if LANG == "gu" else f"{a['street']}, {a['city']}, {a['region']} {a['postal']}"
    return f"""
<section class="hero" style="padding-bottom:clamp(24px,4vw,48px)"><div class="wrap">
 <p class="crumb rv"><a href="{url('')}">{e(T['home'])}</a> / {e(T['contact'])}</p>
 <span class="tag rv">{e(('contact', 'સંપર્ક'))}</span>
 <h1 class="rv">{e(('Book a visit.', 'મુલાકાત નક્કી કરો.'))}</h1>
 <p class="lead rv rv-d1" style="margin-top:24px">{e(('The quickest way is WhatsApp or a call. The form works too, and we reply during OPD hours.', 'સૌથી ઝડપી રીત વોટ્સએપ કે ફોન છે. ફોર્મ પણ ચાલે, OPD સમય દરમિયાન જવાબ આપીએ છીએ.'))}</p>
 <div class="rv rv-d2">{contact_buttons(book=False)}</div>
</div></section>
<section class="sec" id="book" style="padding-top:clamp(24px,4vw,48px)"><div class="wrap two">
 <div><span class="tag rv">{e(('appointment request', 'એપોઇન્ટમેન્ટ વિનંતી'))}</span><h2 class="rv">{e(('Send a request.', 'વિનંતી મોકલો.'))}</h2></div>
 <div class="rv rv-d1">{book_form()}</div>
</div></section>
<section class="sec sec-sage"><div class="wrap two">
 <div>
  <span class="tag rv">{e(('find us', 'સરનામું'))}</span><h2 class="rv">{e(('Opposite L.P. Savani School, Honey Park Road.', 'એલ.પી. સવાણી સ્કૂલની સામે, હની પાર્ક રોડ.'))}</h2>
  <ul class="info rv rv-d1" style="margin-top:28px">
   <li><b>{e(('Address', 'સરનામું'))}</b><span>{e(C['name'])}<br>{html.escape(addr)}</span></li>
   <li><b>{e(('Phone and WhatsApp', 'ફોન અને વોટ્સએપ'))}</b><span><a href="tel:{C['phone_main']}">{C['phone_main_display']}</a></span></li>
   <li><b>{e(('Email', 'ઈમેલ'))}</b><span><a href="mailto:{C['email']}">{C['email']}</a></span></li>
   <li><b>{e(('Hours', 'સમય'))}</b><span>{e(C['hours'])}</span></li>
   <li><b>Sure Optic</b><span>{e(('Shop 104, same building', 'દુકાન 104, એ જ બિલ્ડિંગ'))} · <a href="tel:{C['sure_optic']['phone']}">{C['sure_optic']['phone_display']}</a></span></li>
  </ul>
  <p class="rv" style="margin-top:24px"><a class="btn btn-ink" href="{C['google_maps_url']}" target="_blank" rel="noopener">{e(('Open in Google Maps', 'ગૂગલ મેપ્સમાં ખોલો'))} ↗</a></p>
 </div>
 <div class="map rv rv-d1"><iframe src="{C['google_maps_embed']}" title="{e(('Map to Divyesh Eye Hospital', 'દિવ્યેશ આઈ હોસ્પિટલનો નકશો'))}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
</div></section>"""


def page_404():
    return f"""
<section class="hero"><div class="wrap">
 <span class="tag">404</span>
 <h1>{e(('This page has moved.', 'આ પાનું ખસી ગયું છે.'))}</h1>
 <p class="lead" style="margin-top:24px">{e(('Our website was rebuilt. Try the home page, or call us.', 'અમારી વેબસાઇટ નવી બની છે. હોમ પેજ જુઓ, અથવા ફોન કરો.'))}</p>
 <div class="btns"><a class="btn btn-ink" href="{url('')}">{e(T['home'])}</a><a class="btn btn-line" href="tel:{C['phone_main']}">{C['phone_main_display']}</a></div>
</div></section>"""


def pages():
    P = [
        dict(slug="", title=("Eye hospital in Adajan, Surat · Dr Divyesh Shah", "અડાજણ, સુરતમાં આંખની હોસ્પિટલ · ડૉ. દિવ્યેશ શાહ"), bare_title=False,
             desc=("Divyesh Eye Hospital, New Adajan, Surat. Cataract, glaucoma, retina, squint, SMILE pro, LASIK, ICL and artificial eye care by Dr Divyesh Shah, MS (Ophthalmology), operating since 1997. Call or WhatsApp +91 78743 84848.",
                   "દિવ્યેશ આઈ હોસ્પિટલ, ન્યુ અડાજણ, સુરત. 1997થી ઓપરેશન કરતા ડૉ. દિવ્યેશ શાહ, MS (આંખ) દ્વારા મોતિયો, ઝામર, પડદો, ત્રાંસી આંખ, LASIK અને કૃત્રિમ આંખની સારવાર. ફોન કે વોટ્સએપ +91 78743 84848."),
             body=page_home, schema=[clinic_schema(), doctor_schema()]),
        dict(slug="about", title=("Dr Divyesh Shah, eye surgeon", "ડૉ. દિવ્યેશ શાહ, આંખના સર્જન"),
             desc=("Dr Divyesh Shah, MBBS, MS (Ophthalmology), B.J. Medical College. Operating since 1997, at Divyesh Eye Hospital, New Adajan, Surat since 2006, with more than 1 lakh eye surgeries.",
                   "ડૉ. દિવ્યેશ શાહ, MBBS, MS (આંખ), બી.જે. મેડિકલ કોલેજ. 1997થી ઓપરેશન, 2006થી દિવ્યેશ આઈ હોસ્પિટલ, ન્યુ અડાજણ, સુરતમાં, 1 લાખથી વધુ ઓપરેશન."),
             body=page_about, schema=[doctor_schema(), clinic_schema()], og="drdivyesh"),
        dict(slug="services", title=("Eye treatments", "આંખની સારવાર"),
             desc=("All eye treatments at Divyesh Eye Hospital, Surat: cataract, glaucoma, retina, SMILE pro, LASIK and ICL, squint, cornea and keratoconus, eyelid and tear duct surgery, artificial eye.",
                   "દિવ્યેશ આઈ હોસ્પિટલ, સુરતમાં આંખની બધી સારવાર: મોતિયો, ઝામર, પડદો, SMILE pro, LASIK અને ICL, ત્રાંસી આંખ, કોર્નિયા, પોપચાં અને આંસુની નળી, કૃત્રિમ આંખ."),
             body=page_services, schema=[]),
    ]
    for s in ORDER:
        d = SERVICES[s]
        P.append(dict(slug=s, title=d["title"], desc=d["desc"], body=(lambda s=s: page_service(s)), schema=[faq_schema(d["faqs"])], og=d["img"]))
    P += [
        dict(slug="sureoptic", title=("Sure Optic, optical store in Adajan", "શ્યોર ઓપ્ટિક, અડાજણમાં ઓપ્ટિકલ સ્ટોર"),
             desc=("Sure Optic, shop 104, Modheshwari Complex, New Adajan, Surat. Spectacles, progressive and anti-glare lenses, next to Divyesh Eye Hospital.",
                   "શ્યોર ઓપ્ટિક, દુકાન 104, મોઢેશ્વરી કોમ્પ્લેક્સ, ન્યુ અડાજણ, સુરત. દિવ્યેશ આઈ હોસ્પિટલની બાજુમાં ચશ્માં અને લેન્સ."),
             body=page_sureoptic, schema=[optic_schema()]),
        dict(slug="learn", title=("Eye health information", "આંખના આરોગ્યની માહિતી"),
             desc=("Plain answers about how the eye works, 6/6 vision, screen use, diabetes and care after eye surgery, from Divyesh Eye Hospital, Surat.",
                   "આંખ કેવી રીતે કામ કરે, 6/6 નજર, સ્ક્રીનનો ઉપયોગ, ડાયાબિટીસ અને ઓપરેશન પછીની કાળજી વિશે સરળ જવાબો."),
             body=page_learn, schema=[]),
        dict(slug="reviews", title=("Patient reviews", "દર્દીઓના રિવ્યૂ"),
             desc=("Read patient reviews of Divyesh Eye Hospital, Surat, copied unedited from Google, and leave your own.",
                   "દિવ્યેશ આઈ હોસ્પિટલ, સુરતના ગૂગલ પરના દર્દીઓના રિવ્યૂ વાંચો અને તમારો રિવ્યૂ લખો."),
             body=page_reviews, schema=[]),
        dict(slug="contact", title=("Book an appointment", "એપોઇન્ટમેન્ટ"),
             desc=("Book at Divyesh Eye Hospital, 102 Modheshwari Complex, opp. L.P. Savani School, New Adajan, Surat. Call or WhatsApp +91 78743 84848. Mon to Sat, 10 am to 8 pm.",
                   "દિવ્યેશ આઈ હોસ્પિટલ, 102 મોઢેશ્વરી કોમ્પ્લેક્સ, એલ.પી. સવાણી સ્કૂલ સામે, ન્યુ અડાજણ, સુરત. ફોન કે વોટ્સએપ +91 78743 84848."),
             body=page_contact, schema=[clinic_schema()]),
    ]
    return P


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def build():
    global LANG
    count = 0
    for lang in ("en", "gu"):
        LANG = lang
        for p in pages():
            fname = (p["slug"] or "index") + ".html"
            out = os.path.join(OUT, fname) if lang == "en" else os.path.join(OUT, "gu", fname)
            write(out, head(p) + header(p) + p["body"]() + footer())
            count += 1
        p404 = dict(slug="", title=("Page not found", "પાનું મળ્યું નથી"), desc=("Page not found", "પાનું મળ્યું નથી"), body=page_404, schema=[])
        if lang == "en":
            write(os.path.join(OUT, "404.html"), (head(p404) + header(p404) + page_404() + footer()).replace('<head>', '<head>\n<meta name="robots" content="noindex">', 1))
    LANG = "en"
    # config for the browser
    cfg = {"whatsapp": C["whatsapp"], "formEndpoint": C.get("form_endpoint", "")}
    write(os.path.join(OUT, "assets", "config.js"), "window.DEH = " + json.dumps(cfg) + ";\n")
    # sitemap
    today = datetime.date.today().isoformat()
    urls = []
    for p in pages():
        for lang in ("en", "gu"):
            alt = "".join(f'<xhtml:link rel="alternate" hreflang="{l}-IN" href="{DOMAIN + url(p["slug"], l)}"/>' for l in ("en", "gu"))
            urls.append(f'<url><loc>{DOMAIN + url(p["slug"], lang)}</loc><lastmod>{today}</lastmod>{alt}</url>')
    write(os.path.join(OUT, "sitemap.xml"), '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(urls) + "\n</urlset>\n")
    write(os.path.join(OUT, "robots.txt"), f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
    # vercel config: clean URLs, redirects from the old ASP.NET site, /review shortcut
    old = {
        "index.aspx": "/", "AboutUs.aspx": "/about", "ContactUs.aspx": "/contact", "Cataract.aspx": "/cataract",
        "Glaucoma.aspx": "/glaucoma", "DiabeticRetinopathy.aspx": "/retina", "Diagnostic-Tools.aspx": "/about#equipment",
        "EyeAnatomy.aspx": "/learn#how-the-eye-works", "How-the-Human-Eye-Works.aspx": "/learn#how-the-eye-works",
        "How-to-Wach-TV.aspx": "/learn#tv", "How-to-Work-on-The-Computer.aspx": "/learn#screens", "Photos.aspx": "/about#inside",
        "Services.aspx": "/services", "Squint.aspx": "/squint", "SureOptic.aspx": "/sureoptic", "Videos.aspx": "/about#inside",
        "YAG-Laser-Surgery.aspx": "/cataract#yag", "20-20-Vision.aspx": "/learn#vision-6-6",
    }
    redirects = []
    for k, v in old.items():
        for variant in {k, k.lower()}:
            redirects.append({"source": "/" + variant, "destination": v, "permanent": True})
    redirects.append({"source": "/Default.aspx", "destination": "/", "permanent": True})
    redirects.append({"source": "/default.aspx", "destination": "/", "permanent": True})
    review_target = C.get("google_review_url") or C["google_maps_url"]
    redirects.append({"source": "/review", "destination": review_target, "permanent": False})
    redirects.append({"source": "/book", "destination": "/contact#book", "permanent": False})
    vercel = {
        "outputDirectory": "public", "cleanUrls": True, "trailingSlash": False, "redirects": redirects,
        "headers": [
            {"source": "/assets/img/(.*)", "headers": [{"key": "Cache-Control", "value": "public, max-age=31536000, immutable"}]},
            {"source": "/(.*)", "headers": [{"key": "X-Content-Type-Options", "value": "nosniff"},
                                             {"key": "Referrer-Policy", "value": "strict-origin-when-cross-origin"}]},
        ],
    }
    write(os.path.join(OUT, "..", "vercel.json"), json.dumps(vercel, indent=2) + "\n")
    # IIS (Plesk on Windows): same redirects, clean URLs, webp type, custom 404
    from xml.sax.saxutils import quoteattr
    rules = []
    for i, (k, v) in enumerate(old.items()):
        rules.append(f'<rule name="old{i}" stopProcessing="true"><match url="^{k.replace(".", "\\.")}$" ignoreCase="true"/><action type="Redirect" url={quoteattr(v)} redirectType="Permanent"/></rule>')
    rules.append('<rule name="default-aspx" stopProcessing="true"><match url="^default\\.aspx$" ignoreCase="true"/><action type="Redirect" url="/" redirectType="Permanent"/></rule>')
    rules.append(f'<rule name="review" stopProcessing="true"><match url="^review/?$" ignoreCase="true"/><action type="Redirect" url={quoteattr(review_target)} redirectType="Found"/></rule>')
    rules.append('<rule name="book" stopProcessing="true"><match url="^book/?$" ignoreCase="true"/><action type="Redirect" url="/contact#book" redirectType="Found"/></rule>')
    rules.append('<rule name="strip-html" stopProcessing="true"><match url="^(.+)\\.html$"/><conditions><add input="{REQUEST_METHOD}" pattern="GET"/><add input="{URL}" pattern="^/404\\.html$" negate="true"/></conditions><action type="Redirect" url="/{R:1}" redirectType="Permanent"/></rule>')
    rules.append('<rule name="clean-urls" stopProcessing="true"><match url="^(.+?)/?$"/><conditions><add input="{REQUEST_FILENAME}" matchType="IsFile" negate="true"/><add input="{REQUEST_FILENAME}" matchType="IsDirectory" negate="true"/><add input="{REQUEST_FILENAME}.html" matchType="IsFile"/></conditions><action type="Rewrite" url="{R:1}.html"/></rule>')
    webconfig = ('<?xml version="1.0" encoding="UTF-8"?>\n<configuration><system.webServer>'
        '<defaultDocument enabled="true"><files><clear/><add value="index.html"/></files></defaultDocument>'
        '<staticContent><remove fileExtension=".webp"/><mimeMap fileExtension=".webp" mimeType="image/webp"/>'
        '<clientCache cacheControlMode="UseMaxAge" cacheControlMaxAge="7.00:00:00"/></staticContent>'
        '<httpErrors errorMode="Custom" existingResponse="Replace"><remove statusCode="404" subStatusCode="-1"/>'
        '<error statusCode="404" path="/404.html" responseMode="ExecuteURL"/></httpErrors>'
        '<httpProtocol><customHeaders><remove name="X-Powered-By"/><add name="X-Content-Type-Options" value="nosniff"/></customHeaders></httpProtocol>'
        '<rewrite><rules>' + "".join(rules) + '</rules></rewrite>'
        '</system.webServer></configuration>\n')
    write(os.path.join(OUT, "web.config"), webconfig)
    print(f"Built {count} pages into {OUT}")


if __name__ == "__main__":
    build()
