# Resolving location from voice across Tamil Nadu: datasets, services, techniques, licences (29 Nov 2026)

The question: a caller says "Tower Park back side", "Periyar bus stand kitta", "Gandhipuram 3rd street", a village name or a ward number, in Tamil, Tanglish or English. How do we turn that into the right local body, ward, department office and (only when the caller said one) street, for all of Tamil Nadu, without inventing anything?

Repo context read first: `state_packs/tn.json` (11 `spoken_areas` regexes, 6 `landmarks`, 2 `ambiguous_areas`), `backend/state_packs.py` (`match_landmark` is a plain substring test over aliases; the first alias that matches wins), `data/civic/tn_public_catalog.json` (`lgd` source points to `https://panchayat.gov.in/lgd/`, discovery only), `docs/audit/open-voice-drafter-build4-live-trace.md` (L9, L22–L25, L39, L43), `docs/architecture/VOICE_AGENT_ARCHITECTURE.md`.

Why the live failures happened, mapped to the code:
- **Madurai "bus stand" → Chennai (L22/L25):** the Chennai entry "Vijayanagar Bus Stand" has the bare alias `"bus stand"`, and `match_landmark` returns the first substring hit regardless of district. Generic words must never be aliases, and district must narrow before matching.
- **Made-up streets (L9, L23):** the gazetteer's `name`/`street` is copied into the citizen's address. The landmark should set ward/zone only. The place text must stay as the caller said it.
- **Tamil script not recognised (L39):** each alias exists in one script only. "வேலச்சேரி" (with ல) is not "வேளச்சேரி" (with ள), so even the Tamil regex misses an STT spelling variant.
- **Raw sentence stored (L24):** no place-span extraction; the whole utterance becomes the address, and the next turn overwrites it.

All web sources were checked on 29 Nov 2026 unless stated otherwise. OSM counts come from one Overpass count query I ran on that date (OSM data timestamp 2026-11-28T21:52Z).

---

## 1. Datasets

| Dataset | Coverage | Format | Licence | Tamil names? | Update / date | URL |
|---|---|---|---|---|---|---|
| **LGD (Local Government Directory), bulk download** | All India: states, districts, sub-districts, villages, ULBs, ULB wards ("with coverage"), PRI wards, village↔gram panchayat mapping, development blocks with covered villages, pincode↔village and pincode↔urban mapping, assembly/parliament ↔ local body mapping, "ULB localities" | PDF, HTML, XLS, ODT reports, one entity / whole state / "only modifications" with date filters. **Every report needs a CAPTCHA.** | Portal: no licence stated. The same LGD datasets on data.gov.in/AIKosh are under GODL-India | Has a local-language name field in LGD generally; **not checked for TN** (download needs CAPTCHA) | Continuously maintained by states ("owned, updated and managed by the Panchayats and State Panchayati Raj Department"); data.gov.in copies say monthly | https://lgdirectory.gov.in/downloadDirectory.do |
| LGD on data.gov.in / AIKosh (Local Bodies, Villages, Sub-districts, Villages with PIN codes) | All India | CSV via portal (data.gov.in pages are JS-rendered; no API: "The API for this resource does not exist") | GODL-India | Not confirmed | Monthly; AIKosh Local Bodies uploaded 25 Jun 2025 | https://www.data.gov.in/resource/local-government-directory-lgd-local-bodies · https://aikosh.indiaai.gov.in/home/datasets/details/local_government_directory_lgd_local_bodies.html |
| LGD web services (NIC) | States → villages, local bodies, blocks | SOAP/REST (2019 doc v1.6) | Not stated | Not confirmed | Doc dated 13 Aug 2019; current status unknown | https://cdnbbsr.s3waas.gov.in/s316026d60ff9b54410b3435b403afd226/uploads/2023/02/2023022715-1.pdf (as indexed by search; not opened) |
| LGD unofficial mirror (ramseraph) | Scraped LGD reports | Parquet + original CSVs, by collection date | **None stated**; "public data collected from Indian government sources". Note: it exists to avoid LGD's CAPTCHA forms | As LGD | Varies per report | https://ramseraph.github.io/opendata/lgd/ |
| TN Statistical Handbook 2022-23, ch. 33 Local Bodies (DES) | TN counts by district | PDF (180 KB) | TN Govt publication, no open licence stated | No | Created 8 Jul 2025, figures for 2022-23 | https://www.des.tn.gov.in/sites/default/files/2025-07/33%20LOCAL%20BODIES_0.pdf |
| Census 2011 District Census Handbooks (Part A = Village & Town Directory, Part B = village/town PCA) | Every TN district | PDF (per district, several MB), some XLS tables on NADA | Govt of India publication; no open licence on the page | Part A has names in English; Tamil not confirmed | 2011 (pre-dates 2019 district splits and later ULB upgrades) | https://new.census.gov.in/nada/index.php/catalog/1139 (Ramanathapuram example) · https://censusindia.gov.in/nada/index.php/catalog/11356 |
| TNRD Census 2011 village panchayat population PDFs | Village panchayats by district | PDF | Not stated | No | 2011 data | https://www.tnrd.tn.gov.in/databases/census_of_india_2011TN/pdf/15Thanjavur.pdf |
| **India Post: All India Pincode Directory** | ~all post offices: circle, region, division, office, pincode, office type, delivery, district, state (lat/long present in older releases; not confirmed now) | CSV | GODL-India | No | Monthly ("till last month") | https://data.gov.in/resource/all-india-pincode-directory-till-last-month · https://aikosh.indiaai.gov.in/home/datasets/details/all_india_pincode_directory_till_last_month_1.html |
| India Post: Delivery post office pincode boundary | All India polygons | GeoJSON | GODL-India | No | Half-yearly; metadata 30 Jun 2025 | https://aikosh.indiaai.gov.in/home/datasets/details/all_india_pincode_boundary_geo_json.html |
| **OpenStreetMap (Geofabrik southern-zone extract)** | South India incl. TN. In TN: 23,403 named `place=*` features, **6,120 (26%) with `name:ta`**; 29,481 named amenities, 2,429 (8%) with `name:ta`; 592 bus stations, 62 (10%) with `name:ta`; 55,255 named highway ways, 8,638 (16%) with `name:ta`; 4,683 named places of worship, 2,190 schools, 5,699 hospitals | `.osm.pbf` (southern-zone 535 MB), shapefile/GPKG | **ODbL 1.0** (see §2 obligations) | Partly (figures left) | Daily | https://download.geofabrik.de/asia/india/southern-zone.html · https://www.openstreetmap.org/copyright |
| OSM ward boundaries in TN (`boundary=administrative`, `admin_level=10`) | 421 relations: 364 named "Ward N", clustered at Chennai (199), Coimbatore area (100) and Tiruchirappalli area (65, my inference from centroids); 57 others are village boundaries from Census 2011/TNRD. **No Madurai, Salem, Tirunelveli or Erode ward polygons found** | OSM relations | ODbL | 46 of 421 have `name:ta` | Unknown vintage; most have no `source` tag | Overpass query, 29 Nov 2026 |
| OSM India local-authority tagging status | TN row: 12,524 local bodies, ward boundary data "NA" | Wiki | — | — | Wiki | https://wiki.openstreetmap.org/wiki/Key:local_authority:IN |
| **OpenCity: Chennai GCC Ward Map 2022** | GCC wards (200 expected; not verified) | KML | Listed "public domain", credited to an individual contributor | Not confirmed | Updated Jan 2023 | https://data.opencity.in/dataset/gcc-ward-information/resource/chennai-gcc-ward-map---2022 (page returned 403 to me; facts from search index) |
| OpenCity: Chennai GCC Ward Map 2008 / Zones 2022 | Pre-2011 155 wards / zones | KML | 2008 map: CC BY-NC-SA 4.0 (non-commercial) | — | — | same dataset |
| OpenCity: Chennai Area Sabha maps | Per ward, area sabha sub-units | Image/PDF | Not confirmed | — | — | https://data.opencity.in/dataset/chennai-ward-area-sabha-maps |
| OpenCity: Madurai Wards Map 2024 | Madurai Corporation (100 wards) | KML | Listed "public domain" | Not confirmed | 15 May 2024 | https://olddata.opencity.in/dataset/madurai-wards-map/resource/madurai-wards-map-2024 (host did not resolve for me; facts from search index) |
| **DataMeet Municipal_Spatial_Data** | Folders for Chennai and Coimbatore (no Madurai, Trichy, Salem, Tirunelveli) | KML / GeoJSON | **CC BY 4.0** unless stated | Not confirmed | No dates; "scraped from their websites and other sources" | https://github.com/datameet/Municipal_Spatial_Data |
| DataMeet maps (states, districts, assembly & parliamentary constituencies) | All India | Shapefile | CC BY 4.0 unless stated | No | No dates on page | https://github.com/datameet/maps |
| Census-2011 ward polygons (Princeton/NYU, MIT) | Chennai, Madurai, Coimbatore 2011 wards | Shapefile | **Restricted** (institutional login) | No | 2011 | https://geo.nyu.edu/catalog/princeton-3r074z39h · https://geodata.libraries.mit.edu/record/gismit:IN_MADURAI_F7WARD_2011 |
| TNGIS (TNeGA) / Tamil Nilam GI Viewer | State layers ("348 spatial layers" per a TN IT page); GeoServer back end | Web viewer; WMS/WFS not documented publicly | Terms reported as information/internal departmental use, **no commercial use** (from search snippet; not opened) | Not confirmed | Home page shows "Under Progress" | https://tngis.tn.gov.in/ · https://tnega.tn.gov.in/tn-gis |
| TN MAWS datasets on data.gov.in (Trichy landmarks GIS, Trichy education institutions, Tambaram/Sivaganga/Pudukkottai utility GIS) | Single cities | data.gov.in | GODL-India (portal default) | Not confirmed | Old (approx. 2013–2016; not checked) | https://wiki.openstreetmap.org/wiki/Open_Geospatial_Data_from_Government_of_Tamil_Nadu |
| Ward Details of Municipalities within TN (data.gov.in) | Municipalities | CSV | GODL-India | No | Dated 2013 | https://tn.data.gov.in/resource/ward-details-municipalities-within-tamil-nadu |

**Scale of the problem (TN Statistical Handbook 2022-23):** 37 districts (Chennai counted separately in the revenue table, 38 total), 20 corporations outside Chennai + GCC, 138 municipalities, 528 town panchayats, 388 panchayat unions (blocks), 12,525 village panchayats, 79,395 habitations. Later upgrades (Wikipedia now says 25 corporations) are not in this table; LGD is the place to get the current list.

### How to map the hierarchy from LGD
- **Rural:** `village (LGD code)` → "Village to Gram Panchayat mapping" → `village panchayat` → "Development Blocks with covered villages / GPs of a block" → `panchayat union (block)` → `district`. Revenue villages and village panchayats are different units. A village panchayat covers one or more revenue villages and many habitations (79,395 habitations vs 12,525 panchayats). Callers name habitations, which LGD does not list. That is the biggest rural gap.
- **Urban:** `ULB (corporation / municipality / town panchayat, LGD code)` → "Wards of Urban Local Bodies with coverage" → `ward`. GCC also has zones; ward→zone must come from GCC itself. News reports say GCC is moving from 15 to 20 zones (date not confirmed), so build the zone table as versioned data.
- **Cross-walks:** "pincode to village" / "pincode to urban" mappings and "Assembly/Parliament-wise local body mapping" are available in LGD; useful for narrowing, not for ward resolution.
- **Process constraint (I1):** the official download needs a CAPTCHA. A person on the team downloads the TN reports by hand (one-off, then the "only modifications" report monthly). We do not automate it. Using the ramseraph mirror avoids the CAPTCHA, but it has no licence and is unofficial. Use it only to cross-check.

## 2. Services

| Service | Tamil support | Cost | Storage / licence terms that matter | Fit |
|---|---|---|---|---|
| **Own gazetteer + OSM extract (self-hosted)** | Whatever we load: `name:ta` on 26% of places, 8% of amenities | Free (hosting only) | **ODbL**. Geocoding guideline (OSMF board, 24 Aug 2017): if results are not used to build a substantial copy of OSM, "the share-alike obligations of the ODbL are not triggered"; still must credit OpenStreetMap. If we publish the gazetteer *itself* (a substantial extract of OSM), it is a Derivative Database and must be ODbL. Attribution guidelines (2021) require "OpenStreetMap" credit and ODbL notice, visible in app/companion page | **Primary** |
| Nominatim (public OSMF server) | Returns `name:ta` if present | Free | "an absolute maximum of 1 request per second" for the whole app; no autocomplete; must cache; identify User-Agent; bulk discouraged (4 req/min for long-running scripts) | Offline enrichment only, never in the call path. Self-host Nominatim/Photon on the TN extract if a geocoder is needed |
| Overpass API (public) | As OSM | Free | About 10,000 requests/day and 1 GB/day | Building the gazetteer only |
| **Sarvam Saaras v4 keyterms** | ta-IN; modes transcribe / translit / codemix / verbatim / translate | STT ₹29.40/h pay-as-you-go (₹24.60 Growth), no listed keyterm surcharge | Up to **50 keyterms, 64 characters each**, `saaras:v4` only; on realtime WS can be changed mid-call via `config.update`; keyterms "do not guarantee that a term will appear in the transcript"; codemix keeps Latin terms Latin | **Use**, narrowed per turn |
| Google Geocoding / Places (India SKUs) | `ta` is in the supported-languages list; language "has a small influence" on which results come back | Geocoding India: 70,000 free/month, then $1.50/1,000; Places Text Search Pro 35,000 free, then $9.60/1,000; Autocomplete $0.85/1,000 | lat/lng cache **max 30 consecutive days**, then delete; place IDs may be stored indefinitely; "Customer will not use the Google Maps Core Services with or near a non-Google Map"; "will not create content based on Google Maps Content"; attribution "Google Maps" required | **Not for the gazetteer.** We cannot store results in our ward/landmark tables. At most a live lookup whose place ID we keep, shown with attribution |
| Mappls (MapmyIndia) Geocode / Reverse Geocode / Autosuggest | Reverse geocode has a `lang` param; docs show `hi`. Tamil **not confirmed** | Contract-based (AWS Marketplace listing); no public per-call price found | Generic T&C forbid copying/derivative works from "Application Content" ("maps, data") and scraping; API-specific caching terms not found | Possible paid fallback for reverse geocoding GPS to locality; get written terms before storing anything |
| Ola Maps (Krutrim) | `language=ta` documented for Autocomplete, Place Details, Nearby, Reverse Geocoding | Pricing page not read | T&C 2026 PDF not read | Candidate for Tamil reverse geocoding; terms unverified |
| Bhuvan (ISRO/NRSC) APIs | Not stated | Free with token ("expires in a day") | No licence stated on API page; Bhuvan Panchayat terms say no use without written authorisation beyond the listed uses | Village Geocoding / Reverse Geocoding exist. Unclear terms; offline cross-check only |
| Browser Geolocation API | n/a | Free | HTTPS only, explicit user permission; iframes need `Permissions-Policy: geolocation` | **Use** when on web/PWA, with consent |
| WhatsApp Cloud API location message / location request | n/a | Per Meta pricing | Inbound webhook carries `latitude`/`longitude` (name/address only if user chooses); "location request message" prompts the user to share | **Use** on WhatsApp channel |

## 3. Techniques

### 3.1 Gazetteer with Tamil + Tanglish + English aliases
One row per place, not per spelling:
`place_id, kind (district|ulb|ward|village_panchayat|habitation|locality|landmark|street), name_en, name_ta, aliases[] (each with script + source), lgd_code, parent_ids (ward, ulb/gp, block, district), lat, lon, polygon_ref?, generic (bool), source, licence, verified_on`.

- **Seed from:** LGD names (districts, ULBs, VPs, blocks, villages, wards) + OSM `place=*`, named amenities, bus stations, worship, schools, hospitals, with `name`, `name:ta`, `alt_name`, `old_name` + India Post office names (localities, often the name people use) + Census 2011 town/village directory.
- **Generate aliases** for every name: Tamil → Latin (IndicXlit indic→en, top-4 beams) and Latin → Tamil (IndicXlit en→indic, top-4). Add common spoken short forms by hand (Kovai, Nellai, Trichy/Tiruchi, Thoothukudi/Tuticorin, Palayamkottai/Palay). Add suffix forms (Velachery-la, வேளச்சேரில, "Velachery kitta").
- **Never index generic heads alone** ("bus stand", "collector office", "GH", "market", "railway station", "Murugan kovil", "Periyar bus stand" exists in several cities). Mark them `generic=true`: they match only inside an already-known district/ULB.

### 3.2 Transliteration tools
| Tool | What it does | Licence | Use |
|---|---|---|---|
| **IndicXlit (AI4Bharat)** | Neural, both directions (en→indic, indic→en), Tamil included; Tamil en→indic top-1 42.12% on Aksharantar named entities (68–70% on native words). Pip `ai4bharat-transliteration` | MIT (code + models); Aksharantar data CC-BY (manual) / CC0 (mined) | Offline alias generation (top-k beams), and online for unseen spellings |
| indic_transliteration (sanscript) | Rule-based scheme maps (ITRANS etc.) | MIT | Deterministic canonical romanisation for keys |
| Aksharamukha | Script converter incl. Tamil, Tamil Extended; claims lossless between main Indic scripts | **AGPL-3.0**: linking into our network service would trigger source-sharing obligations | Avoid in the server; fine as an offline one-off tool |

Named-entity transliteration is weak (42% top-1). Never trust a single transliteration: always generate several candidates and match keys.

### 3.3 Phonetic / fuzzy matching for Tamil
Build a **Tamil-aware phonetic key** on a normalised Latin form (generic Soundex/Metaphone are English-tuned):
- Collapse Tamil letter classes that STT and Tanglish confuse: ழ/ள/ல → `l` (fixes L39 வேலச்சேரி vs வேளச்சேரி); ண/ன/ந → `n`; ற/ர → `r`; Tamil has no voicing contrast in script, so k/g, c/ch/s, t/d, th/dh, p/b collapse; ட/த → `t`.
- Drop vowel length (aa→a, ee/ii→i, oo/uu→u), collapse doubled consonants (Velachchery → velachery), `zh`→`l`, `v`/`w` → `v`.
- Strip **separable** postpositions/case endings only at word end (`-la`, `-le`, `-ile`, `-kku`, `-oda`, `-kitta`), not inside names (`-pakkam`, `-palayam`, `-nallur` are name parts).
- Score candidates: exact alias (1.0) → key equality (0.9) → normalised Levenshtein / Jaro-Winkler on keys, plus token-set match for multi-word names. Prior literature: Surana & Singh (IJCNLP 2008) match transliterated Indian named entities with an Editex-style phonetic edit distance. Darwish (NEWS 2010) uses Soundex-style letter conflation for transliteration mining. Janarthanam et al. romanise Tamil names into a compressed form before comparing.

### 3.4 Relative phrases
Parse the place span into `{relation, anchor, qualifiers}` with a small deterministic lexicon:
- behind: "back side", "pinnadi", "பின்னாடி", "பின்புறம்"
- near: "kitta", "கிட்ட", "near", "pakkathula", "பக்கத்துல", "அருகில்"
- opposite: "opposite", "ethir", "எதிர்ல", "எதிரே"
- on/at/inside: "la", "le", "ல", "street", "theru", "தெரு", "cross", "main road", "salai", "சாலை"
- ordinals: "3rd street", "மூணாவது தெரு", "5th cross"

The relation never changes the resolved ward unless the anchor lies within ~150 m of a ward boundary (tunable). Then ask one question. The ordinal + street words are kept **as the citizen's text**. They are never "completed" from the gazetteer (fixes L9/L23).

### 3.5 District-first narrowing
1. Explicit district/city words in the utterance (Madurai, Kovai, Nellai...).
2. Channel signal: GPS/WhatsApp pin → district polygon.
3. A city mentioned earlier in the call (sticky across turns; corrections replace only the slot corrected, so L24's lost "Periyar bus stand" can't happen).
4. Otherwise, if the anchor is generic or exists in more than one district, ask: "எந்த ஊர்/மாவட்டம்?" (which town/district?).
Cell-tower/telecom circle only tells us "Tamil Nadu" (the circle also covers Puducherry). Use it to reject out-of-state, never for district.

### 3.6 Disambiguation dialogue (I3)
- Ask for **one** thing at a time, preferring a nearby well-known landmark: "பக்கத்துல ஏதாவது பெரிய இடம் — கோவில், பள்ளி, பஸ் ஸ்டாப்?" (anything big nearby: a temple, school, bus stop?).
- When candidates are few (≤3) and span wards, offer them by name (the existing Velachery/Anna Nagar prompts), built from data, not hand-written.
- Accept "ward 103" / "103-வது வார்டு" directly when the ULB is known, and validate it against the ULB's ward count.
- Read back the citizen's own place words + the resolved ward/local body, and allow "that's wrong" to open a repair question on the place (L25).

### 3.7 GPS
- Web: Geolocation API (HTTPS, permission). WhatsApp: location request message → webhook lat/lon.
- Point-in-polygon against ward polygons where we have them; else nearest gazetteer anchor within the ULB polygon; else ULB/VP from LGD + OSM boundaries.
- GPS says where the caller *is*, not necessarily where the problem is. Confirm: "நீங்க இப்போ இருக்கிற இடம்தானா?" (is it where you are now?).
- Coordinates are personal location data. Store at ward precision, not raw lat/lon, in logs (I4).

### 3.8 Sarvam key terms
- Hard limit: 50 terms × 64 chars, `saaras:v4` only; mid-call update via `config.update` on `/speech-to-text-realtime/ws`.
- Budget per turn: about 10 fixed (seal words "உறுதி", agency names), about 40 dynamic: before district is known, the most-confused district/city names (38 districts + Kovai/Nellai/Trichy short forms will not all fit, so rotate the most-frequent ones). After narrowing, the top localities/landmarks of that ULB/block.
- Include both scripts for Tamil names if Tamil-script keyterms work (docs only show Latin examples; **must be tested**). Use `mode="codemix"` so Latin keyterms survive.
- Pin `language_code="ta-IN"`. Code rejects transcripts in other scripts (L43).

### 3.9 Confidence and abstaining
Decision rule per turn, all in deterministic code:
- **Commit** ward when: top score ≥ τ_hi (start 0.90), margin to the next candidate in a *different ward* ≥ δ (start 0.15), and district/ULB consistent.
- **Ask** when candidates span wards/ULBs, or τ_lo ≤ score < τ_hi.
- **Abstain at a higher level** after 2 failed clarifications: commit ULB / block + office with `ward=unknown`, and say so in the petition. A wrong ward is worse than no ward.
- Tune τ on the test set to keep **wrong-commit ≤ 1%**, accepting a higher ask rate.

## 4. Recommended pipeline (audio → ward → office)

1. **STT:** Saaras v4, `ta-IN`, `codemix`, keyterms from step 9 of the previous turn. Reject non-Tamil/Latin script output.
2. **Place span extraction:** the LLM extracts `place_text` as a verbatim substring of the transcript (verified by code). Store it unchanged as `citizen_place_text`. It is never overwritten by the gazetteer.
3. **Parse:** relation lexicon → `{relation, anchor, street_words, ordinal, ward_number?, district_words}`.
4. **Normalise:** script detect → generate Latin + Tamil forms (IndicXlit top-k + rule-based) → Tamil-aware phonetic key.
5. **Narrow:** district/ULB from explicit words, prior turns, or GPS. Out-of-state → helpline fallback.
6. **Retrieve:** gazetteer lookup within the narrowed area: exact alias → key → fuzzy. Generic anchors only inside a known ULB/district.
7. **Resolve admin unit:** anchor lat/lon → ward polygon (point-in-polygon) where we have polygons; else the curated ward of the landmark; rural: habitation/village → village panchayat → block → district via LGD codes.
8. **Decide** (3.9): commit / ask one landmark question / abstain to ULB/block.
9. **Update keyterms** for the next turn from the narrowed candidate set.
10. **Route office:** deterministic table `(local body type, LGD code, issue category) → office` (e.g. GCC zone office; corporation/municipality/town panchayat; village panchayat → panchayat union BDO; water: CMWSSB only inside its Chennai area, elsewhere the local body or TWAD; electricity distribution section, which does not follow ward lines and needs its own mapping).
11. **Address:** `citizen_place_text` + resolved `ward/ULB/district` names. A street goes in only if the caller said it. Gazetteer street names may be *offered* ("Vth Avenue-ஆ?") and are added only after a yes.
12. **Read-back + seal** (existing HITL), with a repair path for "wrong place".

## 5. Data we must build ourselves
1. **TN gazetteer** (schema 3.1) merging LGD + OSM + India Post + Census, with generated and hand-checked aliases. Ship OSM-derived parts as ODbL if we ever publish the table.
2. **Ward polygons** for the corporations OSM lacks: Madurai (OpenCity 2024 KML, "public domain", verify), Salem, Tirunelveli, Erode, Tiruppur, Vellore, Thoothukudi, Thanjavur, Dindigul and the newer corporations. Also check Chennai/Coimbatore/Trichy OSM wards against current GCC/corporation maps. Municipalities and town panchayats (138 + 528) have almost no public ward polygons. For them, resolve to ULB and ask for ward number or landmark.
3. **Habitation → village panchayat table** for rural callers (79,395 habitations; LGD does not list habitations).
4. **Generic-landmark list** per ULB (each city's "bus stand", "collector office", "GH", "periyar/anna/central bus stand"), marked generic, with the real landmark per city.
5. **GCC ward → zone table** (versioned; zone restructuring is reported).
6. **Office directory** per local body and department, with source URL and review date (extend `data/civic/tn_public_catalog.json`).
7. **Electricity section ↔ area mapping** (TNPDCL sections don't follow wards). OpenCity lists "Chennai TNEB boundaries" (not opened).
8. **Evaluation set** (§6), synthetic and public-landmark only (I4).

## 6. Evaluation plan
**Metrics (per utterance and per call):**
- local body accuracy (LGD code match), ward accuracy, office accuracy, district accuracy
- **wrong-commit rate** (committed ward ≠ gold) — the key safety metric, target ≤ 1%
- abstain / ask rate, and clarification turns per call (target ≤ 1 median)
- **invented-street rate** (street in address that is not in the transcript) — must be 0
- cross-script consistency: Tamil, Latin and mixed versions of the same utterance resolve identically (C23/L39)
- STT-robustness: accuracy on Saaras transcripts vs on the clean text (shows how much loss is STT)

**Test set (start ~400 utterances, grow from HITL correction deltas):**
- every district at least 5 utterances; all 21+ corporations; a sample of municipalities, town panchayats, village panchayats
- each utterance in three renderings: Tamil script, Tanglish Latin, English; plus STT-variant spellings (ழ/ள/ல, ண/ன, doubled consonants)
- generic anchors in several cities ("bus stand" in Madurai, Coimbatore, Salem, Chennai) — gold = district-specific
- multi-ward localities (Velachery, Anna Nagar, Gandhipuram), and landmarks within 150 m of a ward boundary
- same-named villages in different districts, gold = ask
- relative phrases (back side, kitta, opposite, ordinal streets) — gold includes "no added street"
- spoken ward numbers, pincodes, corrections mid-call, out-of-state places
- recorded audio by the team via TTS or volunteers reading public landmark scripts (no real citizen transcripts)
- gold labels as LGD codes + ward number + office id, with the source used to label

Run as a pytest suite on text (fast) plus a smaller audio set through Saaras (weekly). Baseline = current `state_packs/tn.json` matcher.

## 7. What we couldn't confirm
- Whether LGD's TN ULB-ward reports carry Tamil names and how complete TN ward lists are. The download is behind a CAPTCHA, so I did not open it.
- Whether a current LGD API exists. data.gov.in says no API, and the NIC web-service doc found is from 2019.
- Whether Sarvam keyterms accept **Tamil script** terms, and how much they help Tamil place names. Docs show Latin examples only.
- Licence and exact contents of OpenCity's Chennai 2022 and Madurai 2024 ward KMLs. Both pages blocked me; facts are from the search index. "Public domain" claimed by a contributor needs checking against the source maps.
- Vintage and source of the OSM Chennai/Coimbatore/Trichy ward relations (most lack `source`). The Trichy attribution is inferred from centroids.
- TNGIS layer list, WMS/WFS access and its exact terms; the home page is a placeholder.
- Mappls Tamil support, caching terms and prices; Ola Maps prices and terms; Bhuvan API licence.
- Whether the India Post directory still has latitude/longitude columns.
- Current number of corporations (handbook: 21 incl. GCC for 2022-23; Wikipedia: 25) and any 2025–26 ward delimitations.
- File sizes of LGD TN reports and DCHB PDFs.

## Sources (all checked 29 Nov 2026)
- LGD download directory: https://lgdirectory.gov.in/downloadDirectory.do
- LGD on data.gov.in: https://www.data.gov.in/resource/local-government-directory-lgd-local-bodies · AIKosh: https://aikosh.indiaai.gov.in/home/datasets/details/local_government_directory_lgd_local_bodies.html
- LGD unofficial mirror: https://ramseraph.github.io/opendata/lgd/
- TN Statistical Handbook 2022-23, Local Bodies: https://www.des.tn.gov.in/sites/default/files/2025-07/33%20LOCAL%20BODIES_0.pdf
- Census 2011 DCHB example: https://new.census.gov.in/nada/index.php/catalog/1139/download/3570/DH_2011_3325_PART_B_DCHB_RAMANATHAPURAM.pdf · NADA: https://censusindia.gov.in/nada/index.php/catalog/11356
- TNRD census PDFs: https://www.tnrd.tn.gov.in/databases/census_of_india_2011TN/pdf/15Thanjavur.pdf
- India Post pincode directory: https://data.gov.in/resource/all-india-pincode-directory-till-last-month · https://aikosh.indiaai.gov.in/home/datasets/details/all_india_pincode_directory_till_last_month_1.html
- Pincode boundary GeoJSON: https://aikosh.indiaai.gov.in/home/datasets/details/all_india_pincode_boundary_geo_json.html
- GODL-India: https://data.gov.in/government-open-data-license-india · https://wiki.openstreetmap.org/wiki/Government_Open_Data_License_-_India
- Geofabrik southern-zone: https://download.geofabrik.de/asia/india/southern-zone.html
- Overpass API (counts run 29 Nov 2026): https://overpass-api.de/api/interpreter · usage: https://dev.overpass-api.de/overpass-doc/en/preface/commons.html
- Nominatim usage policy: https://operations.osmfoundation.org/policies/nominatim/
- OSMF Geocoding guideline: https://osmfoundation.org/wiki/Licence/Community_Guidelines/Geocoding_-_Guideline
- OSMF Attribution guidelines: https://osmfoundation.org/wiki/Licence/Attribution_Guidelines
- OSM Produced Work / Substantial guidelines: https://wiki.openstreetmap.org/wiki/Open_Data_License/Produced_Work_-_Guideline · https://osmfoundation.org/wiki/Community_Guidelines/Substantial_-_Guideline
- OSM India local authority tagging: https://wiki.openstreetmap.org/wiki/Key:local_authority:IN
- OSM TN govt open data list: https://wiki.openstreetmap.org/wiki/Open_Geospatial_Data_from_Government_of_Tamil_Nadu
- OpenCity Chennai ward map 2022: https://data.opencity.in/dataset/gcc-ward-information/resource/chennai-gcc-ward-map---2022
- OpenCity Madurai wards 2024: https://olddata.opencity.in/dataset/madurai-wards-map/resource/madurai-wards-map-2024
- DataMeet municipal data: https://github.com/datameet/Municipal_Spatial_Data · maps: https://github.com/datameet/maps
- Restricted 2011 ward layers: https://geo.nyu.edu/catalog/princeton-3r074z39h · https://geodata.libraries.mit.edu/record/gismit:IN_MADURAI_F7WARD_2011
- TNGIS: https://tngis.tn.gov.in/ · https://tnega.tn.gov.in/tn-gis
- Sarvam keyterms: https://docs.sarvam.ai/api/api-guides-tutorials/speech-to-text/how-to/keyterms.md · Saaras: https://docs.sarvam.ai/api/api-guides-tutorials/models/saaras.md · pricing: https://docs.sarvam.ai/api/getting-started/pricing.md
- Google Geocoding policies: https://developers.google.com/maps/documentation/geocoding/policies · languages: https://developers.google.com/maps/faq#languagesupport · India pricing: https://developers.google.com/maps/billing-and-pricing/india · ToS: https://cloud.google.com/maps-platform/terms
- Mappls: https://about.mappls.com/api/ · T&C: https://about.mappls.com/about/terms-conditions · reverse geocode doc: https://developer.mappls.com/documentation/sdk/rest-apis/mappls-maps-reverse-geocoding-rest-api-example/Readme
- Ola Maps multilingual: https://maps.olakrutrim.com/docs/multilingual-support
- Bhuvan API: https://bhuvan-app1.nrsc.gov.in/api · Bhuvan Panchayat terms: https://bhuvanpanchayat.nrsc.gov.in
- MDN Geolocation API: https://developer.mozilla.org/en-US/docs/Web/API/Geolocation_API
- WhatsApp location webhook: https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/location/ · location request: https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/location-request-messages/
- IndicXlit: https://github.com/AI4Bharat/IndicXlit · Aksharantar paper: https://aclanthology.org/2023.findings-emnlp.4 (arXiv 2205.03018)
- indic_transliteration: https://github.com/indic-transliteration/indic_transliteration_py
- Aksharamukha: https://github.com/virtualvinodh/aksharamukha/
- Surana & Singh, IJCNLP 2008: https://aclanthology.org/www.mt-archive.info/IJCNLP-2008-Surana.pdf · Darwish, NEWS 2010: https://aclanthology.org/www.mt-archive.info/NEWS-2010-Darwish.pdf · Janarthanam et al.: https://typeset.io/pdf/named-entity-transliteration-for-cross-language-information-ac2fvxnt78.pdf
- TN Delimitation Commission Act 2017: https://www.indiacode.nic.in/bitstream/123456789/19370/1/tamil_nadu_delimitation_commission_act.pdf
