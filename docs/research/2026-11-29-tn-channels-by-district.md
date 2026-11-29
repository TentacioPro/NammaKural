# Tamil Nadu complaint channels by district and department

Research date: **29 November 2026**. Read-only. We did not log in, request an OTP, solve a CAPTCHA or submit any form. Every row below comes from an official page fetched on 2026-11-29 unless the row says otherwise. Office addresses and numbers only; no officials' names or personal contacts.

Machine-readable draft: [`2026-11-29-tn-channels-draft.json`](2026-11-29-tn-channels-draft.json) (358 channel rows).

## Summary

- **Who is in charge now.** The TNeGA homepage names Thiru C. Joseph Vijay as Chief Minister ([tnega.tn.gov.in](https://tnega.tn.gov.in/), checked 2026-11-29). The government changed after the 2026 Assembly election, so the DMK-era names ("Ungaludan Stalin", "Makkaludan Mudhalvar") are legacy. We found no official page announcing a new statewide grievance scheme. Two older routes are still live: **CM Helpline 1100**, still branded "Mudhalvarin Mugavari", and the **Monday petition day** at every Collectorate.
- **District level.** We confirmed the Collector's office email for **all 38 districts** from each district's own contact page. The pattern is `collr<code>@nic.in`. Districts formed after 2019 use `collr-<code>@nic.in` or `collr-<code>@gov.in`. The old state Petition Processing Portal (`gdp.tn.gov.in`) did not respond. District pages increasingly send people to the CM Helpline instead.
- **Corporations.** The count is confirmed at **25**: Greater Chennai plus 24 in the Municipal Administration ULB list. All 25 have at least one official channel. Every corporation except GCC has a commissioner email (`commr.<city>@tn.gov.in`). Ten (GCC, Coimbatore, Dindigul, Hosur, Kancheepuram, Namakkal, Salem, Tambaram, Tiruchirappalli, Tiruvannamalai) publish a complaint WhatsApp number or complaint/toll-free line on their own site.
- **Municipalities and town panchayats.** We found no common complaint portal. The Commissionerate of Municipal Administration publishes one email per municipality (`commr.<town>@tn.gov.in`, 133 municipalities captured) and 7 regional escalation addresses. The Directorate of Town Panchayats publishes zone office contacts only. Water complaints from any local body go to **TWAD PUNAL 1916**.
- **Rural.** The Rural Development & Panchayat Raj department has a public **Grievance Entry Form**. It needs a CAPTCHA, no OTP, and has a required "MM Reference Number (Makkaludan Mudhalvar)" field.

## 1. District level (all 38)

### How a district petition works today

| Route | What it is | Evidence (checked 2026-11-29) | Agent use |
|---|---|---|---|
| **Monday Grievance Day Petition (GDP)** | Collector, RDOs and Tahsildars take petitions in person every Monday. Resumed from 11-05-2026 after the election code was relaxed. | [Tiruvallur notice](https://tiruvallur.nic.in/?p=73258), [Nilgiris notice](https://nilgiris.nic.in/?p=60469); dated 23-11-2026 Monday GDP releases from Cuddalore, Dharmapuri, Kancheepuram, Namakkal, Thanjavur, Virudhunagar (table below) | (c) tell citizen: day, venue, what to carry; agent prints a petition text |
| **Special GDPs** | Targeted Monday or other-day camps (sanitary workers, persons with disabilities, farmers, fishermen, ex-servicemen, pensioners) | e.g. [Erode sanitary workers 23-11-2026](https://erode.nic.in/special-gdp-for-sanitary-workers-23-11-2026/), [Thanjavur disabled 26-11-2026](https://thanjavur.nic.in/special-gdp-meeting-for-physically-challenged26-11-2026/) | (c) |
| **Ungalai Thedi Ungal Ooril** ("Reaching you in your town") | The Collector and all departments camp in one taluk for 24 hours and take petitions there. Running in 2026 under the new government. | [Cuddalore 18-11-2026](https://cuddalore.nic.in/ungalai-thedi-ungal-ooril-18-11-2026/), [Erode 19-11-2026](https://erode.nic.in/ungalai-thedi-ungal-ooril-scheme-inspection-19-11-2026/), [Pudukkottai 16-07-2026](https://pudukkottai.nic.in/field-inspection-to-be-conducted-under-the-ungalai-thedi-ungal-ooril-scheme-16-07-2026/) | (c) tell citizen if a camp is scheduled in their taluk |
| **Online petition: CM Helpline (IIPGCMS)** | District pages now describe the "Integrated & Inclusive Public Grievance CM Helpline Management System". Petition status for every mode (counter, CSC, online) is checked there. | [Ariyalur how-to](https://ariyalur.nic.in/service/how-to-lodge-a-grievance/), [Madurai how-to](https://madurai.nic.in/service/how-to-lodge-a-grievance/) | (b) prefilled handoff (OTP login) |
| **Online petition: GDP / Petition Processing Portal** | `gdp.tn.gov.in`, "mobile number mandatory", SMS on submission and on disposal | Still linked from [tn.gov.in/grievances.php](https://www.tn.gov.in/grievances.php) and about 14 district pages. **Did not respond** on 2026-11-29. | unconfirmed; treat as (b) |
| **Collector office email** | Official office address on each district's contact page | All 38 below | (a) submit with mandate, as a written petition |
| **"Mudhalvarin Mugavari" / "Ungaludan Stalin" / "Makkaludan Mudhalvar"** | Former CM schemes. "Mudhalvarin Mugavari" survives as the CM Helpline portal name. The RDPR form still asks for a "Makkaludan Mudhalvar" reference number. | [cmhelpline.tnega.org](https://cmhelpline.tnega.org/portal/en/home) title; RDPR form | Do not promise these schemes; route to 1100 / Monday GDP |

**Email pattern, confirmed on all 38 district contact pages:** `collr` + a 3-letter district code + `@nic.in`, for example `collrcbe@nic.in` (Coimbatore), `collrmdu@nic.in` (Madurai) and `collrtnv@nic.in` (Tirunelveli). The codes do not follow one rule: Dharmapuri is `dpi`, Tiruppur `tup`, Tiruchirappalli `try`. Districts created in 2019–2020 use a hyphen: `collr-cpt@nic.in` (Chengalpattu) and `collr-myd@nic.in` (Mayiladuthurai). Some use `@gov.in`: `collr-kki@gov.in` (Kallakurichi), `collr-rpt@gov.in` (Ranipet), `collr-tks@gov.in` (Tenkasi), `collr-tpt@gov.in` (Tirupathur). Never generate these addresses from the pattern. Use the table.

### District table

Source for columns 3–4: `https://<district>.nic.in/contact-us/`, checked 2026-11-29. Phone is the first Collector office landline on that page. Column 5 is `https://<district>.nic.in/service/how-to-lodge-a-grievance/`.

| # | District | Collector office email | Collector office phone | District "how to lodge" page | Monday petition (GDP) 2026 evidence | Ungalai Thedi Ungal Ooril 2026 | Other |
|---|---|---|---|---|---|---|---|
| 1 | Ariyalur | `collrari@nic.in` | 04329 228336 | [Points to CM Helpline (IIPGCMS)](https://ariyalur.nic.in/service/how-to-lodge-a-grievance/) | not found (unconfirmed) | - | - |
| 2 | Chengalpattu | `collr-cpt@nic.in` | 044-27427412 | [Own grievance page lists GDP + CM Cell links](https://chengalpattu.nic.in/about-district/grievance-redressal/) | not found (unconfirmed) | - | - |
| 3 | Chennai | `collrchn@nic.in` | 044-25268323 | [Placeholder text only](https://chennai.nic.in/service/how-to-lodge-a-grievance/) | not found (unconfirmed) | - | GCC 1913 / WhatsApp; CMWSSB 1916 |
| 4 | Coimbatore | `collrcbe@nic.in` | not extracted | [Points to CM Helpline (IIPGCMS)](https://coimbatore.nic.in/service/how-to-lodge-a-grievance/) | not found (unconfirmed) | - | - |
| 5 | Cuddalore | `collrcud@nic.in` | 04142-230652 | No "how to lodge" page (404) | [yes](https://cuddalore.nic.in/monday-gdp-23-11-2026/) | [yes](https://cuddalore.nic.in/ungalai-thedi-ungal-ooril-18-11-2026/) | - |
| 6 | Dharmapuri | `collrdpi@nic.in` | 04342-230500 | [Points to GDP/PPP (gdp.tn.gov.in, not responding)](https://dharmapuri.nic.in/service/how-to-lodge-a-grievance/) | [yes](https://dharmapuri.nic.in/monday-gdp-23-11-2026/) | - | - |
| 7 | Dindigul | `collrdgl@nic.in` | 0451-2460084 | No "how to lodge" page (404) | not found (unconfirmed) | [yes](https://dindigul.nic.in/?p=65250) | - |
| 8 | Erode | `collrerd@nic.in` | 0424-2266700 | [Points to GDP/PPP (gdp.tn.gov.in, not responding)](https://erode.nic.in/service/how-to-lodge-a-grievance/) | not found (unconfirmed) | [yes](https://erode.nic.in/ungalai-thedi-ungal-ooril-scheme-inspection-19-11-2026/) | [Special GDP for sanitary workers (23-11-2026)](https://erode.nic.in/special-gdp-for-sanitary-workers-23-11-2026/) |
| 9 | Kallakurichi | `collr-kki@gov.in` | 04151-228802 | [Own service page lists GDP](https://kallakurichi.nic.in/service/public-grievance-processing-service/) | [yes](https://kallakurichi.nic.in/various-petitions-containing-requests-from-the-public-were-received-during-the-public-grievance-redressal-day-meeting-held-in-kallakurichi-district/) | - | - |
| 10 | Kancheepuram | `collrkpm@nic.in` | 044-27238433 | [Own grievance page lists GDP + CM Cell links](https://kancheepuram.nic.in/about-district/grievance-redressal/) | [yes](https://kancheepuram.nic.in/district-collectors-programme-monday-petition-dt-23-11-2026-pr-no-688/) | - | - |
| 11 | Kanniyakumari | `collrkkm@nic.in` | 04652-279090 | [Points to CM Helpline (IIPGCMS)](https://kanniyakumari.nic.in/service/how-to-lodge-a-grievance/) | not found (unconfirmed) | - | - |
| 12 | Karur | `collrkar@nic.in` | 04324-257511 | [Points to CM Helpline (IIPGCMS)](https://karur.nic.in/service/how-to-lodge-a-grievance/) | not found (unconfirmed) | - | [Special GDP (26-11-2026)](https://karur.nic.in/special-gdp-26-11-2026/) |
| 13 | Krishnagiri | `collrkgi@nic.in` | not extracted | [Points to CM Helpline (IIPGCMS)](https://krishnagiri.nic.in/service/how-to-lodge-a-grievance/) | [yes](https://krishnagiri.nic.in/public-grievance-day-meeting-106/) | - | - |
| 14 | Madurai | `collrmdu@nic.in` | 0452-2531110 | [Points to CM Helpline (IIPGCMS)](https://madurai.nic.in/service/how-to-lodge-a-grievance/) | not found (unconfirmed) | - | - |
| 15 | Mayiladuthurai | `collr-myd@nic.in` | 04364-290760 | [Points to CM Helpline (IIPGCMS)](https://mayiladuthurai.nic.in/service/how-to-lodge-a-grievance/) | not found (unconfirmed) | - | - |
| 16 | Nagapattinam | `collrngp@nic.in` | 04365-252500 | [Points to CM Helpline (IIPGCMS)](https://nagapattinam.nic.in/service/how-to-lodge-a-grievance/) | not found (unconfirmed) | - | - |
| 17 | Namakkal | `collrnmk@nic.in` | 04286-281100 | [Own service page lists GDP](https://namakkal.nic.in/service/grievance/) (updated 2018) | [yes](https://namakkal.nic.in/monday-grievance-day-meeting-23-11-2026/) | [yes](https://namakkal.nic.in/the-district-collector-inspected-the-areas-under-namakkal-corporation-and-puduchattaram-union-under-the-ungalai-thedi-ungal-ooril-scheme/) | [Open QR grievance form](https://namakkal.grievancecell.org/public_complaint_register.php?QRID=1) (no OTP seen) |
| 18 | The Nilgiris | `collrnlg@nic.in` | 0423-2442344 | [Points to GDP/PPP (gdp.tn.gov.in, not responding)](https://nilgiris.nic.in/service/how-to-lodge-a-grievance/) | [yes](https://nilgiris.nic.in/?p=60469) | [yes](https://nilgiris.nic.in/?p=61925) | [Special grievance camp for persons with disabilities](https://nilgiris.nic.in/p-r-no593-special-grievance-redressal-camp-for-persons-with-disabilities/) |
| 19 | Perambalur | `collrpmb@nic.in` | 04328-225700 | [Points to CM Helpline (IIPGCMS)](https://perambalur.nic.in/service/how-to-lodge-a-grievance/) | not found (unconfirmed) | - | - |
| 20 | Pudukkottai | `collrpdk@nic.in` | 04322-221663 | [Points to CM Helpline (IIPGCMS)](https://pudukkottai.nic.in/service/how-to-lodge-a-grievance/) | not found (unconfirmed) | [yes](https://pudukkottai.nic.in/field-inspection-to-be-conducted-under-the-ungalai-thedi-ungal-ooril-scheme-16-07-2026/) | - |
| 21 | Ramanathapuram | `collrrmd@nic.in` | not extracted | [Points to CM Helpline (IIPGCMS)](https://ramanathapuram.nic.in/service/how-to-lodge-a-grievance/) | not found (unconfirmed) | [yes](https://ramanathapuram.nic.in/district-collector-inspects-various-development-works-under-the-ungalai-thedi-ungal-ooril-scheme-in-thiruppullani-and-kilakarai-blocks/) | - |
| 22 | Ranipet | `collr-rpt@gov.in` | 04172-271000 | No "how to lodge" page (404) | not found (unconfirmed) | - | - |
| 23 | Salem | `collrslm@nic.in` | 0427-2452244 | [Points to CM Helpline (IIPGCMS)](https://salem.nic.in/service/how-to-lodge-a-grievance/) | not found (unconfirmed) | - | - |
| 24 | Sivaganga | `collrsvg@nic.in` | 04575-241466 | [Points to GDP/PPP (gdp.tn.gov.in, not responding)](https://sivaganga.nic.in/service/how-to-lodge-a-grievance/) | not found (unconfirmed) | - | - |
| 25 | Tenkasi | `collr-tks@gov.in` | 04633-290548 | [Points to GDP/PPP (gdp.tn.gov.in, not responding)](https://tenkasi.nic.in/service/how-to-lodge-a-grievance/) | not found (unconfirmed) | - | - |
| 26 | Thanjavur | `collrtnj@nic.in` | 04362-230121 | [Points to GDP/PPP (gdp.tn.gov.in, not responding)](https://thanjavur.nic.in/service/how-to-lodge-a-grievance/) | [yes](https://thanjavur.nic.in/peoples-gdp-meeting23-11-2026/) | [yes](https://thanjavur.nic.in/inspection-of-various-development-project-works-under-ungalai-thedi-ungal-ooril-scheme/) | [Special GDP for persons with disabilities (26-11-2026)](https://thanjavur.nic.in/special-gdp-meeting-for-physically-challenged26-11-2026/) |
| 27 | Theni | `collrthn@nic.in` | not extracted | No "how to lodge" page (404) | not found (unconfirmed) | - | - |
| 28 | Thoothukudi | `collrtut@nic.in` | not extracted | No "how to lodge" page (404) | not found (unconfirmed) | - | - |
| 29 | Tiruchirappalli | `collrtry@nic.in` | 0431-2415031 | [Points to CM Helpline (IIPGCMS)](https://tiruchirappalli.nic.in/service/how-to-lodge-a-grievance/) | not found (unconfirmed) | - | - |
| 30 | Tirunelveli | `collrtnv@nic.in` | 0462-2501033 | [Points to GDP/PPP (gdp.tn.gov.in, not responding)](https://tirunelveli.nic.in/service/how-to-lodge-a-grievance/) | not found (unconfirmed) | [yes](https://tirunelveli.nic.in/p-r-no-159-second-day-of-the-ungalai-thedi-ungal-ooril-scheme-the-district-collector-and-officials-from-all-departments-conducted-an-inspection-in-the-tirunelveli-taluk/) | - |
| 31 | Tirupathur | `collr-tpt@gov.in` | 04179-222111 | No "how to lodge" page (404) | not found (unconfirmed) | - | - |
| 32 | Tiruppur | `collrtup@nic.in` | 0421-2971100 | [Points to GDP/PPP (gdp.tn.gov.in, not responding)](https://tiruppur.nic.in/service/how-to-lodge-a-grievance/) | not found (unconfirmed) | - | - |
| 33 | Tiruvallur | `collrtlr@nic.in` | 044-27661600 | [Points to CM Helpline (IIPGCMS)](https://tiruvallur.nic.in/service/how-to-lodge-a-grievance/) | [yes](https://tiruvallur.nic.in/?p=73258) | - | - |
| 34 | Tiruvannamalai | `collrtvm@nic.in` | 04175-233360 | No "how to lodge" page (404) | not found (unconfirmed) | - | - |
| 35 | Tiruvarur | `collrtvr@nic.in` | 04366-223344 | [Points to CM Helpline (IIPGCMS)](https://tiruvarur.nic.in/service/how-to-lodge-a-grievance/) | not found (unconfirmed) | [yes](https://tiruvarur.nic.in/?p=47374) | - |
| 36 | Vellore | `collrvel@nic.in` | 0416-2252345 | No "how to lodge" page (404) | not found (unconfirmed) | - | - |
| 37 | Viluppuram | `collrvpm@nic.in` | 04146-222450 | No "how to lodge" page (404) | not found (unconfirmed) | - | - |
| 38 | Virudhunagar | `collrvnr@nic.in` | 04562-252525 | [Points to CM Helpline (IIPGCMS)](https://virudhunagar.nic.in/service/how-to-lodge-a-grievance/) | [yes](https://virudhunagar.nic.in/peoples-grievance-day-meet-23-11-2026/) | - | - |

"Not found (unconfirmed)" in the Monday GDP column means we found no 2026 district notice. Monday GDP is statewide practice, so it very probably runs there too, but we did not see a district-specific source.

## 2. Urban local bodies

### 2a. The 25 municipal corporations

Count and list: the Commissionerate of Municipal Administration ULB locator lists 24 "City Municipal Corporations" ([tnurbantree ULB locator](https://www.tnurbantree.tn.gov.in/list-of-municipality-websites-ulb-locator/), checked 2026-11-29). Add Greater Chennai Corporation and the total is **25**: Avadi, Coimbatore, Cuddalore, Dindigul, Erode, Hosur, Kancheepuram, Karaikudi, Karur, Kumbakonam, Madurai, Nagercoil, Namakkal, Pudukkottai, Salem, Sivakasi, Tambaram, Thanjavur, Thoothukudi, Tiruchirappalli, Tirunelveli, Tiruppur, Tiruvannamalai, Vellore, plus Greater Chennai. TWAD PUNAL's page says "24 corporations" because it excludes Chennai, which CMWSSB serves.

Commissioner emails come from each corporation's own site. Madurai's comes from the [CMA email list](https://www.tnurbantree.tn.gov.in/municipal-e-mail-ids/), because `maduraicorporation.co.in` served an empty directory index. Nagercoil's address is spelled `nagarcoil` on its own site.

| # | Corporation | District | Commissioner email | Other public channels (from the corporation site) |
|---|---|---|---|---|
| 1 | Greater Chennai | Chennai | (none published for complaints) | 1913; WhatsApp +91 94450 61913 / +91 94455 51913; PGRS web form; ERP PGR; app |
| 2 | [Avadi](https://www.tnurbantree.tn.gov.in/avadi/) | Tiruvallur | `commr.avadi@tn.gov.in` | none found on site (email only) |
| 3 | [Coimbatore](https://grievance.smartccmc.com/) | Coimbatore | `commr.coimbatore@tn.gov.in` | whatsapp: 8190000200; helpline: +91-422-2302323; portal: https://grievance.smartccmc.com/Public/Newgrievance.aspx |
| 4 | [Cuddalore](https://www.tnurbantree.tn.gov.in/cuddalore/) | Cuddalore | `commr.cuddalore@tn.gov.in` | none found on site (email only) |
| 5 | [Dindigul](https://www.tnurbantree.tn.gov.in/dindigul/) | Dindigul | `commr.dindigul@tn.gov.in` | whatsapp: 9944570076; helpline: 1800 425 0856 |
| 6 | [Erode](https://www.tnurbantree.tn.gov.in/erode/) | Erode | `commr.erode@tn.gov.in` | none found on site (email only) |
| 7 | [Hosur](https://www.tnurbantree.tn.gov.in/hosur/) | Krishnagiri | `commr.hosur@tn.gov.in` | helpline: 1800 599 0447; whatsapp: 9042298901 |
| 8 | [Kancheepuram](https://www.tnurbantree.tn.gov.in/kancheepuram/) | Kancheepuram | `commr.kancheepuram@tn.gov.in` | whatsapp: 7338933378; whatsapp: 8098160003 |
| 9 | [Karaikudi](https://www.tnurbantree.tn.gov.in/karaikudi/) | Sivaganga | `commr.karaikudi@tn.gov.in` | none found on site (email only) |
| 10 | [Karur](https://www.tnurbantree.tn.gov.in/karur/contact-us-2/) | Karur | `commr.karur@tn.gov.in` | helpline: 04324-260011 |
| 11 | [Kumbakonam](https://www.tnurbantree.tn.gov.in/kumbakonam/) | Thanjavur | `commr.kumbakonam@tn.gov.in` | none found on site (email only) |
| 12 | [Madurai](https://www.tnurbantree.tn.gov.in/municipal-e-mail-ids/) | Madurai | `commr.madurai@tn.gov.in` | none found on site (email only) |
| 13 | [Nagercoil](https://www.tnurbantree.tn.gov.in/nagercoil/) | Kanniyakumari | `commr.nagarcoil@tn.gov.in` | none found on site (email only) |
| 14 | [Namakkal](https://www.tnurbantree.tn.gov.in/namakkal/) | Namakkal | `commr.namakkal@tn.gov.in` | helpline: 1800 599 7990; whatsapp: 9488997170; helpline: 63745 42803 |
| 15 | [Pudukkottai](https://www.tnurbantree.tn.gov.in/pudukottai/) | Pudukkottai | `commr.pudukkottai@tn.gov.in` | none found on site (email only) |
| 16 | [Salem](https://www.salemcorporation.gov.in) | Salem | `commr.salem@tn.gov.in` | whatsapp: +91 83003 83003; whatsapp: +91 83000 62992; helpline: 0427-2777888 |
| 17 | [Sivakasi](https://www.tnurbantree.tn.gov.in/sivakasi/) | Virudhunagar | `commr.sivakasi@tn.gov.in` | helpline: 04562-227050 |
| 18 | [Tambaram](https://www.tnurbantree.tn.gov.in/tambaram/) | Chengalpattu | `commr.tambaram@tn.gov.in` | helpline: 1800 425 4355 / 84383 53355 |
| 19 | [Thanjavur](https://www.tnurbantree.tn.gov.in/thanjavur/) | Thanjavur | `commr.thanjavur@tn.gov.in` | none found on site (email only) |
| 20 | [Thoothukudi](https://www.tnurbantree.tn.gov.in/thoothukudi/) | Thoothukudi | `commr.thoothukudi@tn.gov.in` | none found on site (email only) |
| 21 | [Tiruchirappalli](https://www.trichycorporation.gov.in) | Tiruchirappalli | `commr.trichy@tn.gov.in` | helpline: 1800-102-1994; whatsapp: +91 83001 13000; portal: https://trichypublic.grievancecell.org/ |
| 22 | [Tirunelveli](https://www.tnurbantree.tn.gov.in/tirunelveli/) | Tirunelveli | `commr.tirunelveli@tn.gov.in` | none found on site (email only) |
| 23 | [Tiruppur](https://www.tnurbantree.tn.gov.in/tiruppur/) | Tiruppur | `commr.tiruppur@tn.gov.in` | none found on site (email only) |
| 24 | [Tiruvannamalai](https://www.tnurbantree.tn.gov.in/tiruvannamalai/) | Tiruvannamalai | `commr.thiruvannamalai@tn.gov.in` | helpline: 1800 425 3663; helpline: 7448832392 |
| 25 | [Vellore](https://www.tnurbantree.tn.gov.in/vellore/) | Vellore | `commr.vellore@tn.gov.in` | none found on site (email only) |

**Greater Chennai Corporation, re-verified 2026-11-29** on [chennaicorporation.gov.in/gcc](https://chennaicorporation.gov.in/gcc/):
- The homepage still shows "COMPLAINT NUMBER - 1913" and wa.me links to **+91 94450 61913** and **+91 94455 51913** ("Check our whatsapp chatbot").
- It links the PGR form at `gccservices.chennaicorporation.gov.in/pgr`, which 301-redirects to `gccservices.in/pgr`. That host **did not respond** from our network today, so the open no-OTP path recorded on 2026-11-26/28 could not be re-checked.
- The old `/gcc/complaints/index.htm` page in our catalog now returns **404**.
- It also links the legacy ERP PGR at [erp.chennaicorporation.gov.in/pgr/](https://erp.chennaicorporation.gov.in/pgr/) and an Android app (`com.ceedeev.grivenancev2`).

**Gates we inspected on corporation web forms:**
- **Coimbatore** [new complaint form](https://grievance.smartccmc.com/Public/Newgrievance.aspx) has mobile + OTP + CAPTCHA, so it is (b). The site invites WhatsApp **8190000200** and email to `commr.coimbatore@tn.gov.in` for grievances, which makes that email a strong (a) channel.
- **Tiruchirappalli** [trichypublic.grievancecell.org](https://trichypublic.grievancecell.org/) is a JavaScript app. We could not tell the gate without running it, so it is unconfirmed.

### 2b. Municipalities and town panchayats: no common complaint portal

| Channel | What we found (checked 2026-11-29) | Agent use |
|---|---|---|
| **CMA "Municipal e-Mail ids"** | One commissioner email per municipality: `commr.<town>@tn.gov.in`, plus 7 Regional Directors of Municipal Administration (`rdma.<region>@tn.gov.in`: Chengalpet, Madurai, Salem, Thanjavur, Tiruppur, Tirunelveli, Vellore) for escalation. **133 municipalities** are captured in the JSON. Page "Last Updated 15.04.2023", so a few towns listed as municipalities are now corporations. [Source](https://www.tnurbantree.tn.gov.in/municipal-e-mail-ids/) | (a) email with mandate; RDMA for escalation |
| **TN Urban ePay / "TN Urban Esevai" app** | Payments and certificates behind an account login. No grievance module found. [tnurbantree home](https://www.tnurbantree.tn.gov.in/), [Tambaram site](https://www.tnurbantree.tn.gov.in/tambaram/) names the app | not a complaint channel |
| **Per-municipality sites** | 159 ULB sites on tnurbantree. Some publish a "Public Grievances officers" list (e.g. Bodinayakanur). Not surveyed one by one. | unconfirmed per town |
| **"Namma Ooru" / urban grievance portal** | No official page found under that name | unconfirmed |
| **Directorate of Town Panchayats (DTP)** | [dtp.tn.gov.in Contact Us](https://www.dtp.tn.gov.in/project/reports/Public/ContactUs.php): office email `dtp.tn@nic.in`, EPABX 044-29520050. Has 17 zone offices (Assistant Directors of Town Panchayats); only 5 use government domains (`adtp.tnkpm@nic.in`, `adtptlr@tn.nic.in`, `adtpdpi@tn.nic.in`, `adtpnlg@nic.in`, `adtp-tncud@nic.in`). The rest use Gmail/Ymail office accounts, which we did not record. The site offers only a feedback form, no grievance portal. | (a) email DTP / zone; otherwise CM Helpline |
| **Water (all ULBs outside Chennai)** | TWAD PUNAL: 1916 IVR, WhatsApp 94999 91916, web with OTP. Covers 24 corporations, 144 municipalities, 480 town panchayats, 12,525 village panchayats. [punal.tn.gov.in](https://www.punal.tn.gov.in/index.html) | (c) phone/WhatsApp; (b) web |

## 3. Rural (village panchayats)

| Channel | What we found (checked 2026-11-29) | Agent use |
|---|---|---|
| **RDPR Grievance Entry Form** | Linked as "Grievance Redress" from [tnrd.tn.gov.in](https://www.tnrd.tn.gov.in/). [Form](https://www.tnrd.tn.gov.in/project/grievance/rd_panchayatraj_grievance_readdressal_format.php) fields: name, address, mobile, email, district (all 37 rural districts) > block > panchayat > habitation, **"MM Reference Number (Makkaludan Mudhalvar)" marked required**, nature of complaint, grievance type (Drinking Water, Solid Waste Management, Birth/Death Registration, Taxes Licences and Permissions, Other Petitions - Village Panchayat, SHG/loan types), sub type, description, PDF up to 5 MB, photo up to 2 MB, **CAPTCHA**. No OTP field seen. | (b) prefilled handoff: CAPTCHA, and the required MM reference may block ordinary citizens |
| **RDPR email** | `rdweb@tn.nic.in` is labelled "Feedback on RD Website" | not a grievance channel |
| **Block Development Office route** | No official page found that gives a BDO complaint channel or a per-block email pattern | unconfirmed. Tell the citizen to give the petition at the BDO / Panchayat Union office or at Monday GDP. |
| **Namakkal district form** | Covers "Block + Panchayat Village" locations for Namakkal only | (a), see district table |
| **Village water** | TWAD PUNAL 1916 / WhatsApp, as above | (c) |

## 4. Statewide departments with district offices

| Department | Channels (checked 2026-11-29) | Open without login? | District / circle email? | Agent use |
|---|---|---|---|---|
| **Electricity: TNPDCL** | Minnagam **94987 94987** "FOR COMPLAINTS", 24x7 ([tnpdcl.org](https://www.tnpdcl.org/)); **1912** toll free ([tn.gov.in helpline](https://www.tn.gov.in/help_desk.php)); CCMS web [ccms.tangedco.org](https://ccms.tangedco.org/tangedco-public/); CGRF online appeal; power-theft petition; Android/iOS app (`com.tneb.tangedco`) | Phone yes. CCMS: mobile + CAPTCHA + OTP (catalog 2026-11-28). | None published. `cpro@tnebnet.org` is the PR contact, not complaints. | (c) phone; (b) CCMS |
| **Water outside Chennai: TWAD / PUNAL** | 1916 IVR; WhatsApp bot 94999 91916; web [punal.tn.gov.in/grievance](https://punal.tn.gov.in/grievance/) (OTP); PUNAL app ([source](https://www.punal.tn.gov.in/index.html)) | Web no (OTP). WhatsApp bot verifies by OTP (repo inspection 2026-11-26). | Not found | (c) / (b) |
| **Chennai water: CMWSSB** | 044-4567 4567 / 1916, 24x7; WhatsApp +91 81449 30308; web [cms-cmwssb.tn.gov.in](https://cms-cmwssb.tn.gov.in/); office email `cmwssb@tn.gov.in` ([cmwssb.tn.gov.in](https://cmwssb.tn.gov.in/)) | Web no (mobile + CAPTCHA + OTP, repo 2026-11-26) | Area office list linked, not opened | (c) / (b); (a) office email as fallback |
| **State roads: Highways** | **Namma Saalai** Android app, for State Highways, Major District Roads and Other District Roads only ([tnhighways.tn.gov.in](https://www.tnhighways.tn.gov.in/)). No helpline or complaint email published; `coitdgchn.hd@tn.gov.in` is for website content. | App gate not checked | Not found | (c) tell citizen to use the app. Local roads go to the local body. |
| **Water Resources (PWD)** | `wrd.tn.gov.in` failed TLS verification | - | - | unconfirmed; floods go to **1077** (district) / **1070** (state) |
| **Health / public health** | 108 ambulance ([tn.gov.in helpline](https://www.tn.gov.in/help_desk.php)). [tnhealth.tn.gov.in](https://tnhealth.tn.gov.in/) lists no grievance channel. 104 not found on any official page today. | - | Not found | Mosquito and dengue issues go to the local body (GCC 1913; Kancheepuram corporation dengue WhatsApp 8098160003) |
| **Animal Husbandry** | **1962** mobile veterinary call centre; toll free 1800 425 5880; `anh.tn@nic.in` ([ahd.tn.gov.in](https://ahd.tn.gov.in/)) | Phone | State email only | (c) for sick or injured animals. **Stray dogs go to the local body** (e.g. Namakkal corporation "Street Dog Complaints" 63745 42803). |
| **Ration: TNPDS / Civil Supplies** | 1967 / 1800-425-5901 and `support@tnpds.com` from repo docs (2026-11-26), not re-verified: tnpds.gov.in served a bot-check redirect today. Department email `consumer@tn.gov.in`; the portal link is confirmed on [consumer.tn.gov.in](https://consumer.tn.gov.in/). | Complaint: OTP. Feedback: CAPTCHA (repo). | District supply officer emails not found | (c) 1967; (a) `consumer@tn.gov.in`; (b) portal |
| **Pollution: TNPCB** | Toll free **1800-425-6750** "for Complaints"; email **`complaint@tnpcb.gov.in`**; OLGPRS web + app at [tnpcb.gov.in/tnolgprs](https://tnpcb.gov.in/tnolgprs/) ([helpdesk](https://www.tnpcb.gov.in/helpdesk.php)) | OLGPRS sits under "Public Login"; gate not checked | No district pattern published | (a) email: an explicit complaint address |
| **Transport: TNSTC** | `commercial@tnstc.org` ("Submit Your Suggestions Here"), [source](https://www.tnstc.in/inner_pages_2024/suggestions.html). Regional corporation contacts not found. | - | Not found | (a) email |
| **Transport: MTC (Chennai)** | Customer care **149**; `customercare.mtc@tn.gov.in` ([mtcbus.tn.gov.in](https://mtcbus.tn.gov.in/)) | - | - | (c) / (a) |
| **Transport: RTO** | Contact list [tnsta.gov.in/transport/contacts.do](https://tnsta.gov.in/transport/contacts.do), linked from tn.gov.in, not opened | - | per RTO (unconfirmed) | unconfirmed |
| **Forest** | 24x7 helpline **1800 425 4409**; wildlife crime 1800 599 7699; `tnforest@nic.in` ([forests.tn.gov.in](https://www.forests.tn.gov.in/)) | Phone | Not found | (c) / (a). Fallen trees on public roads go to the local body or **1077**. |
| **Revenue (patta, encroachment)** | Monday GDP at Collectorate / RDO / Taluk office; CM Helpline. `cra.tn.gov.in` grievance pages returned 404 today. | - | Collector email (all 38) | (c) Monday GDP; (a) Collector email; (b) CM Helpline |
| **Disaster** | **1077** district control room, **1070** state ([tn.gov.in helpline](https://www.tn.gov.in/help_desk.php)) | Phone | - | (c) |
| **Corruption: DVAC** | WhatsApp 94981 80936; 044-2232 1090; `dvac@nic.in` (shown on GCC, CMWSSB and corporation sites) | - | - | (c) / (a) corruption only |

## 5. Statewide catch-alls

| Channel | What it accepts | Who can file | Gate | Agent use |
|---|---|---|---|---|
| **CM Helpline 1100** ([FAQ](https://cmhelpline.tnega.org/portal/en/kb/articles/tamil-nadu-cm-helpline-faqs)) | Scheme and service access problems, civic issues ("streetlights, open manholes, waterlogging"), other public issues. Tamil or English. | Not stated whether a representative may file for someone else. | Phone 7 AM–10 PM, all days. | (c) tell citizen + script |
| **CM Helpline email** `cmcell@tn.gov.in` | Same scope; the FAQ lists email as a filing channel. Some links say `cmhelpline@tn.gov.in`. | Not stated | None | (a) submit with mandate, best statewide email route |
| **CM Helpline web / Android app "Mudhalvarin Mugavari"** | Same. Attachments up to 20 MB. SLA set per department. One appeal per closed grievance. | Account holder | Mobile + OTP, or email credentials | (b) prefilled handoff |
| **CM Special Cell online** `cmcell.tn.gov.in` | Linked from tn.gov.in | - | Did not respond | unconfirmed |
| **CPGRAMS** ([pgportal.gov.in](https://pgportal.gov.in/), [FAQ](https://pgportal.gov.in/Home/Faq)) | Service delivery by any public authority. Excludes RTI, sub judice, religious and most service matters. State grievances are forwarded to the state. tn.gov.in points to it for "other States or Government of India organizations". | FAQ does not address third-party filing | Registration / login. "Any Grievance sent by email will not be attended to." | (b) only for central bodies; not a TN civic route |
| **tn.gov.in grievance index** ([grievances.php](https://www.tn.gov.in/grievances.php)) | Lists 15 links (CMWSSB, CGRF, CM Helpline, CM Cell, PPP, GCC, civil supplies, SHRC, CPGRAMS, RTO and others) | - | - | discovery only |

On filing for someone else: no official source we read says an app or representative may file on a citizen's behalf, and none forbids it. For CM Helpline, the account and OTP belong to the citizen. So the only safe agent submission is an **email the citizen has authorised**, sent from the agent's or the citizen's address, that names the citizen as petitioner and states the mandate. Whether officials accept such emails is unconfirmed.

## 6. Agent-use classification

- **(a) Submit with the citizen's recorded mandate** (open email or open form, after the I2 dual confirmation):
  - **Explicit complaint emails:** `cmcell@tn.gov.in`, `complaint@tnpcb.gov.in`, `commr.coimbatore@tn.gov.in`, `dvac@nic.in` (corruption).
  - **Office emails** (official, but not advertised as complaint intake): 38 Collector emails, 24 corporation commissioners, 133 municipal commissioners, 7 RDMA, DTP and 5 zone offices, `consumer@tn.gov.in`, `customercare.mtc@tn.gov.in`, `commercial@tnstc.org`, `tnforest@nic.in`, `anh.tn@nic.in`.
  - **Open forms:** Namakkal district QR form (no OTP or CAPTCHA in its HTML; server behaviour not exercised). GCC PGRS no-mobile path (recorded 2026-11-26/28; host unreachable today).
- **(b) Prefilled handoff; the citizen submits** (OTP, CAPTCHA or login): CM Helpline web/app, CMWSSB, PUNAL, CCMS, TNPDS, Coimbatore web form, RDPR form (CAPTCHA), CPGRAMS, TNPCB OLGPRS, GDP/PPP if it returns.
- **(c) Phone or WhatsApp; the agent gives the number and a short script:**
  - **Statewide numbers:** 1100, 1913, 1916, 1912 / 94987 94987, 1967, 1077 / 1070, 1962, 149, 1800-425-6750, 1800 425 4409.
  - **Official WhatsApp bots and numbers:** GCC, CMWSSB, PUNAL, Coimbatore, Salem, Trichy, Dindigul, Namakkal, Kancheepuram, Hosur, DVAC.
  - **In person:** Monday GDP and Ungalai Thedi Ungal Ooril camps.

## What we couldn't confirm

1. **A new statewide grievance scheme under the current government.** News reports describe a "Jana Sevana Vedhi" app launched in July 2026 for Perambur constituency. We found no tn.gov.in or dipr.tn.gov.in source, so it is unconfirmed and not included.
2. **`gdp.tn.gov.in` (Petition Processing Portal) and `cmcell.tn.gov.in`.** Both are linked from tn.gov.in and district pages, but neither responded on 2026-11-29. Their current state and gates are unconfirmed.
3. **GCC PGRS (`gccservices.in`).** Did not respond today, so the open no-OTP path was not re-verified. `chennaicorporation.gov.in/gcc/complaints/index.htm` now returns 404.
4. **TNPDS 1967 / 1800-425-5901 / `support@tnpds.com`.** Not re-verified: bot-check redirect on tnpds.gov.in, expired certificate on nfsa.gov.in.
5. **Water Resources Department channels.** The site failed TLS verification. **Health 104** was not on any official page we read.
6. **Minnagam WhatsApp.** tnpdcl.org lists 94987 94987 as a complaint phone and does not say WhatsApp.
7. **Madurai Corporation's own site.** `maduraicorporation.co.in` served an empty index. News reports give conflicting WhatsApp numbers, which we did not record.
8. **Corporations with email only.** For Avadi, Cuddalore, Erode, Karaikudi, Kumbakonam, Madurai, Nagercoil, Pudukkottai, Thanjavur, Thoothukudi, Tirunelveli, Tiruppur and Vellore, no complaint WhatsApp or helpline appears on the site homepage or help-line page. Vellore links a 2022 "Public-Grievances.pdf" that we did not open.
9. **Monday GDP evidence.** 28 of 38 districts have no 2026 district-specific notice, and the start time and venue are not stated on the pages we read.
10. **BDO and village panchayat channels.** No per-block channel or email pattern was found. We also could not confirm whether the RDPR form's required "MM reference" blocks new complaints.
11. **District email gaps.** No district or circle email pattern was found for TNPDCL, TWAD, Highways, TNPCB, Forest or Civil Supplies district offices.
12. **Filing on another person's behalf.** Neither CM Helpline nor CPGRAMS says whether a representative or app may submit for a citizen.
13. **Municipal email list freshness.** It was last updated 15.04.2023; individual addresses were not re-checked town by town.
14. **App names and gates.** Not verified for GCC (`com.ceedeev.grivenancev2`), Namma Saalai, PUNAL and TNPCB.

## Implications for the agent

- **Default route ladder** for any TN complaint:
  1. Local body or department **WhatsApp or helpline**: (c), the fastest, and the citizen keeps control.
  2. An explicit **complaint email** where one exists (CM Helpline `cmcell@tn.gov.in`, TNPCB, Coimbatore): (a) after dual confirmation.
  3. **Prefilled handoff** to an OTP portal: (b).
  4. **Monday GDP** script for unresolved or revenue issues: (c).
- **Use a lookup table for the Collector and commissioner emails.** The codes are irregular and some districts use `@gov.in`. Load the exact addresses from the JSON and never synthesise them.
- **Retire legacy scheme names in user-facing text.** Say "CM Helpline 1100" and "Monday petition day at the Collectorate", not "Ungaludan Stalin". Don't fill the RDPR "Makkaludan Mudhalvar" field with invented values.
- **Route by jurisdiction first.**
  - **Roads:** local roads go to the local body; State Highways, MDR and ODR go to Namma Saalai.
  - **Water:** Chennai goes to CMWSSB; everywhere else goes to PUNAL 1916.
  - **Animals:** stray dogs go to the local body; sick or injured animals go to 1962.
  - **Fallen trees and floods:** 1077.
  - **Corruption:** DVAC.
- **Watch for dead links.** gdp.tn.gov.in, cmcell.tn.gov.in, gccservices.in and the old GCC complaints page all failed today. Health-check links before showing them and keep a phone fallback on every card.
- **Under invariant I4, keep personal contacts out of fixtures.** Official sites mix in officers' personal mobiles and Gmail addresses (DTP zones, PA emails). This draft records only office channels; keep it that way.

## Sources

All checked 2026-11-29.

- 38 district contact pages: `https://<district>.nic.in/contact-us/` (e.g. [ariyalur](https://ariyalur.nic.in/contact-us/), [nilgiris](https://nilgiris.nic.in/contact-us/), [tiruppur](https://tiruppur.nic.in/contact-us/))
- 38 district "how to lodge a grievance" pages: `https://<district>.nic.in/service/how-to-lodge-a-grievance/` (e.g. [ariyalur](https://ariyalur.nic.in/service/how-to-lodge-a-grievance/), [madurai](https://madurai.nic.in/service/how-to-lodge-a-grievance/), [tiruppur](https://tiruppur.nic.in/service/how-to-lodge-a-grievance/))
- 38 district homepages `https://<district>.nic.in/` (links to Monday GDP, Ungalai Thedi Ungal Ooril and CM Helpline)
- https://kallakurichi.nic.in/service/public-grievance-processing-service/
- https://chengalpattu.nic.in/about-district/grievance-redressal/
- https://kancheepuram.nic.in/about-district/grievance-redressal/
- https://namakkal.nic.in/service/grievance/
- https://namakkal.grievancecell.org/public_complaint_register.php?QRID=1
- https://krishnagiri.nic.in/service-category/public-grievance/
- https://tiruvallur.nic.in/?p=73258
- https://tnega.tn.gov.in/
- https://www.tn.gov.in/grievances.php
- https://www.tn.gov.in/help_desk.php
- https://cmhelpline.tnega.org/portal/en/kb/articles/tamil-nadu-cm-helpline-faqs
- https://pgportal.gov.in/ and https://pgportal.gov.in/Home/Faq
- https://www.tnurbantree.tn.gov.in/
- https://www.tnurbantree.tn.gov.in/list-of-municipality-websites-ulb-locator/
- https://www.tnurbantree.tn.gov.in/municipal-e-mail-ids/
- Corporation sites: https://www.tnurbantree.tn.gov.in/<corp>/ and /city-services-2/ (Avadi, Cuddalore, Dindigul, Erode, Hosur, Kancheepuram, Karaikudi, Karur incl. /contact-us-2/, Kumbakonam, Namakkal, Nagercoil, Pudukottai, Sivakasi, Tambaram, Thanjavur, Thoothukudi, Tirunelveli, Tiruppur, Tiruvannamalai, Vellore)
- https://www.ccmc.gov.in, https://grievance.smartccmc.com/, https://grievance.smartccmc.com/Public/Newgrievance.aspx
- https://www.salemcorporation.gov.in
- https://www.trichycorporation.gov.in
- https://chennaicorporation.gov.in/gcc/
- https://www.dtp.tn.gov.in/project/reports/Public/ContactUs.php
- https://www.tnrd.tn.gov.in/ and https://www.tnrd.tn.gov.in/project/grievance/rd_panchayatraj_grievance_readdressal_format.php
- https://www.punal.tn.gov.in/index.html
- https://www.tnpdcl.org/
- https://cmwssb.tn.gov.in/
- https://www.tnhighways.tn.gov.in/
- https://tnhealth.tn.gov.in/
- https://ahd.tn.gov.in/
- https://consumer.tn.gov.in/
- https://www.tnpcb.gov.in/helpdesk.php
- https://www.tnstc.in/inner_pages_2024/suggestions.html
- https://mtcbus.tn.gov.in/
- https://www.forests.tn.gov.in/
- Failed or unreachable on 2026-11-29: https://gdp.tn.gov.in/, http://cmcell.tn.gov.in/, https://gccservices.in/pgr/, https://www.tnpds.gov.in/ (bot check), https://www.nfsa.gov.in/State/TN (expired certificate), https://www.wrd.tn.gov.in/ (TLS), https://cra.tn.gov.in/cm_redress.php (404), https://chennaicorporation.gov.in/gcc/complaints/index.htm (404), https://maduraicorporation.co.in/ (empty index)
- Earlier repo evidence reused and marked as such: `docs/TN_CIVIC_PORTALS.md`, `docs/DESIGN_TERMINOLOGY_AND_PORTAL_ACCESS_MATRIX.md` (2026-11-26), `data/civic/tn_public_catalog.json` (2026-11-28)
