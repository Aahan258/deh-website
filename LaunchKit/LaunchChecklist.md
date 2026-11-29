# DEH 3.0 launch checklist

The old site keeps running until step 5. Nothing here touches the Google Business Profile's ratings or reviews.

## 0. Today: security
- [ ] Change the Quadsoft hosting password and the old admin panel password. Both were shared in a chat.

## 1. Check the facts on the site (Dad, 10 minutes)
Open the site (preview link from Vercel, step 4) and confirm each line, or tell Aahan what to change in `src/clinic.json` / `src/content.py`:
- [ ] "The doctor who examines you is the doctor who operates and sees you at every follow-up" (home and About page).
- [ ] Services offered in the hospital itself: LASIK, ICL, retina laser, eye injections, retinal surgery, YAG laser, glaucoma laser, C3R. Remove any that are referred out.
- [ ] Sure Optic brands list, and that Sure Optic is shop 104.
- [ ] The six archive photos on the About page are fine to show.
- [ ] Gujarati text read once by someone fluent (open any page, click ગુજરાતી).

## 2. Google Business Profile links (done 29 Nov 2026)
- [x] Review link, rating (4.9 from 110 reviews), six real reviews and the Maps link are in `src/clinic.json` and `src/reviews.json`.
- [x] Address matches the profile; hours match (open 10 am to 8 pm, OPD 10 to 1 and 5 to 8).

## 3. Forms → Google Sheet + Gmail (10 minutes)
- [ ] Follow the steps at the top of `LaunchKit/FormsAppsScript.gs`.
- [ ] Paste the Web app URL into `clinic.json` as `form_endpoint`, run `python3 src/build.py`.
Until this is done, the forms open WhatsApp with the patient's details filled in, so nothing is lost.

## 4. Put the code on GitHub and Vercel (15 minutes)
- [ ] github.com → New repository → name `deh-website`, Private → "uploading an existing file" → drag the whole DEH 3.0 folder contents in → Commit.
- [ ] vercel.com → Add New → Project → import `deh-website`. Framework: Other. Leave build command empty. Deploy.
- [ ] Open the `.vercel.app` preview link on a phone and do step 1 there.

## 5. Point the domain to Vercel (15 minutes, then wait up to a few hours)
- [ ] Vercel → Project → Settings → Domains → add `divyesheyehospital.com` and `www.divyesheyehospital.com`. Set `www` as primary.
- [ ] Vercel shows the DNS records to add (an A record for the bare domain and a CNAME for www). Copy those exact values.
- [ ] Log in where the domain's DNS is managed (Quadsoft panel → DNS, or the registrar). Change **only** the A record for `@` and the record for `www`.
- [ ] **Do not change MX records or nameservers.** The email info@divyesheyehospital.com runs on them.
- [ ] When Vercel shows both domains as "Valid", open the site, then try an old link like divyesheyehospital.com/Cataract.aspx. It should land on the new Cataract page.
- [ ] Keep the old hosting for one month, then cancel.

## 6. Tell Google (15 minutes)
- [ ] search.google.com/search-console → Add property → Domain → verify (it gives a TXT record to add at the same DNS place).
- [ ] Sitemaps → submit `sitemap.xml`.
- [ ] Business Profile → Edit profile → Contact: phone `078743 84848` (an earlier attempt was rejected; resubmit once the site shows this number), Chat link `https://wa.me/917874384848`, Website `https://www.divyesheyehospital.com`.
- [ ] Bookings → Appointment link: `https://www.divyesheyehospital.com/contact#book`.
- [ ] If Google asks to verify the phone change, do it from the hospital phone.

## 7. Reviews, every week
- [ ] Print `ReviewCardA6.pdf` (two copies): reception desk and Sure Optic counter. The QR works once step 5 is live.
- [ ] Post-visit WhatsApp to every patient: `WhatsAppMessages.md`.
- [ ] Reply to every new Google review (templates in the same file).

## 8. Once a month (Aahan, 10 minutes)
- [ ] Update rating, count and date in `clinic.json`; add new reviews to `reviews.json`; run `python3 src/build.py`; upload the changed files to GitHub. Vercel republishes on its own.
