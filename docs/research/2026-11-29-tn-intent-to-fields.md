# TN grievance intent → department → channel → fields

Research date: **2026-11-29**. Read-only. Nothing was logged into or submitted. No OTP was requested and no CAPTCHA was solved. Every claim carries a source tag `[Sn]` (see **Sources**). Tags marked `repo:` refer to earlier project inspections that were **not re-verified** today. `UNCONFIRMED` means no primary source was found for it.

Companion machine-readable draft: [`2026-11-29-tn-intent-routing-draft.json`](2026-11-29-tn-intent-routing-draft.json).

## Headline findings

1. **We now have the GCC complaint taxonomy.** The public GCC legacy ERP form lists every complaint type and sub-type as one option list (about 200 sub-types in 17 groups, plus 3 "Mega Streets" project groups) [S1]. That covers 13 of our 17 intents within Chennai. Water supply and sewerage are not in it, because CMWSSB handles them. Electricity distribution faults are not in it either, because TNPDCL handles them. The new PGRS wizard (`gccservices.in`) timed out three times today, so we have **not confirmed** that its `specificComplaintType` codes match the ERP labels. Use the ERP labels as the intended taxonomy until a live PGRS read confirms them.
2. **Coimbatore (CCMC) has a public form with a full category list** [S2]. It needs mobile, name and address, then locality, ward, zone, door number and address, then category, an English description (Tamil is optional), and up to 4 attachments (pdf/png/jpeg/jpg, under 2 MB each). The form also has a mobile OTP and an image CAPTCHA. WhatsApp 8190000200 and email take free text with "grievance details, area details, name, email" [S2][S3].
3. **The TNPCB OLGPRS form is fully readable** [S4]. Its fields are name, mobile, address, zip code and OTP, then complaint type, district, taluk and village, then the complaint text plus 2 optional PDF/Doc files. The complaint types are `WATER POLLUTION, AIR POLLUTION, BIOMEDICAL WASTE, HAZARDOUS WASTE, MUNICIPAL SOLID WASTE, OTHER WASTE, AIR & WATER POLLUTION, NOISE POLLUTION, OTHERS`.
4. **PUNAL (1916) is the water channel outside Chennai.** It covers TWAD's combined water schemes plus 24 corporations, 144 municipalities, 480 town panchayats and 12,525 village panchayats. Channels are web (mobile OTP), app, IVR 1916 and WhatsApp bot 9499991916 [S5].
5. **The state publishes only a count of Minnagam (TNPDCL) complaint types, not the list.** Minnagam handles "37 distinct types of complaints" on 94987 94987 [S6]. The WhatsApp bot asks for the mobile number or service connection number [S7].
6. **The CM Helpline web form is behind login (mobile + OTP).** The FAQ says to pick a department, or "Other Petitions" if unsure. Petitions can be in Tamil or English, with attachments up to **20 MB total** [S8]. The two official pages give different email addresses: `cmcell@tn.gov.in` [S8] and `cmhelpline@tn.gov.in` [S9].
7. **No channel publishes a citizen-filing API or a structured email format.** CCMC's free-text WhatsApp/email guidance is the only published template [S2]. CPGRAMS says email grievances are "not attended" (this is from a search snippet of pgportal, and the FAQ itself does not cover email filing). CPGRAMS sends state matters on to the state government [S10].
8. **Two portals block automated reads, and we did not try to get past either.** TNPDS sits behind a Radware bot-manager redirect [S11], and the CMWSSB GMS page is an app shell [S12].

---

## 1. Matrix: intent × area type → department → channels

Area types used below:
- **GCC**: Greater Chennai Corporation
- **CORP**: other corporations, with CCMC as the verified example
- **MUN**: municipality
- **TP**: town panchayat
- **VP**: village panchayat

"1100" means the CM Helpline (phone, web after login, app, email) [S8][S9]. It accepts every area type and is the fallback whenever a local channel is unknown.

| Intent | P0? | GCC | CORP (e.g. CCMC) | MUN | TP | VP |
|---|---|---|---|---|---|---|
| Streetlight out | no | GCC Electrical → PGRS / 1913 / WA 9445061913 · `Street Light › Non burning of Street lights` [S1] | Corp electrical/engineering → CCMC portal `Street Light Related` / WA 8190000200 [S2] | Municipal Engineer [S13] → 1100 | Executive Officer (UNCONFIRMED) → 1100 | Panchayat / BDO (UNCONFIRMED) → 1100, district petition [S14] |
| Live wire / fallen pole / sparking | **yes** | **TNPDCL Minnagam 94987 94987** (call/WA) [S6][S7] + 112 if injury. If it is a streetlight pole, also GCC `Street Light › Electric shock due to street light` / `Damage to the Electric pole`. During floods, GCC `Flood › EB wire cut/Spark seen` [S1] | TNPDCL Minnagam | TNPDCL Minnagam | TNPDCL Minnagam | TNPDCL Minnagam |
| Electricity outage / low voltage / meter / bill | no | TNPDCL: Minnagam call/WA; CCMS web (mobile + CAPTCHA + OTP gate) [repo:ccms]; escalate to CGRF [S15] | same | same | same | same |
| Garbage not collected / overflowing bin | no | GCC SWM → `Garbage › Removal of Garbage / Overflowing of Garbage Bin / Absenteeism of Door to door garbage Collector` [S1] | CCMC `Garbage` / `Solid Waste Management` [S2] | Sanitary Inspector [S13] → 1100 | 1100 | 1100 |
| Drainage / sewage overflow | no | **Sewer: CMWSSB** 1916 / 044-45674567 / WA 8144930308 / GMS web [S12]. **Storm drain: GCC** `Water Stagnation › Repairs to Storm Water Drain / Obstruction of Water Flow`; `Public Health › Illegal Draining of Sewage to SWD` [S1] | CCMC `UGD connection and Maintenance`, `Drain` [S2] | Municipal Engineer (house connection) / Sanitary Inspector (drainage) [S13] → 1100 | 1100 | 1100 |
| Drinking water: none / low pressure / contaminated | no (contamination outbreak → health escalation) | **CMWSSB** (as above) [S12] | CCMC `Drinking water supply / Drinking water contamination / Water Supply Leakage Repairs` [S2] **or** PUNAL 1916 [S5] | **PUNAL** 1916 / WA 9499991916 / web [S5] | PUNAL | PUNAL (TWAD CWSS or VP) |
| Road damage / pothole | no | GCC roads → `Road and Footpath › Pot hole fill up / Repairs to the damaged surface` [S1]; **State Highway** → Namma Saalai app (SH only) [S16]; **National Highway** → NHAI 1033 / Rajmargyatra [S17] | CCMC `Maintenance/Repairs Of Roads`; SH / NH as for GCC | Municipal Engineer [S13]; SH / NH as for GCC | 1100; SH / NH | Panchayat / BDO via 1100; SH / NH |
| Stray dogs / cattle | no (dog bite → health) | GCC `Public Health › Street Dogs / Stray Cattle / Stray Pigs / Death of Stray Animals` [S1] | CCMC `Stray Dog Nuisance` / `Animal nuisance` [S2] | 1100 | 1100 | 1100 |
| Mosquito / dengue / public health | no | GCC `Public Health › Mosquito Menace / Public Health / Dengue / Malaria / Gastro Enteritis` [S1] | CCMC `Mosquito minace` (sic), `Health Department - Others` [S2] | Sanitary Inspector [S13] → 1100 | 1100 | 1100 (PHC / health dept: UNCONFIRMED) |
| Ration shop (PDS) | no | **TNPDS** (Civil Supplies): web complaint behind OTP [repo:tnpds], 1967 / 1800-425-5901 [S18], DSO / district grievance officer [S19], 1100 | same | same | same | same |
| Encroachment | no | GCC `General › Encroachment on the Public Property`; `Road and Footpath › Removal of Shops in the Footpath` [S1]; NH → Rajmargyatra "unauthorized occupation" [S17] | CCMC `Encroachment` [S2] | 1100 | 1100 | Revenue (Tahsildar) / BDO via district petition or 1100 (UNCONFIRMED) |
| Fallen / dangerous tree | yes if on a road or wire | GCC `Park and Playground › Removal of Fallen Trees / Tree Pruning / Obstruction of Trees` [S1]; on a line → Minnagam | CCMC `Park Maintenance` / `Engineering Works - Others` (closest match) [S2] | 1100 | 1100 | 1100; storm → 1077 [S20] |
| Illegal construction | no | GCC `Building Plan Permission › Unauthorized / Illegal Construction / Violation of DCR/Building By laws` [S1]; CMDA (channel UNCONFIRMED) | CCMC `Unauthorised Construction` [S2] | Town Planning Officer [S13] → 1100 | 1100 (DTCP UNCONFIRMED) | 1100 |
| Bus service | no | **MTC**: 149 (TN transport toll-free) and WA 94450 33364 (both from press, UNCONFIRMED officially) [S21] | **TNSTC** regional: `commercial@tnstc.org` (the page labels it "suggestions") [S22]; 149 | TNSTC | TNSTC | TNSTC |
| Pollution / burning garbage | no (industrial gas or fire → 112) | **TNPCB** OLGPRS / complaint@tnpcb.gov.in / 1800-425-6750 [S4][S23]; GCC `Garbage › Burning of Garbage`, `Air Quality › Air Quality` [S1] | TNPCB; CCMC `Solid Waste Management` | TNPCB; 1100 | TNPCB; 1100 | TNPCB; 1100 |
| Public toilet | no | GCC `Public Toilet › Toilets not in use/ closed / Cleanliness/ water supply in toilets / …`; `Public Health › Public toilet blockage` [S1] | CCMC `Toilet Maintenance / Toilet - Sanitation / Pay and Use Toilet` [S2] | 1100 | 1100 | 1100 |
| Water logging / flooding | **yes** if water is entering a home, a person is trapped, or a wire is in water | GCC `Water Stagnation › Stagnation of Water`; `Flood › Water entering Home/Shop / Trap at home/ any place / EB wire cut/Spark seen / Elderly Medicine / Food/Basic amenities demand / Pregnant women issues` [S1]; state EOC 1070 [S20] | CCMC `Flood Management` [S2]; district EOC 1077 [S20] | 1077 / 1100 | 1077 / 1100 | 1077 / 1100 |

Routing notes:
- In Chennai, water and sewer go to CMWSSB, not GCC. The GCC taxonomy has no water-supply or sewer-line type [S1]. Outside Chennai, PUNAL is the single drinking-water intake and passes complaints on to the local body or TWAD [S5]. Whether PUNAL also takes sewage complaints is UNCONFIRMED.
- Roads have three owners. GCC streets go to PGRS. A state highway goes to Namma Saalai, and the app itself refuses non-SH locations [S16]. A national highway goes to NHAI. This needs a GIS road-class lookup (see Gaps).
- A streetlight that is simply out goes to the local body. A sparking or fallen distribution line goes to TNPDCL. GCC also has streetlight-pole safety sub-types [S1], so a P0 electrical case should file to **both** Minnagam (which cuts supply) and GCC.

---

## 2. Per-channel field contracts

Legend:
- **Req**: Y = marked mandatory, N = marked optional, ? = no marker or not verified.
- **PII**: Y = personal identifier. Use it for the case only, never commit it to the repo, and purge it after dispatch.
- **Kind**: text / tel / email / choice / dyn (server-loaded choice) / file / geo / verify (portal-handled OTP or CAPTCHA, which the agent never touches).

### 2.1 `gcc_pgrs`: gccservices.in/pgr/registercomplaints (repo contract 2026-11-28; categories from S1)

| Step | Field | Req | Kind | Options / limits | PII |
|---|---|---|---|---|---|
| 1 | share_mobile | ? | choice | Yes / No | N |
| 1 | mobile | ? (if sharing) | tel | 10 digits | **Y** |
| 1 | mobile_otp | ? | verify | 5 boxes; citizen enters it on the portal | Y (never store) |
| 1 | share_email / email | ? | choice / email | | **Y** |
| 1 | name | ? | text | | **Y** |
| 1 | gender | Y | choice | Male / Female / Transgender | Y (sensitive) |
| 2 | location_search | ? | text | at least 5 chars (Google Places) | N |
| 2 | street | ? | dyn | street master | N |
| 2 | landmark | ? | text | | N |
| 2 | latitude / longitude | ? | geo | derived | N for an incident site; **Y** if it is the citizen's home |
| 3 | category | ? | dyn | ERP list [S1]: Street Light, Park and Playground, Public Toilet, Building Plan Permission, Tax and Licence, Voter ID, Garbage, General, Public Health, Road and Footpath, Water Stagnation, Air Quality, Storm Water Drains, Flood, Mega Streets × 3 | N |
| 3 | subcategory | ? | dyn | see §2.2 | N |
| 3 | description | ? | text | max 400 chars | N (screen it for third-party names) |
| 3 | photo | ? | file | image/*, under 1 MB | N (faces or plates → Y) |
| 4 | review + OTP | – | verify | | – |

Other GCC channels: phone 1913, and WhatsApp 9445061913 [repo:gcc-whatsapp]. WhatsApp fields are UNCONFIRMED.

### 2.2 `gcc_erp_legacy`: erp.chennaicorporation.gov.in/pgr/citizen/BeforeReg.do [S1, read 2026-11-29]

Marked mandatory: **Mobile Number, Name, Street Address, Area, Locality, Street, Complaint Types, Complaint Title, Assessment Number, Details of Complaint, Anonymous registration**. Not marked: Initials, Last Name, Gender, Pin Code, Phone, Email, OTP, Specific Location, Social Media Link, Photo/Video.

The form marks "Assessment Number" (the property-tax ID) as mandatory for every category, but that may be only a visible marker. **Do not ask for it unless the category is Tax and Licence.** It is a personal identifier.

Sub-types per intent (verbatim, abbreviated):
- **Street Light**: Burning of street light in daytime · Damage to the Electric pole · Electric shock due to street light · Inadequate light … dark spots · New Street lights · Non burning of Street lights · Overhead cable wires running in a haphazard manner · Shifting of Street light pole
- **Garbage**: Absenteeism of Door to door garbage Collector · Absenteeism of Sweepers · Broken Bin · Burning of Garbage · Burning of Garbage at Dumping Ground · Cleaning of Water Table · Garbage Lorry without Net · Improper Sweeping · Nuisance by Garbage Tractor/Truck · Overflowing of Garbage Bin · Provison of Garbage Bin · Removal of Debris · Removal of Garbage · Shifting of Garbage Bin · Spilling of Garbage from Lorry
- **Road and Footpath**: Cleanliness in footpath · Electrical wires/obstruction on footpath · Formation of New Road · Illegal Parking on foot path · Milling/Scraping … · Pot hole fill up / Repairs to the damaged surface · Public defecation/urination · Relaying of Road · Removal of Shops in the Footpath · Repairs to existing Footpath · Request to provide Footpath · Unsafe dark spots/ corners · Women related safety issues
- **Water Stagnation**: Covering Manholes of Storm Water Drain · Desilting of Canal · Desilting of Drain · Disposal of Removed Silt on the Road · New Drain Construction · Obstruction of Water Flow · Repairs to Storm Water Drain · Stagnation of Water
- **Public Health** (relevant ones): Mosquito Menace · Public Health / Dengue / Malaria / Gastro Enteritis · Street Dogs · Stray Cattle · Stray Pigs · Death of Stray Animals · Illegal Draining of Sewage to SWD / Open Site · Open Defecation · Public toilet blockage · Public toilet cleaning · No water supply in public toilet · No electricity in public toilet · Biomedical waste … · Complaints Regarding Plastics · Flies Menace from Dumping Ground · Transfer Station Smell · plus food, hospital, slaughter and scheme items
- **Public Toilet**: Availability or cleanliness of dustbins · Broken sinks, toilets or urinals and doors · Cleanliness/ water supply in toilets · …Shopping Complex · …Theatre · Free Usage · Complaints regarding Public Toilets · Illegal activities in toilet · Inadequate lighting · Request for new toilet · Safety in public toilets · Toilets not in use/ closed
- **Park and Playground** (trees): Obstruction of Trees · Removal of Fallen Trees · Tree Pruning · Unauthorized Tree Cutting (plus 12 park items)
- **Building Plan Permission**: Building Plan Permission · Building Plan Sanction · Unauthorized / Illegal Construction · Violation of DCR/Building By laws
- **General**: Encroachment on the Public Property · Unauthorized Advertisement Boards · Parking Issue · Poor Quality of Work · Slow Progress of Work · Bridges / Flyovers / Subways · Burial Ground · Relief Center Requirement · Food Requirement · …
- **Flood**: EB wire cut/Spark seen · Elderly Medicine · Food/Basic amenities demand · Pregnant women issues · Trap at home/ any place · Water entering Home/Shop
- **Air Quality**: Air Quality. **Storm Water Drains**: Insufficient Barricading.
- **Frequently filed**: Removal of Garbage · Absenteeism of Door to door garbage Collector · Street Dogs · Stagnation of Water · Non burning of Street lights

The Area dropdown has about 290 locality names, with duplicates and misspellings (e.g. "ADAYAR"/"ADYAR", "NEELANGARAI"/"NEELANKARAI") [S1]. The resolver has to fuzzy-match spoken localities to these names.

### 2.3 `ccmc_grievance`: grievance.smartccmc.com/Public/Newgrievance.aspx [S2, read 2026-11-29]

| Field | Req | Kind | Options / limits | PII |
|---|---|---|---|---|
| Mobile No | Y | tel | auto-fills returning user | **Y** |
| Name | Y | text | | **Y** |
| E-Mail | N | email | | **Y** |
| OTP | ? | verify | sent to mobile | never store |
| Communication Address | Y | text | | **Y** |
| Locality Name | Y | dyn + text | | N |
| Ward | Y | dyn | not listed | N |
| Zone | Y | dyn | not listed | N |
| Door No | Y | text | | **Y** if it is the complainant's home; N for an incident site |
| Address | Y | text | | as above |
| Assessment No | N | text | | **Y** |
| Complaint Category | Y | dyn | about 95 options; relevant ones: Street Light Related · Drinking water contamination · Drinking water supply · Water Supply Leakage Repairs · Borewell and Well Water Supply · UGD connection and Maintenance · Drain · Garbage · Solid Waste Management · Maintenance/Repairs Of Roads · Foot Path · Speed Breaker · Encroachment · Unauthorised Construction · Hoarding Removal · Mosquito minace · Stray Dog Nuisance · Animal nuisance · Toilet Maintenance · Toilet - Sanitation · Pay and Use Toilet · Flood Management · Desiliting of Drain/Canal · Storm Water Drain Construction · Park Maintenance · Buliding Debris · Basic Amenities · Petitions | N |
| Description (Tamil) | N | text | no limit shown | N |
| Description (English) | **Y** | text | no limit shown | N |
| Attachment I–IV | N | file | pdf/png/jpeg/jpg, under 2 MB each | N |
| CAPTCHA | Y | verify | image | the citizen solves it, never the agent |

Free-text alternative: WhatsApp 8190000200 or `commr.coimbatore@tn.gov.in`, with "grievance details, area details, name, email id", optional photo [S2][S3].

### 2.4 `tnpcb_olgprs`: tnpcb.gov.in/olgprs/ [S4, read 2026-11-29]

| Step | Field | Req | Kind | Options / limits | PII |
|---|---|---|---|---|---|
| 2 | Latitude / Longitude | N | geo | | N (incident site) |
| 2 | Name | Y | text | | **Y** |
| 2 | Mobile | Y | tel | | **Y** |
| 2 | Email | N | email | | **Y** |
| 2 | Address | Y | text | | **Y** |
| 2 | Zip Code | Y | text | | Y (quasi) |
| 3 | OTP | Y | verify | | never store |
| 4 | Type of Complaint | Y | choice | WATER POLLUTION · AIR POLLUTION · BIOMEDICAL WASTE · HAZARDOUS WASTE · MUNICIPAL SOLID WASTE · OTHER WASTE · AIR & WATER POLLUTION · NOISE POLLUTION · OTHERS | N |
| 4 | District | Y | choice | 38 districts (+ "TEST DISTRICT") | N |
| 4 | Taluk | Y | dyn | | N |
| 4 | Village | Y | dyn | | N |
| 4 | Type in Tamil | (checkbox) | choice | | N |
| 4 | Enter Complaint | Y | text | no limit shown | N |
| 4 | File1, File2 | N | file | PDF/Doc; no size stated; file name must not contain "." or spaces | N |

No CAPTCHA was seen. Status lookup uses complaint number + mobile. Other channels: `complaint@tnpcb.gov.in`, 1800-425-6750 (10:00–17:45 on working days) [S23].

### 2.5 `cm_helpline_1100`: cmhelpline.tnega.org [S8][S9]

| Field | Req | Kind | Notes | PII |
|---|---|---|---|---|
| Mobile (login) | Y | tel | or email + password | **Y** |
| OTP | Y | verify | resend after 60 s | never store |
| Department | Y? | dyn | "Other Petitions" if unsure [S8] | N |
| Description | Y? | text | Tamil or English | N |
| Attachments | N | file | docs/photos/videos, up to 20 MB **total** [S8] | N |
| District → civic body → zone/taluk → department → sub-category → subject | ? | dyn | repo:TN_CIVIC_PORTALS (2026-11-26), not re-verified; post-login | N |

Channels: phone 1100 (7 AM–10 PM), web, Android/iOS app, email (address conflict between [S8] and [S9]), post, visit, social media. The FAQ lists civic issues as accepted: "broken streetlights, open manholes, and waterlogging". Phone, email and post filings **cannot be tracked on the portal**; you call 1100 with the grievance ID instead [S8]. No category list is public.

### 2.6 `cmwssb_gms`: cms-cmwssb.tn.gov.in (repo:2026-11-26 Angular extraction; app shell today [S12])

| Field | Req | Kind | Options / limits | PII |
|---|---|---|---|---|
| complaintType | ? | choice | Public Complaint / Consumer Complaint | N |
| complMobNo | ? | tel | + CAPTCHA + OTP | **Y** |
| complName | ? | text | | **Y** |
| complDoorNo | ? | text | | **Y** (home) |
| complAreaName / depoStationCode / localityDtlsCode / streetDtlsCode | ? | dyn | area → depot → locality → street | N |
| ccId / cscId | ? | dyn | category / sub-category: **list not public** | N |
| probDurationDays | ? | number | "since how many days" | N |
| complRemarks | ? | text | **max 200 chars** | N |
| complFile | ? | file | under 5 MB | N |
| CMC / consumer number | ? (consumer path) | text | | **Y** |

Official complaint groups are O&M of water supply and sewerage disposal, tax and charges, and other general grievances [S12]. Other channels: 1916, 044-45674567, 14420 (unsafe sewer or septic cleaning), WhatsApp 8144930308, the "CHENNAI KUDINEER" app, and area open-house meetings on the 2nd Saturday [S12].

### 2.7 `twad_punal`: punal.tn.gov.in [S5]

Login is mobile + OTP, then a description of the issue [S5]. The repo (2026-11-26, not re-verified) gives the field order as district → local body type → block/ward → street/habitation → category → description + photo. Category list UNCONFIRMED. Other channels: 1916 IVR (24/7), WhatsApp bot 9499991916, app.

### 2.8 `tnpdcl_minnagam`: phone/WhatsApp 94987 94987 [S6][S7]

| Slot | Req | Notes | PII |
|---|---|---|---|
| Mobile or service connection (SC) number | Y (one of them) [S7] | The SC number is 10–12 digits incl. region / section / distribution codes (press, UNCONFIRMED) | **Y** |
| District, locality | Y (press) | | N |
| Problem | Y | one of 37 types; list not public [S6] | N |
| Photo | N | WhatsApp accepts photos (press, Oct 2026) | N |

CCMS web needs mobile + CAPTCHA + OTP before any complaint field [repo:ccms]. 1912 is reported merged into Minnagam (press, UNCONFIRMED officially). Escalation: section office → CGRF [S15] → Electricity Ombudsman.

### 2.9 `tnpds`: tnpds.gov.in

Complaint form after OTP: `name, mobileNumber, email, classification, problemDescription (1000 chars)`. The feedback form has no OTP (repo:2026-11-26). Today the site redirects automated clients to a Radware bot check [S11], and we did not attempt to get past it. Helpline 1967 / 1800-425-5901 [S18]. Complaints about wilful lapses by a shop go to the District Grievance Redressal Officer, and every complaint gets a unique number and date [S19]. **The ration (smart) card number is PII.** We need the shop (FPS) code or shop name and village, but not the card number unless the issue is card-specific. The classification options are UNCONFIRMED.

### 2.10 Other channels (light contracts)

| Channel | Required data | Source |
|---|---|---|
| `namma_saalai` app (TN Highways) | photo + precise location (checked against State Highway geometry); app stores name, email, phone | [S16] |
| `nhai_1033` / Rajmargyatra | geo-tagged photo/video; categories include potholes & maintenance, unauthorized occupation, safety hazards; app login | [S17] |
| `cpgrams` pgportal | registration; choose a ministry or state department; name, contact, description; attachments. Excludes sub-judice, personal/family disputes and RTI. State matters are sent to the state | [S10] |
| `district_gdp` | gdp.tn.gov.in/online, mobile number mandatory; site refused connection today | [S14] |
| `mtc_bus` | 149 toll-free; WhatsApp 94450 33364 (press). Fields UNCONFIRMED: likely bus number, route, stop, time | [S21] |
| `tnstc_email` | `commercial@tnstc.org`, free text | [S22] |
| `emergency_1070_1077` | State EOC 1070, District EOC 1077: voice only | [S20] |

---

## 3. Minimum questions per intent (I3: ask only what is missing)

Universal slots: `location` (landmark/street + area, resolved to ward by GIS), `issue_detail` (what and since when), and `contact_consent` (whether the citizen is OK to share their mobile with the department; the portal sends the OTP to the citizen, never to the agent). The table below lists only what each intent adds.

| Intent | Extra slots → question intent (Tanglish gist) |
|---|---|
| Streetlight out | `pole_count` / `pole_id_if_visible` → "Ethana light eriyala? Pole-la number irundha sollunga" · `since_when` |
| **Live wire (P0)** | `hazard_state` → "Wire keezha kidakka? Spark varudha? Yaaravadhu adi pattaangala?" Then dispatch Minnagam **immediately** after a single spoken confirm (P1 override of cooldown, per I2). If someone is hurt → 112 first. `nearest_sc_number` is optional; ask only if Minnagam asks for it |
| Electricity outage / voltage / bill | `sc_number` (PII) → "Current bill-la irukkira service number sollunga" · `scope` → "Unga veedu mattuma, theru muzhukka va?" · `since_when` |
| Garbage | `garbage_kind` → "Veettu kuppai edukkalaya, illa bin nirambi vazhiyudha?" · `days_missed` |
| Drainage / sewage | `drain_kind` → "Saakkadai (sewage) pongudha, illa mazhai thanni drain-a?" (decides CMWSSB vs GCC) · `entering_homes` |
| Drinking water | `water_problem` → "Thanni varala, pressure kammiya, illa kalangal / smell irukka?" · `since_days` (CMWSSB `probDurationDays`) · `consumer_no` only on the CMWSSB consumer path |
| Pothole / road | `road_name` + GIS `road_class` → "Endha road? Main road-a, theru-va?" (decides GCC / SH / NH) · `size_or_hazard` |
| Stray dogs / cattle | `animal` → "Naaya, maadu-va?" · `bite_incident` → "Yaaravadhu kadichaangala?" (if yes → health route + urgency) |
| Mosquito / dengue | `kind` → "Kosu adhigama, illa fever / dengue case irukka?" · `stagnant_water_nearby` |
| Ration shop | `shop_identity` → "Endha ration kadai? Kadai number / oor peyar" · `pds_issue` → "Porul kidaikkala, edai kammiya, kadai moodi irukka, fingerprint problem-a?" · `card_specific`: ask for the card number only if the issue is card-specific (PII) |
| Encroachment | `encroached_on` → "Footpath-a, road-a, kulam / eri-ya?" (decides local body / highways / revenue) |
| Fallen tree | `blocking` → "Road-a block pannudha? Wire mela vizhundhurukka?" (wire → P0 Minnagam) |
| Illegal construction | `site_identity` → "Endha building, door number / landmark?" · avoid naming private persons in the description |
| Bus | `operator` → "MTC city bus-a, TNSTC oor bus-a?" · `bus_or_route_no` · `when` · `stop` |
| Pollution | `pollution_type` → "Pugai, kuppai erippu, factory thanni, satham?" (maps to TNPCB type) · `source` |
| Public toilet | `toilet_issue` → "Moodi irukka, suththam illaya, thanni / light illaya?" |
| Water logging / flood | `inside_home` / `trapped` / `wire_in_water` → "Thanni veettukkulla varudha? Yaaravadhu maattikittu irukkangala?" (yes → P0, 1070/1077 + GCC Flood) |

What the agent does **not** ask the citizen: department, category code, zone/ward number (the GIS resolves these), gender (portal-only and sensitive; the citizen enters it on the portal), the assessment number for non-tax complaints, Aadhaar (never), or the OTP (never read aloud, never stored).

---

## 4. Fields that are personal identifiers

Each of these may be held for one case and must be purged after dispatch. Never commit them to the repo, logs or fixtures (I4).

| Field | Where it is asked | Policy |
|---|---|---|
| Mobile number | every portal | used only to pass to the portal; the citizen receives the OTP; mask it in logs |
| OTP | GCC, CCMC, TNPCB, CMWSSB, PUNAL, TNPDS, CCMS, 1100 | **never handled by the agent** (I1) |
| Name, email | every portal | case-only |
| Gender | GCC PGRS (required), CAMS | let the portal collect it; don't put it in the agent transcript |
| Home address / door no / zip | GCC ERP, CCMC, TNPCB, CMWSSB | ask for the incident location instead; ask for home address only when the portal requires it |
| Property-tax assessment number | GCC ERP (marked), CCMC (optional) | ask only for tax complaints |
| Electricity service connection number | Minnagam, CCMS | case-only; redact all but the last 4 digits in logs |
| CMWSSB CMC / consumer number | CMWSSB consumer path | case-only |
| Ration (family / smart) card number | TNPDS | ask only if the issue is card-specific |
| GPS of the citizen's home | GCC, TNPCB, Namma Saalai | store incident-site coordinates only |
| Photos with faces / vehicle plates | all uploads | blur or warn before sending |
| Aadhaar | none required | never ask (I2) |

---

## 5. What we couldn't confirm

1. **Live GCC PGRS dropdown values and codes.** gccservices.in timed out 3× today. We are using the ERP list [S1] as a proxy.
2. **CM Helpline post-login form fields, department list and limits** beyond the 20 MB total. The correct email address is also unclear (`cmcell@` vs `cmhelpline@`).
3. **CMWSSB categories and current requiredness.** The page is an app shell, and the WhatsApp number appears on the official homepage only [S12].
4. **TNPDCL's 37 Minnagam complaint types**, the exact SC-number format, and whether 1912 is still active.
5. **The TNPDS complaint classification list.** The site is bot-protected. A 2026 report that TNPDS will move to a national grievance platform is also UNCONFIRMED.
6. **PUNAL's category list**, and whether it accepts sewage/UGD complaints.
7. **Municipality, town panchayat and village panchayat online channels.** No uniform portal was found. `tnurbanepay` is a tax/services portal, and grievance support there is UNCONFIRMED. Use 1100 / PUNAL / district GDP.
8. **Officer roles by area type:** town panchayat Executive Officer, village panchayat BDO, Revenue/Tahsildar for encroachment, CMDA/DTCP for illegal construction.
9. **MTC's official complaint URL, 149 scope, WhatsApp number and required fields.** mtcbus.tn.gov.in failed TLS verification.
10. **Madurai, Salem and other corporation channels.** Only press numbers were found; the official Madurai contact page lists none.
11. **CPGRAMS TN mapping specifics** (TN nodal department list, description and attachment limits). Login-gated.
12. **The district GDP form** (gdp.tn.gov.in refused the connection).
13. **A public-health line for dengue in rural areas** (104 or PHC). Not verified.
14. **Any citizen-filing API.** None was found for any channel.

## Gaps that block the voice agent

- **Road-class GIS** (GCC street vs state highway vs national highway). Without it, pothole and encroachment complaints mis-route.
- **CMWSSB vs GCC drain split.** The agent needs a "sewage or rainwater?" question; GIS can't answer it.
- **Non-GCC urban taxonomy.** Only CCMC is verified. All other ULBs fall back to 1100 with a free-text department.

---

## Sources

All sources were checked on 2026-11-29 unless marked `repo:`.

- [S1] GCC legacy ERP grievance form: https://erp.chennaicorporation.gov.in/pgr/citizen/BeforeReg.do
- [S2] CCMC grievance portal, New Complaint: https://grievance.smartccmc.com/Public/Newgrievance.aspx and https://grievance.smartccmc.com
- [S3] CCMC homepage (WhatsApp 8190000200 → grievance.smartccmc.com): https://ccmc.gov.in/
- [S4] TNPCB OLGPRS complaint form: https://tnpcb.gov.in/olgprs/
- [S5] PUNAL (TWAD + local bodies): https://punal.tn.gov.in
- [S6] TN Energy Dept Policy Note 2024-25 (pp. 7, 133–134: Minnagam, 37 complaint types): https://cms.tn.gov.in/cms_migrated/document/docfiles/energy_e_pn_2024_25.pdf
- [S7] DT Next, "TNEB launches 24x7 WhatsApp chatbot" (2 Oct 2026; press, secondary): https://www.dtnext.in/news/tamilnadu/tneb-launches-24x7-whatsapp-chatbot-for-power-plaints
- [S8] TN CM Helpline FAQs: https://cmhelpline.tnega.org/portal/en/kb/articles/tamil-nadu-cm-helpline-faqs
- [S9] TN CM Helpline About Us: https://cmhelpline.tnega.org/portal/en/kb/articles/about-us
- [S10] CPGRAMS FAQ: https://pgportal.gov.in/Home/Faq
- [S11] TNPDS complaint page (redirects to a bot check; not bypassed): https://www.tnpds.gov.in/pages/complaint.xhtml
- [S12] CMWSSB homepage and complaint redressal page: https://cmwssb.tn.gov.in/ , https://cmwssb.tn.gov.in/node/106 ; GMS shell https://cms-cmwssb.tn.gov.in/
- [S13] Bodinayakanur Municipality, Public Grievances officer table: https://www.tnurbantree.tn.gov.in/bodinayakanur/Public%20Grievances/
- [S14] Kallakurichi district, Public Grievance Processing: https://kallakurichi.nic.in/service/public-grievance-processing-service/
- [S15] TNPDCL CGRF online: https://www.tnebltd.gov.in/cgrfonline/ (repo:cgrf guidelines)
- [S16] Namma Saalai, App Store listing (Dept of Highways TN; v1.5, 16/11/2025): https://apps.apple.com/in/app/namma-saalai/id6449730083
- [S17] NHAI Rajmargyatra (PIB release) and NHAI HO FAQ (1033): https://www.pib.gov.in/PressReleasePage.aspx?PRID=1945405 , https://nhai.gov.in/nhai/sites/default/files/mix_file/HO-FAQ.pdf
- [S18] NFSA state page, Tamil Nadu (1967): https://www.nfsa.gov.in/State/TN (repo:tnpds); 1800-425-5901 from repo `TN_CIVIC_PORTALS.md`
- [S19] TN Gazette 2017 (PDS complaint handling): https://stationeryprinting.tn.gov.in/gazette/2017/20_III_1a.pdf (search snippet only)
- [S20] TNSDMA Disaster Telephone Book 2023 (1070/1077): https://www.tnsdma.tn.gov.in/app/webroot/img/2022/DisasterTelephoneBook_2023.pdf (search snippet only)
- [S21] DT Next, MTC WhatsApp chatbot / 149 (press, secondary): https://www.dtnext.in/news/chennai/mtc-launches-whatsapp-chatbot-service-for-quality-of-service-for-passengers-822180 , https://www.dtnext.in/news/tamilnadu/mtc-asks-passengers-to-register-complain-on-buses-skipping-stops-through-toll-free-number-149-781631
- [S22] TNSTC suggestions page: https://www.tnstc.in/inner_pages_2024/suggestions.html
- [S23] TNPCB helpdesk: https://www.tnpcb.gov.in/helpdesk.php
- repo: `data/civic/tn_public_catalog.json` (2026-11-28), `docs/TN_CIVIC_PORTALS.md` (2026-11-26), `state_packs/tn.json`
