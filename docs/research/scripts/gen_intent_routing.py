import json, sys

S = {
 "gcc_erp": "https://erp.chennaicorporation.gov.in/pgr/citizen/BeforeReg.do",
 "gcc_pgrs": "https://gccservices.in/pgr/registercomplaints",
 "ccmc": "https://grievance.smartccmc.com/Public/Newgrievance.aspx",
 "tnpcb": "https://tnpcb.gov.in/olgprs/",
 "tnpcb_help": "https://www.tnpcb.gov.in/helpdesk.php",
 "punal": "https://punal.tn.gov.in",
 "energy_pn": "https://cms.tn.gov.in/cms_migrated/document/docfiles/energy_e_pn_2024_25.pdf",
 "minnagam_wa": "https://www.dtnext.in/news/tamilnadu/tneb-launches-24x7-whatsapp-chatbot-for-power-plaints",
 "cm_faq": "https://cmhelpline.tnega.org/portal/en/kb/articles/tamil-nadu-cm-helpline-faqs",
 "cm_about": "https://cmhelpline.tnega.org/portal/en/kb/articles/about-us",
 "cpgrams": "https://pgportal.gov.in/Home/Faq",
 "tnpds": "https://www.tnpds.gov.in/pages/complaint.xhtml",
 "cmwssb": "https://cmwssb.tn.gov.in/node/106",
 "cmwssb_gms": "https://cms-cmwssb.tn.gov.in/",
 "saalai": "https://apps.apple.com/in/app/namma-saalai/id6449730083",
 "nhai": "https://www.pib.gov.in/PressReleasePage.aspx?PRID=1945405",
 "gdp": "https://kallakurichi.nic.in/service/public-grievance-processing-service/",
 "mtc": "https://www.dtnext.in/news/chennai/mtc-launches-whatsapp-chatbot-service-for-quality-of-service-for-passengers-822180",
 "tnstc": "https://www.tnstc.in/inner_pages_2024/suggestions.html",
 "sdma": "https://www.tnsdma.tn.gov.in/app/webroot/img/2022/DisasterTelephoneBook_2023.pdf",
}

AREAS = ["gcc", "corporation", "municipality", "town_panchayat", "village_panchayat"]

def r(area, dept, ch): return {"area_type": area, "department": dept, "channels": ch}
def allareas(dept, ch): return [r(a, dept, ch) for a in AREAS]
def ask(slot, req, q): return {"slot": slot, "required_for": req, "question_intent": q}

LOC = ask("location", ["*"], "Where exactly? Landmark / street / area (GIS resolves ward/zone; ask landmark disambiguation only if multi-ward)")
DETAIL = ask("issue_detail", ["*"], "What is the problem and since when (days)?")
CONSENT = ask("contact_consent", ["gcc_pgrs","ccmc_grievance","tnpcb_olgprs","cm_helpline_1100","cmwssb_gms","twad_punal","tnpds"], "Is it OK to share your mobile with the department? The portal will send the OTP to you (agent never reads or stores it)")

intents = [
 {"intent":"streetlight_out","keywords_ta_en":["streetlight","street light","light eriyala","vilakku","தெருவிளக்கு","விளக்கு எரியல","dark spot"],"p0":False,
  "routes":[r("gcc","GCC Electrical Dept",["gcc_pgrs:Street Light>Non burning of Street lights","gcc_1913","gcc_whatsapp"]),
            r("corporation","Corporation Engineering/Electrical",["ccmc_grievance:Street Light Related","ccmc_whatsapp","cm_helpline_1100"]),
            r("municipality","Municipal Engineer",["cm_helpline_1100"]),
            r("town_panchayat","Town Panchayat Executive Officer (UNCONFIRMED)",["cm_helpline_1100"]),
            r("village_panchayat","Village Panchayat / BDO (UNCONFIRMED)",["cm_helpline_1100","district_gdp"])],
  "ask":[LOC,DETAIL,ask("pole_count_or_id",[],"How many lights are out? Pole number if visible (optional)"),CONSENT]},
 {"intent":"live_wire_fallen_pole","keywords_ta_en":["live wire","wire keezha","current wire","spark","shock","pole vizhundhuchu","transformer","மின் கம்பி","மின்கம்பம்","தீப்பொறி"],"p0":True,
  "routes":allareas("TNPDCL (distribution); +GCC Electrical if streetlight pole in Chennai",["tnpdcl_minnagam","emergency_112_if_injury","gcc_pgrs:Street Light>Electric shock due to street light|Damage to the Electric pole (gcc only)","gcc_pgrs:Flood>EB wire cut/Spark seen (gcc, monsoon)"]),
  "ask":[LOC,ask("hazard_state",["tnpdcl_minnagam"],"Is the wire on the ground / sparking? Is anyone hurt? (hurt -> 112 first)"),ask("nearest_sc_number",[],"Only if Minnagam asks: a nearby service connection number")]},
 {"intent":"electricity_outage_voltage_meter_bill","keywords_ta_en":["current illa","power cut","EB","low voltage","meter","bill adhigam","கரண்ட் இல்ல","மின்சாரம்","மீட்டர்"],"p0":False,
  "routes":allareas("TNPDCL",["tnpdcl_minnagam","tnpdcl_ccms","tnpdcl_cgrf (escalation)"]),
  "ask":[LOC,DETAIL,ask("sc_number",["tnpdcl_minnagam","tnpdcl_ccms"],"Service connection number from your EB bill (PII, case-only) or registered mobile"),ask("scope",[],"Only your house or the whole street?")]},
 {"intent":"garbage_not_collected","keywords_ta_en":["kuppai","garbage","bin","kuppai thotti","edukkala","overflow","குப்பை","குப்பைத் தொட்டி"],"p0":False,
  "routes":[r("gcc","GCC Solid Waste Management",["gcc_pgrs:Garbage>Removal of Garbage|Overflowing of Garbage Bin|Absenteeism of Door to door garbage Collector","gcc_1913","gcc_whatsapp"]),
            r("corporation","Corporation Health/SWM",["ccmc_grievance:Garbage|Solid Waste Management","ccmc_whatsapp","cm_helpline_1100"]),
            r("municipality","Sanitary Inspector",["cm_helpline_1100"]),r("town_panchayat","Town Panchayat (UNCONFIRMED)",["cm_helpline_1100"]),r("village_panchayat","Village Panchayat (UNCONFIRMED)",["cm_helpline_1100"])],
  "ask":[LOC,ask("garbage_kind",["gcc_pgrs","ccmc_grievance"],"Door-to-door pickup missed, or public bin overflowing?"),ask("days_missed",[],"For how many days?"),CONSENT]},
 {"intent":"drainage_sewage_overflow","keywords_ta_en":["saakkadai","sakadai","sewage","drainage","manhole","UGD","pongudhu","சாக்கடை","கழிவுநீர்"],"p0":False,
  "routes":[r("gcc","CMWSSB (sewer) / GCC Storm Water Drain (rain drains)",["cmwssb_gms","cmwssb_1916","cmwssb_whatsapp","gcc_pgrs:Water Stagnation>Repairs to Storm Water Drain|Obstruction of Water Flow","gcc_pgrs:Public Health>Illegal Draining of Sewage to SWD / Open Site"]),
            r("corporation","Corporation Engineering (UGD)",["ccmc_grievance:UGD connection and Maintenance|Drain","cm_helpline_1100"]),
            r("municipality","Municipal Engineer / Sanitary Inspector",["cm_helpline_1100"]),r("town_panchayat","Town Panchayat (UNCONFIRMED)",["cm_helpline_1100"]),r("village_panchayat","Village Panchayat (UNCONFIRMED)",["cm_helpline_1100"])],
  "ask":[LOC,ask("drain_kind",["gcc"],"Is it sewage (toilet waste) or rainwater drain? (decides CMWSSB vs GCC)"),ask("entering_homes",[],"Is it entering homes?"),DETAIL,CONSENT]},
 {"intent":"drinking_water_supply","keywords_ta_en":["kudineer","thanni varala","water illa","pressure kammi","kalangal","smell","pipe leak","குடிநீர்","தண்ணி"],"p0":False,
  "routes":[r("gcc","CMWSSB",["cmwssb_gms","cmwssb_1916","cmwssb_whatsapp"]),
            r("corporation","Corporation Water / TWAD via PUNAL",["ccmc_grievance:Drinking water supply|Drinking water contamination|Water Supply Leakage Repairs","twad_punal"]),
            r("municipality","Municipality / TWAD via PUNAL",["twad_punal"]),r("town_panchayat","Town Panchayat / TWAD via PUNAL",["twad_punal"]),r("village_panchayat","Village Panchayat / TWAD CWSS via PUNAL",["twad_punal"])],
  "ask":[LOC,ask("water_problem",["cmwssb_gms","twad_punal","ccmc_grievance"],"No water, low pressure, or dirty/smelly water?"),ask("since_days",["cmwssb_gms"],"Since how many days?"),ask("consumer_no",[],"CMWSSB consumer/CMC number only for consumer complaints (PII)"),CONSENT]},
 {"intent":"road_damage_pothole","keywords_ta_en":["pothole","kuzhi","road damage","road odanjiruku","patch","குழி","சாலை"],"p0":False,
  "routes":[r("gcc","GCC Roads (interior/bus route) | TN Highways (SH) | NHAI (NH)",["gcc_pgrs:Road and Footpath>Pot hole fill up / Repairs to the damaged surface","namma_saalai (SH only)","nhai_1033 (NH)"]),
            r("corporation","Corporation Engineering | SH | NH",["ccmc_grievance:Maintenance/Repairs Of Roads","namma_saalai","nhai_1033"]),
            r("municipality","Municipal Engineer | SH | NH",["cm_helpline_1100","namma_saalai","nhai_1033"]),
            r("town_panchayat","Town Panchayat | SH | NH",["cm_helpline_1100","namma_saalai","nhai_1033"]),
            r("village_panchayat","Panchayat/BDO | SH | NH",["cm_helpline_1100","namma_saalai","nhai_1033"])],
  "ask":[LOC,ask("road_class",["namma_saalai","nhai_1033"],"Which road - main highway or street? (GIS road class decides owner)"),ask("hazard",[],"How big / is it causing accidents?"),CONSENT]},
 {"intent":"stray_animals","keywords_ta_en":["naai","naaya","stray dog","maadu","cattle","panni","kadichiduchu","நாய்","மாடு"],"p0":False,
  "routes":[r("gcc","GCC Public Health / Veterinary",["gcc_pgrs:Public Health>Street Dogs|Stray Cattle|Stray Pigs|Death of Stray Animals"]),
            r("corporation","Corporation Health",["ccmc_grievance:Stray Dog Nuisance|Animal nuisance"]),
            r("municipality","Municipality (UNCONFIRMED)",["cm_helpline_1100"]),r("town_panchayat","Town Panchayat (UNCONFIRMED)",["cm_helpline_1100"]),r("village_panchayat","Village Panchayat (UNCONFIRMED)",["cm_helpline_1100"])],
  "ask":[LOC,ask("animal",["gcc_pgrs"],"Dogs, cattle or pigs?"),ask("bite_incident",[],"Has anyone been bitten? (yes -> health urgency)"),CONSENT]},
 {"intent":"mosquito_public_health","keywords_ta_en":["kosu","mosquito","dengue","fever","malaria","கொசு","டெங்கு"],"p0":False,
  "routes":[r("gcc","GCC Public Health",["gcc_pgrs:Public Health>Mosquito Menace|Public Health / Dengue / Malaria / Gastro Enteritis"]),
            r("corporation","Corporation Health",["ccmc_grievance:Mosquito minace|Health Department - Others"]),
            r("municipality","Sanitary Inspector",["cm_helpline_1100"]),r("town_panchayat","Town Panchayat (UNCONFIRMED)",["cm_helpline_1100"]),r("village_panchayat","Health Dept / PHC (UNCONFIRMED)",["cm_helpline_1100"])],
  "ask":[LOC,ask("kind",["gcc_pgrs"],"Mosquito nuisance, or fever/dengue cases?"),ask("stagnant_water_nearby",[],"Is there stagnant water nearby?"),CONSENT]},
 {"intent":"ration_shop_pds","keywords_ta_en":["ration","arisi","rice","sugar","fingerprint","kadai moodi","tnpds","ரேஷன்","நியாய விலைக் கடை"],"p0":False,
  "routes":allareas("Civil Supplies & Consumer Protection (TNPDS) / District Supply Officer",["tnpds","tnpds_1967","cm_helpline_1100"]),
  "ask":[ask("shop_identity",["tnpds"],"Which ration shop? Shop number or village/area name"),ask("pds_issue",["tnpds"],"Items not given, short weight, shop closed, or fingerprint problem?"),ask("card_number",[],"Ration card number ONLY if the issue is about your card (PII)"),CONSENT]},
 {"intent":"encroachment","keywords_ta_en":["encroachment","aakramippu","footpath kadai","occupy","ஆக்கிரமிப்பு"],"p0":False,
  "routes":[r("gcc","GCC (public property/footpath) | NHAI (NH)",["gcc_pgrs:General>Encroachment on the Public Property","gcc_pgrs:Road and Footpath>Removal of Shops in the Footpath","nhai_1033"]),
            r("corporation","Corporation Town Planning",["ccmc_grievance:Encroachment"]),
            r("municipality","Municipality (UNCONFIRMED)",["cm_helpline_1100"]),r("town_panchayat","Town Panchayat (UNCONFIRMED)",["cm_helpline_1100"]),r("village_panchayat","Revenue (Tahsildar) / BDO (UNCONFIRMED)",["district_gdp","cm_helpline_1100"])],
  "ask":[LOC,ask("encroached_on",[],"Footpath, road, or water body/government land? (decides owner)"),CONSENT]},
 {"intent":"fallen_dangerous_tree","keywords_ta_en":["maram vizhundhuchu","tree fallen","branch","maram","மரம்"],"p0":False,
  "routes":[r("gcc","GCC Parks",["gcc_pgrs:Park and Playground>Removal of Fallen Trees|Tree Pruning|Obstruction of Trees","tnpdcl_minnagam (if on wires)"]),
            r("corporation","Corporation Parks/Engineering",["ccmc_grievance:Park Maintenance|Engineering Works - Others","tnpdcl_minnagam (if on wires)"]),
            r("municipality","Municipality",["cm_helpline_1100","emergency_1077 (storm)"]),r("town_panchayat","Town Panchayat",["cm_helpline_1100","emergency_1077 (storm)"]),r("village_panchayat","Village Panchayat",["cm_helpline_1100","emergency_1077 (storm)"])],
  "ask":[LOC,ask("blocking",[],"Is it blocking the road? Is it on electric wires? (wires -> P0 live_wire)")],
  "p0_if":"tree on wires or blocking a road"},
 {"intent":"illegal_construction","keywords_ta_en":["illegal construction","permission illama","building violation","அனுமதியற்ற கட்டடம்"],"p0":False,
  "routes":[r("gcc","GCC Building / CMDA (UNCONFIRMED)",["gcc_pgrs:Building Plan Permission>Unauthorized / Illegal Construction|Violation of DCR/Building By laws"]),
            r("corporation","Corporation Town Planning",["ccmc_grievance:Unauthorised Construction"]),
            r("municipality","Town Planning Officer",["cm_helpline_1100"]),r("town_panchayat","Town Panchayat / DTCP (UNCONFIRMED)",["cm_helpline_1100"]),r("village_panchayat","Village Panchayat / DTCP (UNCONFIRMED)",["cm_helpline_1100"])],
  "ask":[LOC,ask("site_identity",[],"Which building - door number or landmark? (do not name private persons)"),CONSENT]},
 {"intent":"bus_service","keywords_ta_en":["bus","MTC","TNSTC","bus nikkala","stop skip","conductor","driver","பேருந்து"],"p0":False,
  "routes":[r("gcc","MTC",["mtc_149","mtc_whatsapp (press-sourced)"])]+[r(a,"TNSTC (regional)",["tnstc_email","mtc_149 (state transport toll-free)"]) for a in AREAS[1:]],
  "ask":[ask("operator",["*"],"City MTC bus or TNSTC town/mofussil bus?"),ask("bus_or_route_no",["*"],"Bus number or route number?"),ask("when_where",["*"],"When and at which stop?")]},
 {"intent":"pollution_burning","keywords_ta_en":["pugai","smoke","kuppai erikkiranga","burning","factory","noise","satham","pollution","புகை","மாசு"],"p0":False,
  "routes":[r("gcc","TNPCB / GCC SWM",["tnpcb_olgprs","tnpcb_email","gcc_pgrs:Garbage>Burning of Garbage","gcc_pgrs:Air Quality>Air Quality"])]+[r(a,"TNPCB / local body",["tnpcb_olgprs","tnpcb_email","cm_helpline_1100"]) for a in AREAS[1:]],
  "ask":[LOC,ask("pollution_type",["tnpcb_olgprs"],"Smoke, garbage burning, factory effluent, or noise? (maps to TNPCB type)"),ask("source",[],"What is the source?"),ask("taluk_village",["tnpcb_olgprs"],"Taluk/village (derive from GIS; ask only if unresolved)"),CONSENT]},
 {"intent":"public_toilet","keywords_ta_en":["toilet","kazhivarai","public toilet","moodi irukku","கழிவறை"],"p0":False,
  "routes":[r("gcc","GCC Public Health",["gcc_pgrs:Public Toilet>Toilets not in use/ closed|Cleanliness/ water supply in toilets|Broken sinks, toilets or urinals and doors"]),
            r("corporation","Corporation",["ccmc_grievance:Toilet Maintenance|Toilet - Sanitation|Pay and Use Toilet"]),
            r("municipality","Municipality",["cm_helpline_1100"]),r("town_panchayat","Town Panchayat",["cm_helpline_1100"]),r("village_panchayat","Village Panchayat",["cm_helpline_1100"])],
  "ask":[LOC,ask("toilet_issue",["gcc_pgrs"],"Closed, dirty, no water, or no light?"),CONSENT]},
 {"intent":"water_logging_flood","keywords_ta_en":["thanni nikkudhu","water logging","flood","mazhai thanni","veettukulla thanni","வெள்ளம்","மழைநீர் தேக்கம்"],"p0":False,
  "routes":[r("gcc","GCC Storm Water Drain / Flood control",["gcc_pgrs:Water Stagnation>Stagnation of Water","gcc_pgrs:Flood>Water entering Home/Shop|Trap at home/ any place|EB wire cut/Spark seen","emergency_1070"]),
            r("corporation","Corporation",["ccmc_grievance:Flood Management","emergency_1077"]),
            r("municipality","Municipality / District EOC",["emergency_1077","cm_helpline_1100"]),r("town_panchayat","District EOC",["emergency_1077","cm_helpline_1100"]),r("village_panchayat","District EOC",["emergency_1077","cm_helpline_1100"])],
  "ask":[LOC,ask("inside_home_or_trapped",["*"],"Is water entering the house? Is anyone trapped? Wire in water? (any yes -> P0)")],
  "p0_if":"water entering home, person trapped, or wire in water"},
]

def f(name, req, kind, opts, pii, src): return {"name":name,"required":req,"kind":kind,"options":opts,"pii":pii,"source_url":S[src]}

GCC_CATS = ["Street Light","Park and Playground","Public Toilet","Building Plan Permission","Tax and Licence","Voter ID","Garbage","General","Public Health","Road and Footpath","Water Stagnation","Air Quality","Storm Water Drains","Flood","MEGA STREETS - PLANNING PHASE","MEGA STREETS - OPERATION PHASE","MEGA STREETS - CONSTRUCTION PHASE"]
CCMC_CATS = ["Pension","Family Pension","DCRG Commutation Santioned Details","Court Case - Zone Wise","Court Cases - Head Quarter","Appointment and Postings","Education (Establishments) - Higher Secondary","Education (Establishments) Elementary","Education (Establishments) Middle","Election Regards","VoterID Card","Online Payment/Receipt","Web site issues","Street Light Related","Drinking water contamination","Drinking water supply","Water Charge","Water Connection","Water Supply Leakage Repairs","Borewell and Well Water Supply","Building Application","Building plan Renewal","Building Planning Permission","Building Plans Verification","Bus Shelter","Delimitation","Encroachment","Hoarding Removal","Petty Shop","Reserve Site","Survey","Town Planning - Others","Unauthorised Construction","Basic Amenities","Petitions","Buliding Debris","Burial Ground and Electrical Crematorium Maintenance","Bus Stand Maintenance","Culvert","Desiliting of Drain/Canal","Engineering Works - Others","Flood Management","Foot Path","Lake - Works","Maintenance/Repairs Of Roads","Park Maintenance","Speed Breaker","Storm Water Drain Construction","Toilet Maintenance","UGD connection and Maintenance","Appointments and Postings – Compassionate Appointments","Complaints on Official/Staff","Staff - Others","Staff - Promotion request","Staff - Senoirity","Staff - Transfer request","Birth and Death","Compost Yard Related Issues","D and O Trade Details","Dr.Muthulakshmi Reddy Maternity Benefit Scheme","Drain","Garbage","Health Department - Others","Lake - Sanitation","Mosquito minace","Park - Sanitation","Solid Waste Management","Toilet - Sanitation","Name Correction","Name Transfer","New Assessments","Parking Charges","Pay and Use Toilet","Professional Tax","Property Tax","Revenue - Others","Vacant Land Tax","Water Tax","Smart City Related","Animal nuisance","Stray Dog Nuisance"]
TNPCB_TYPES = ["WATER POLLUTION","AIR POLLUTION","BIOMEDICAL WASTE","HAZARDOUS WASTE","MUNICIPAL SOLID WASTE","OTHER WASTE","AIR & WATER POLLUTION","NOISE POLLUTION","OTHERS"]
TN_DISTRICTS = ["ARIYALUR","CHENNAI","COIMBATORE","CUDDALORE","DHARMAPURI","DINDIGUL","ERODE","KANCHEEPURAM","KANYAKUMARI","KARUR","KRISHNAGIRI","MADURAI","NAGAPATTINAM","NAMAKKAL","PERAMBALUR","PUDUKKOTTAI","RAMANATHAPURAM","SALEM","SIVAGANGAI","THANJAVUR","THE NILGIRIS","THENI","TIRUCHIRAPPALLI","THIRUVARUR","THOOTHUKKUDI","TIRUNELVELI","TIRUPPUR","TIRUVALLUR","TIRUVANNAMALAI","VELLORE","VILLUPURAM","VIRUDHUNAGAR","CHENGALPATTU","TENKASI","KALLAKURICHI","THIRUPATHUR","RANIPET","MAYILADUTHURAI"]

channel_contracts = [
 {"channel_id":"gcc_pgrs","verified":"repo 2026-11-28 field ids; category labels from ERP list 2026-11-29; live PGRS dropdown NOT confirmed","fields":[
   f("share_mobile",None,"choice",["Yes","No"],False,"gcc_pgrs"),f("mobile",None,"tel",None,True,"gcc_pgrs"),f("mobile_otp",None,"verify_portal",None,True,"gcc_pgrs"),
   f("share_email",None,"choice",["Yes","No"],False,"gcc_pgrs"),f("email",None,"email",None,True,"gcc_pgrs"),f("name",None,"text",None,True,"gcc_pgrs"),
   f("gender",True,"choice",["Male","Female","Transgender"],True,"gcc_pgrs"),f("location_search",None,"text(min5)",None,False,"gcc_pgrs"),
   f("street",None,"dynamic_choice",None,False,"gcc_pgrs"),f("landmark",None,"text",None,False,"gcc_pgrs"),f("latitude",None,"geo",None,False,"gcc_pgrs"),f("longitude",None,"geo",None,False,"gcc_pgrs"),
   f("category",None,"dynamic_choice",GCC_CATS,False,"gcc_erp"),f("subcategory",None,"dynamic_choice",None,False,"gcc_erp"),
   f("description",None,"text(max400)",None,False,"gcc_pgrs"),f("photo",None,"file(image/*,<1MB)",None,False,"gcc_pgrs")]},
 {"channel_id":"gcc_erp_legacy","verified":"2026-11-29 visible markers","fields":[
   f("mobile",True,"tel",None,True,"gcc_erp"),f("otp",None,"verify_portal",None,True,"gcc_erp"),f("name",True,"text",None,True,"gcc_erp"),f("gender",None,"choice",None,True,"gcc_erp"),
   f("street_address",True,"text",None,True,"gcc_erp"),f("pin_code",None,"text",None,True,"gcc_erp"),f("email",None,"email",None,True,"gcc_erp"),
   f("area",True,"dynamic_choice","~290 locality names (see md §2.2)",False,"gcc_erp"),f("locality",True,"dynamic_choice",None,False,"gcc_erp"),f("street",True,"dynamic_choice",None,False,"gcc_erp"),
   f("specific_location",None,"text",None,False,"gcc_erp"),f("complaint_types",True,"dynamic_choice",GCC_CATS,False,"gcc_erp"),f("title",True,"text",None,False,"gcc_erp"),
   f("assessment_number",True,"text",None,True,"gcc_erp"),f("description",True,"text(max400)",None,False,"gcc_erp"),f("social_link",None,"url",None,False,"gcc_erp"),
   f("file",None,"file(photo/video)",None,False,"gcc_erp"),f("anonymous",True,"choice",None,False,"gcc_erp")]},
 {"channel_id":"ccmc_grievance","verified":"2026-11-29","fields":[
   f("mobile",True,"tel",None,True,"ccmc"),f("name",True,"text",None,True,"ccmc"),f("email",False,"email",None,True,"ccmc"),f("otp",None,"verify_portal",None,True,"ccmc"),
   f("communication_address",True,"text",None,True,"ccmc"),f("locality",True,"dynamic_choice+text",None,False,"ccmc"),f("ward",True,"dynamic_choice",None,False,"ccmc"),f("zone",True,"dynamic_choice",None,False,"ccmc"),
   f("door_no",True,"text",None,True,"ccmc"),f("address",True,"text",None,True,"ccmc"),f("assessment_no",False,"text",None,True,"ccmc"),
   f("complaint_category",True,"dynamic_choice",CCMC_CATS,False,"ccmc"),f("description_ta",False,"text",None,False,"ccmc"),f("description_en",True,"text",None,False,"ccmc"),
   f("attachments_1_to_4",False,"file(pdf/png/jpeg/jpg,<2MB each)",None,False,"ccmc"),f("captcha",True,"verify_citizen",None,False,"ccmc")]},
 {"channel_id":"ccmc_whatsapp","verified":"2026-11-29 (free text: grievance details, area details, name, email; optional photo) wa:8190000200 / commr.coimbatore@tn.gov.in","fields":[
   f("grievance_details",True,"text",None,False,"ccmc"),f("area_details",True,"text",None,False,"ccmc"),f("name",True,"text",None,True,"ccmc"),f("email",False,"email",None,True,"ccmc"),f("photo",False,"file",None,False,"ccmc")]},
 {"channel_id":"tnpcb_olgprs","verified":"2026-11-29","fields":[
   f("latitude",False,"geo",None,False,"tnpcb"),f("longitude",False,"geo",None,False,"tnpcb"),f("name",True,"text",None,True,"tnpcb"),f("mobile",True,"tel",None,True,"tnpcb"),
   f("email",False,"email",None,True,"tnpcb"),f("address",True,"text",None,True,"tnpcb"),f("zip_code",True,"text",None,True,"tnpcb"),f("otp",True,"verify_portal",None,True,"tnpcb"),
   f("complaint_type",True,"choice",TNPCB_TYPES,False,"tnpcb"),f("district",True,"choice",TN_DISTRICTS,False,"tnpcb"),f("taluk",True,"dynamic_choice",None,False,"tnpcb"),f("village",True,"dynamic_choice",None,False,"tnpcb"),
   f("complaint_text",True,"text",None,False,"tnpcb"),f("file1",False,"file(pdf/doc; no dot/space in name)",None,False,"tnpcb"),f("file2",False,"file(pdf/doc)",None,False,"tnpcb")]},
 {"channel_id":"tnpcb_email","verified":"2026-11-29 complaint@tnpcb.gov.in; toll-free 1800-425-6750; no template published","fields":[f("free_text",True,"text",None,False,"tnpcb_help")]},
 {"channel_id":"cm_helpline_1100","verified":"2026-11-29 FAQ only; post-login fields UNCONFIRMED","fields":[
   f("mobile_or_email_login",True,"tel/email",None,True,"cm_faq"),f("otp",True,"verify_portal",None,True,"cm_faq"),f("department",None,"dynamic_choice",["Other Petitions (fallback)"],False,"cm_faq"),
   f("description",None,"text(ta/en)",None,False,"cm_faq"),f("attachments",False,"file(docs/photos/videos, <=20MB total)",None,False,"cm_faq")]},
 {"channel_id":"cmwssb_gms","verified":"repo 2026-11-26 Angular extraction; NOT revalidated (app shell 2026-11-29)","fields":[
   f("complaintType",None,"choice",["Public Complaint","Consumer Complaint"],False,"cmwssb_gms"),f("complMobNo",None,"tel",None,True,"cmwssb_gms"),f("captcha",None,"verify_citizen",None,False,"cmwssb_gms"),f("otp",None,"verify_portal",None,True,"cmwssb_gms"),
   f("complName",None,"text",None,True,"cmwssb_gms"),f("complDoorNo",None,"text",None,True,"cmwssb_gms"),f("complAreaName",None,"dynamic_choice",None,False,"cmwssb_gms"),
   f("depoStationCode",None,"dynamic_choice",None,False,"cmwssb_gms"),f("localityDtlsCode",None,"dynamic_choice",None,False,"cmwssb_gms"),f("streetDtlsCode",None,"dynamic_choice",None,False,"cmwssb_gms"),
   f("ccId",None,"dynamic_choice",None,False,"cmwssb_gms"),f("cscId",None,"dynamic_choice",None,False,"cmwssb_gms"),f("probDurationDays",None,"number",None,False,"cmwssb_gms"),
   f("complRemarks",None,"text(max200)",None,False,"cmwssb_gms"),f("complFile",None,"file(<5MB)",None,False,"cmwssb_gms"),f("cmc_consumer_no",None,"text",None,True,"cmwssb")]},
 {"channel_id":"twad_punal","verified":"2026-11-29 landing page; form fields from repo 2026-11-26 NOT revalidated","fields":[
   f("mobile",True,"tel",None,True,"punal"),f("otp",True,"verify_portal",None,True,"punal"),f("district",None,"dynamic_choice",None,False,"punal"),
   f("local_body_type",None,"choice",["Corporation","Municipality","Town Panchayat","Village Panchayat","TWAD CWSS"],False,"punal"),
   f("block_or_ward",None,"dynamic_choice",None,False,"punal"),f("street_or_habitation",None,"dynamic_choice",None,False,"punal"),f("category",None,"dynamic_choice",None,False,"punal"),
   f("description",True,"text",None,False,"punal"),f("photo",None,"file",None,False,"punal")]},
 {"channel_id":"tnpdcl_minnagam","verified":"2026-11-29 policy note (37 types) + press (WhatsApp bot)","fields":[
   f("mobile_or_sc_number",True,"tel/text",None,True,"minnagam_wa"),f("district",None,"text",None,False,"minnagam_wa"),f("locality",None,"text",None,False,"minnagam_wa"),
   f("problem_type",True,"choice","37 types, list not public",False,"energy_pn"),f("photo",False,"file",None,False,"minnagam_wa")]},
 {"channel_id":"tnpdcl_ccms","verified":"repo gate only","fields":[f("mobile",True,"tel",None,True,"energy_pn"),f("captcha",True,"verify_citizen",None,False,"energy_pn"),f("otp",True,"verify_portal",None,True,"energy_pn")]},
 {"channel_id":"tnpds","verified":"repo 2026-11-26; site bot-protected 2026-11-29 (not bypassed)","fields":[
   f("name",None,"text",None,True,"tnpds"),f("mobileNumber",True,"tel",None,True,"tnpds"),f("otp",True,"verify_portal",None,True,"tnpds"),f("email",None,"email",None,True,"tnpds"),
   f("classification",None,"dynamic_choice",None,False,"tnpds"),f("problemDescription",None,"text(max1000)",None,False,"tnpds")]},
 {"channel_id":"namma_saalai","verified":"2026-11-29 App Store listing","fields":[
   f("photo",True,"file(camera)",None,False,"saalai"),f("precise_location",True,"geo(must be on State Highway)",None,False,"saalai"),f("name",None,"text",None,True,"saalai"),f("phone",None,"tel",None,True,"saalai"),f("email",None,"email",None,True,"saalai")]},
 {"channel_id":"nhai_1033","verified":"2026-11-29 PIB release","fields":[
   f("category",True,"choice",["highway or toll plaza operation","potholes and maintenance","unauthorized occupation","safety hazards"],False,"nhai"),f("geo_tagged_photo_or_video",None,"file",None,False,"nhai")]},
 {"channel_id":"cpgrams","verified":"2026-11-29 FAQ (exclusions, routing to state); form fields UNCONFIRMED","fields":[
   f("registration_login",True,"account",None,True,"cpgrams"),f("ministry_or_state_department",True,"dynamic_choice",None,False,"cpgrams"),f("description",True,"text",None,False,"cpgrams"),f("attachment",False,"file(pdf)",None,False,"cpgrams")]},
 {"channel_id":"district_gdp","verified":"2026-11-29 district guidance only (gdp.tn.gov.in unreachable)","fields":[f("mobile",True,"tel",None,True,"gdp"),f("petition_text",None,"text",None,False,"gdp")]},
 {"channel_id":"mtc_149","verified":"press only","fields":[f("bus_or_route_no",None,"text",None,False,"mtc"),f("time_and_stop",None,"text",None,False,"mtc")]},
 {"channel_id":"tnstc_email","verified":"2026-11-29 commercial@tnstc.org (labelled suggestions)","fields":[f("free_text",True,"text",None,False,"tnstc")]},
 {"channel_id":"emergency_1070_1077","verified":"TNSDMA 2023 directory (search snippet)","fields":[f("voice_call",True,"phone",None,False,"sdma")]},
]

out = {"schema_version":1,"reviewed_on":"2026-11-29","note":"Draft. Channel strings 'id:Category>Subcategory' use verbatim GCC ERP / CCMC labels. required: true=marked mandatory, false=marked optional, null=unverified. verify_portal fields are never handled by the agent (I1).","intents":intents,"channel_contracts":channel_contracts}
json.dump(out, open(sys.argv[1],"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(intents), len(channel_contracts))
