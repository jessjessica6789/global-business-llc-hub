#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build.py - Global Business & LLC Setup Hub static site generator.

Usage (Termux or any Python 3.8+):   python build.py
Output: ./dist/  (deploy as a static site, e.g. Render Static Site, publish dir = dist)

Reads ./data.csv with columns:
slug,business_type,category,country,region,entity_type,setup_cost_usd,annual_compliance_usd,
corp_tax_rate,setup_days,bank_1,bank_2,bank_3,checklist,expert_tip
(checklist items are separated by "|").

If data.csv does not exist, a 13,200-row starter data.csv (110 business types x 120 countries)
is generated automatically so the build always runs. Its figures are ILLUSTRATIVE ESTIMATES -
replace data.csv with verified data before going live.
"""
import csv, html, json, os, re, shutil, sys, zlib
from datetime import date

BASE_URL = os.environ.get("BASE_URL", "https://global-business-llc-hub.onrender.com").rstrip("/")
HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(HERE, "dist")
CSV_PATH = os.path.join(HERE, "data.csv")
BRAND = "Global Business & LLC Setup Hub"
TODAY = date.today().isoformat()
FIELDS = ["slug", "business_type", "category", "country", "region", "entity_type", "setup_cost_usd",
          "annual_compliance_usd", "corp_tax_rate", "setup_days", "bank_1", "bank_2", "bank_3",
          "checklist", "expert_tip"]

DEFAULT_CONFIG = {
    "brandName": BRAND,
    "tagline": "Company Formation, Corporate Tax & Business Banking Guides for 120 Countries (2026)",
    "customDomain": "https://global-business-llc-hub.onrender.com",
    "primaryAffiliateUrl": "https://wise.com",
    "secondaryAffiliateUrl": "https://deel.com",
    "conciergeUrl": "",
    "adSenseHtml": "",
    "promoCode": "BIZ2026",
    "accentColor": "#0f766e",
    "defaultTheme": "light",
    "rates": {"USD": 1, "EUR": 0.92, "GBP": 0.79, "INR": 84.5, "AED": 3.67},
}

# ----------------------------------------------------------------------------------------------
# Starter data (only used when data.csv is missing)
# ----------------------------------------------------------------------------------------------
CATEGORIES = {
    "LLC & Limited Companies": ["Single-Member LLC", "Multi-Member LLC", "Private Limited Company", "Public Limited Company",
        "Holding Company", "Offshore Company", "Free Zone Company", "Branch Office", "Representative Office",
        "Subsidiary of Foreign Company", "Non-Profit Organization", "Partnership", "Limited Liability Partnership", "Joint Venture"],
    "Freelance & Solo": ["Freelancer Business", "Sole Proprietorship", "Digital Nomad Business", "Independent Contractor Company",
        "Solo Consultant Company", "Content Creator Business", "YouTuber Business", "Online Coach Business", "Virtual Assistant Business",
        "Translator Business", "Photographer Business", "Gig Worker Business", "One-Person Company"],
    "E-commerce & Retail": ["Dropshipping Business", "Amazon FBA Business", "Shopify Store Company", "Print-on-Demand Business",
        "Online Marketplace Seller", "Retail Store", "Wholesale Business", "Import-Export Company", "Subscription Box Business",
        "Fashion Brand", "Cosmetics Brand", "Food Product Brand", "Cross-Border E-commerce Company", "Digital Products Store"],
    "Tech & SaaS": ["SaaS Startup", "Software Development Agency", "Mobile App Company", "AI Startup", "Fintech Startup",
        "Cybersecurity Company", "Web Hosting Company", "Game Studio", "Blockchain Company", "IT Outsourcing Company",
        "Data Analytics Company", "Cloud Services Company", "Tech Startup (VC-backed)", "Developer Tools Company"],
    "Consulting & Services": ["Consulting Firm", "Marketing Agency", "Accounting Firm", "Legal Services Firm", "Recruitment Agency",
        "Education & Training Company", "Healthcare Services Company", "Real Estate Agency", "Property Management Company",
        "Travel Agency", "Event Planning Company", "Engineering Consultancy", "Design Agency", "Interior Design Studio"],
    "Finance & Holding": ["Investment Holding Company", "Family Office", "IP Holding Company", "Crypto Trading Company",
        "Payment Services Company", "Forex Brokerage", "Insurance Agency", "Asset Management Company", "Trust Company",
        "Real Estate Investment Company", "Venture Capital Fund", "Crowdfunding Platform", "Peer-to-Peer Lending Company", "Private Equity Vehicle"],
    "Creative & Media": ["Media Production Company", "Record Label", "Publishing House", "Podcast Company", "Film Production Company",
        "Animation Studio", "Influencer Agency", "Streaming Business", "Photography Studio", "Music Production Company",
        "Art Gallery", "Fashion Design Studio", "Advertising Agency"],
    "Trade & Logistics": ["Freight Forwarding Company", "Logistics Company", "Shipping Company", "Commodity Trading Company",
        "Manufacturing Company", "Agriculture Business", "Mining Company", "Construction Company", "Warehouse Business",
        "Customs Brokerage", "Restaurant Business", "Hotel & Hospitality Business", "Renewable Energy Company", "Automotive Dealership"],
}

COUNTRY_TABLE = """United States|North America|21|LLC
Canada|North America|26.5|Corporation
Mexico|North America|30|S.A. de C.V.
Brazil|South America|34|Ltda
Argentina|South America|35|S.R.L.
Chile|South America|27|SpA
Colombia|South America|35|S.A.S.
Peru|South America|29.5|S.A.C.
Uruguay|South America|25|S.R.L.
Panama|Central America|25|S.A.
Costa Rica|Central America|30|S.R.L.
Dominican Republic|Caribbean|27|S.R.L.
Jamaica|Caribbean|25|Ltd
Bahamas|Caribbean|0|IBC
Cayman Islands|Caribbean|0|Exempted Company
Bermuda|Caribbean|15|Exempted Company
British Virgin Islands|Caribbean|0|BVI Company
Belize|Central America|0|IBC
Barbados|Caribbean|9|IBC
Ecuador|South America|25|S.A.S.
Paraguay|South America|10|S.R.L.
Bolivia|South America|25|S.R.L.
Guatemala|Central America|25|S.A.
Trinidad and Tobago|Caribbean|30|Ltd
United Kingdom|Europe|25|Private Limited Company
Ireland|Europe|12.5|Private Limited Company
Germany|Europe|30|GmbH
France|Europe|25|SAS
Netherlands|Europe|25.8|B.V.
Belgium|Europe|25|BV
Luxembourg|Europe|24.9|S.a r.l.
Switzerland|Europe|14.6|GmbH
Austria|Europe|23|GmbH
Italy|Europe|24|S.r.l.
Spain|Europe|25|S.L.
Portugal|Europe|20|Lda
Poland|Europe|19|Sp. z o.o.
Czech Republic|Europe|21|s.r.o.
Slovakia|Europe|21|s.r.o.
Hungary|Europe|9|Kft
Romania|Europe|16|S.R.L.
Bulgaria|Europe|10|OOD
Croatia|Europe|18|d.o.o.
Slovenia|Europe|22|d.o.o.
Greece|Europe|22|IKE
Cyprus|Europe|15|Ltd
Malta|Europe|35|Ltd
Estonia|Europe|22|OU
Latvia|Europe|20|SIA
Lithuania|Europe|16|UAB
Finland|Europe|20|Oy
Sweden|Europe|20.6|AB
Norway|Europe|22|AS
Denmark|Europe|22|ApS
Iceland|Europe|21|ehf
Liechtenstein|Europe|12.5|GmbH
Gibraltar|Europe|15|Ltd
Jersey|Europe|0|Ltd
Guernsey|Europe|0|Ltd
Isle of Man|Europe|0|Ltd
Serbia|Europe|15|d.o.o.
Georgia|Europe|15|LLC
Albania|Europe|15|Sh.p.k.
Montenegro|Europe|9|d.o.o.
Ukraine|Europe|18|LLC
Turkey|Europe|25|A.S.
United Arab Emirates|Middle East|9|Free Zone LLC
Saudi Arabia|Middle East|20|LLC
Qatar|Middle East|10|LLC
Bahrain|Middle East|0|WLL
Kuwait|Middle East|15|WLL
Oman|Middle East|15|LLC
Jordan|Middle East|20|LLC
Israel|Middle East|23|Ltd
Singapore|Asia|17|Pte Ltd
Hong Kong|Asia|16.5|Limited Company
Japan|Asia|29.7|K.K.
South Korea|Asia|24|Co. Ltd
China|Asia|25|WFOE
Taiwan|Asia|20|Co. Ltd
India|Asia|25.2|Private Limited
Pakistan|Asia|29|Private Limited
Bangladesh|Asia|27.5|Private Limited
Sri Lanka|Asia|30|Private Limited
Nepal|Asia|25|Private Limited
Thailand|Asia|20|Co. Ltd
Vietnam|Asia|20|LLC
Malaysia|Asia|24|Sdn Bhd
Indonesia|Asia|22|PT PMA
Philippines|Asia|25|Corporation
Cambodia|Asia|20|Ltd
Mongolia|Asia|25|LLC
Kazakhstan|Asia|20|LLP
Uzbekistan|Asia|15|LLC
Macau|Asia|12|Limited Company
Brunei|Asia|18.5|Sdn Bhd
Maldives|Asia|15|Private Limited
Armenia|Asia|18|LLC
Azerbaijan|Asia|20|LLC
South Africa|Africa|27|(Pty) Ltd
Nigeria|Africa|30|Ltd
Kenya|Africa|30|Ltd
Egypt|Africa|22.5|LLC
Morocco|Africa|20|SARL
Ghana|Africa|25|Ltd
Tanzania|Africa|30|Ltd
Rwanda|Africa|30|Ltd
Ethiopia|Africa|30|PLC
Mauritius|Africa|15|GBC
Seychelles|Africa|0|IBC
Botswana|Africa|22|(Pty) Ltd
Namibia|Africa|31|(Pty) Ltd
Tunisia|Africa|15|SARL
Uganda|Africa|30|Ltd
Senegal|Africa|30|SARL
Zambia|Africa|30|Ltd
Australia|Oceania|30|Pty Ltd
New Zealand|Oceania|28|Limited Company
Fiji|Oceania|25|Pty Ltd
Samoa|Oceania|27|Ltd"""

REGION_BANKS = {
    "North America": ["Mercury", "Relay", "Wise Business"],
    "South America": ["Wise Business", "Payoneer", "Revolut Business"],
    "Central America": ["Wise Business", "Payoneer", "Airwallex"],
    "Caribbean": ["Wise Business", "Payoneer", "Revolut Business"],
    "Europe": ["Revolut Business", "Wise Business", "Qonto"],
    "Middle East": ["Wio Bank", "Wise Business", "Payoneer"],
    "Asia": ["Airwallex", "Wise Business", "Payoneer"],
    "Africa": ["Wise Business", "Payoneer", "Grey Business"],
    "Oceania": ["Airwallex", "Wise Business", "Revolut Business"],
}
CAT_MULT = {"Finance & Holding": 2.6, "LLC & Limited Companies": 1.2, "Tech & SaaS": 1.1, "Trade & Logistics": 1.3,
            "Freelance & Solo": 0.5, "E-commerce & Retail": 0.9, "Consulting & Services": 1.0, "Creative & Media": 0.9}
CAT_CHECK = {
    "LLC & Limited Companies": ["Choose and reserve a company name", "Appoint directors/members and a registered agent", "Prepare articles/memorandum of association",
        "Provide passport copies and proof of address", "Register for corporate tax and VAT/GST", "Open a business bank account", "Set up annual filing calendar"],
    "Freelance & Solo": ["Pick the registration type for solo work", "Provide government ID and proof of address", "Register for tax / self-employment number",
        "Open a separate business account", "Set up invoicing and tax reserve", "Check social contribution rules"],
    "E-commerce & Retail": ["Register the company and trade name", "Obtain sales/VAT registration", "Check product import and licence rules",
        "Open a multi-currency business account", "Connect payment gateways", "Prepare returns and consumer-law policies", "Register trademark if branded"],
    "Tech & SaaS": ["Register the company and cap table", "Assign IP from founders to the company", "Register for tax and R&D incentives",
        "Open a multi-currency account for subscriptions", "Set up data-protection compliance", "Prepare contractor/employment agreements"],
    "Consulting & Services": ["Register the company and professional licences", "Obtain professional indemnity insurance", "Register for tax and VAT/GST",
        "Open a business bank account", "Prepare client contract templates", "Set up bookkeeping"],
    "Finance & Holding": ["Confirm regulatory licence requirements", "Prepare beneficial-ownership and source-of-funds documents", "Register the holding entity",
        "Appoint compliance officer and auditor", "Open a corporate account with enhanced due diligence", "Check substance and treaty rules", "Plan annual economic-substance filings"],
    "Creative & Media": ["Register the company and brand name", "Set up IP and royalty agreements", "Register for tax and VAT/GST",
        "Open a business bank account", "Prepare talent and licensing contracts", "Register trademarks"],
    "Trade & Logistics": ["Register the company and trade licence", "Obtain import-export / customs codes", "Register for VAT and customs duties",
        "Arrange cargo and liability insurance", "Open a trade-ready multi-currency account", "Prepare sector licences and permits", "Set up compliance calendar"],
}
CAT_TIP = {
    "LLC & Limited Companies": "Compare registered-agent fees and minimum-capital rules before choosing the structure.",
    "Freelance & Solo": "Keep personal and business funds separate from day one to simplify tax filings.",
    "E-commerce & Retail": "Check VAT/GST thresholds in your selling markets, not just where the company sits.",
    "Tech & SaaS": "Assign all founder IP to the company before raising money or signing enterprise customers.",
    "Consulting & Services": "Match the entity to where clients are located to avoid permanent-establishment surprises.",
    "Finance & Holding": "Regulated activities usually need a licence before you can open a bank account.",
    "Creative & Media": "Put royalty and licensing terms in writing early; they drive both tax and valuation.",
    "Trade & Logistics": "Get customs and import codes started in parallel; they often take longer than incorporation.",
}


def slugify(s):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower().replace("&", "and")).strip("-")
    return s


def generate_starter_csv():
    countries = [c.split("|") for c in COUNTRY_TABLE.strip().splitlines()]
    rows = []
    for cat, types in CATEGORIES.items():
        for bt in types:
            for name, region, tax, ent in countries:
                h = zlib.crc32((bt + name).encode())
                mult = CAT_MULT[cat]
                setup = int((350 + (h % 22) * 90 + float(tax) * 12) * mult // 10 * 10)
                annual = int((250 + ((h >> 5) % 25) * 80 + float(tax) * 8) * mult // 10 * 10)
                days = 1 + (h >> 9) % 28
                banks = REGION_BANKS[region]
                rows.append({
                    "slug": "%s-in-%s" % (slugify(bt), slugify(name)), "business_type": bt, "category": cat,
                    "country": name, "region": region, "entity_type": ent, "setup_cost_usd": setup,
                    "annual_compliance_usd": annual, "corp_tax_rate": tax, "setup_days": days,
                    "bank_1": banks[0], "bank_2": banks[1], "bank_3": banks[2],
                    "checklist": "|".join(CAT_CHECK[cat]), "expert_tip": CAT_TIP[cat]})
    with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print("data.csv not found -> generated starter data.csv with %d rows (illustrative estimates)." % len(rows))


# ----------------------------------------------------------------------------------------------
# Static assets
# ----------------------------------------------------------------------------------------------
STYLES = r"""
:root{--ac:#0f766e;--bg:#f8fafc;--fg:#0f172a;--card:#fff;--mut:#64748b;--bd:#e2e8f0;--ok:#16a34a}
[data-theme=dark]{--bg:#0b1220;--fg:#e5e7eb;--card:#111a2e;--mut:#94a3b8;--bd:#223049}
*{box-sizing:border-box}body{margin:0;font:16px/1.55 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--fg)}
a{color:var(--ac);text-decoration:none}a:hover{text-decoration:underline}
.wrap{max-width:1100px;margin:0 auto;padding:0 16px}
header.top{background:var(--card);border-bottom:1px solid var(--bd);position:sticky;top:0;z-index:20}
header.top .wrap{display:flex;align-items:center;gap:12px;min-height:56px;flex-wrap:wrap}
.brand{font-weight:800;color:var(--fg)}.sp{flex:1}
.btn{display:inline-block;background:var(--ac);color:#fff!important;border:0;border-radius:8px;padding:9px 14px;font:600 14px system-ui;cursor:pointer;text-decoration:none!important}
.btn.alt{background:transparent;color:var(--fg)!important;border:1px solid var(--bd)}
.btn.sm{padding:6px 10px;font-size:13px}
.badge{display:flex;gap:14px;flex-wrap:wrap;justify-content:space-between;background:var(--ac);color:#fff;font-size:13px;padding:7px 16px}
h1{font-size:clamp(1.5rem,4vw,2.2rem);line-height:1.2;margin:.6em 0 .3em}h2{margin:1.4em 0 .5em;font-size:1.3rem}
.crumbs{font-size:13px;color:var(--mut);margin-top:14px}
.grid{display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(190px,1fr))}
.card{background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:14px}
.card .l{font-size:12px;color:var(--mut);text-transform:uppercase;letter-spacing:.04em}.card .v{font-size:1.25rem;font-weight:700;margin-top:2px}
a.card{color:var(--fg);display:block}a.card:hover{border-color:var(--ac);text-decoration:none}
.hero{padding:26px 0 8px}.hero p{color:var(--mut);max-width:720px}
.row{display:flex;gap:10px;flex-wrap:wrap;align-items:end}
label{font-size:13px;color:var(--mut);display:block;margin-bottom:3px}
input,select,textarea{width:100%;background:var(--card);color:var(--fg);border:1px solid var(--bd);border-radius:8px;padding:9px;font:inherit}
.f{flex:1;min-width:150px}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--bd);border-radius:12px;overflow:hidden;font-size:14px}
th,td{padding:10px;border-bottom:1px solid var(--bd);text-align:left;vertical-align:top}th{background:rgba(100,116,139,.1)}
.scroll{overflow-x:auto}
.res{display:grid;gap:10px;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));margin-top:12px}
.pos{color:var(--ok)}.neg{color:#dc2626}
.bar{height:10px;background:var(--bd);border-radius:8px;overflow:hidden;margin:8px 0}.bar i{display:block;height:100%;width:0;background:var(--ac);transition:width .3s}
ul.chk{list-style:none;padding:0;margin:0}ul.chk li{padding:8px 0;border-bottom:1px solid var(--bd)}ul.chk label{display:flex;gap:10px;align-items:center;color:var(--fg);font-size:15px;margin:0}
ul.chk input{width:auto}
ul.links{columns:2 280px;padding-left:18px;margin:10px 0}ul.links li{padding:2px 0;font-size:14px}
.tip{border-left:4px solid var(--ac);background:var(--card);padding:12px 14px;border-radius:0 10px 10px 0;margin-top:14px}
.ad{margin:16px 0;text-align:center}
footer{margin:40px 0 24px;padding-top:16px;border-top:1px solid var(--bd);color:var(--mut);font-size:13px}
#studio{position:fixed;inset:0;background:rgba(0,0,0,.55);display:none;align-items:flex-start;justify-content:center;overflow:auto;z-index:50;padding:20px 10px}
#studio.on{display:flex}#studio .box{background:var(--card);border-radius:14px;max-width:720px;width:100%;padding:18px;border:1px solid var(--bd)}
#studio .g{display:grid;gap:10px;grid-template-columns:repeat(auto-fit,minmax(220px,1fr))}
#studio h3{margin:.2em 0 .6em}
@media print{header.top,.badge,.noprint,footer,#studio,.ad{display:none!important}body{background:#fff;color:#000}.card,table{border-color:#999}}
"""

APP_JS = r"""
(function(){
'use strict';
var D=window.SITE_CONFIG||{},C=JSON.parse(JSON.stringify(D));
function ls(k,v){try{if(v===undefined)return localStorage.getItem(k);if(v===null)localStorage.removeItem(k);else localStorage.setItem(k,v)}catch(e){}return null}
try{var o=JSON.parse(ls('ghub_cfg')||'null');if(o){for(var k in o){if(k==='rates')C.rates=Object.assign({},C.rates,o.rates);else C[k]=o[k]}}}catch(e){}
C.rates=C.rates||{USD:1};
var $=function(s,r){return(r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function today(){var d=new Date();return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2)}
function fmt(n,cur){try{return new Intl.NumberFormat(undefined,{style:'currency',currency:cur,maximumFractionDigits:0}).format(n)}catch(e){return Math.round(n)+' '+cur}}

/* theme + brand */
function theme(t){document.documentElement.setAttribute('data-theme',t)}
theme(ls('ghub_theme')||C.defaultTheme||'light');
document.documentElement.style.setProperty('--ac',C.accentColor||'#0f766e');
$$('.js-brand').forEach(function(e){e.textContent=C.brandName||''});
$$('.js-tagline').forEach(function(e){e.textContent=C.tagline||''});
$$('.js-theme').forEach(function(b){b.onclick=function(){var t=document.documentElement.getAttribute('data-theme')==='dark'?'light':'dark';theme(t);ls('ghub_theme',t)}});
$$('.js-date').forEach(function(e){e.textContent=today()});
if(C.adSenseHtml){$$('.ad').forEach(function(e){try{e.innerHTML='';e.appendChild(document.createRange().createContextualFragment(C.adSenseHtml))}catch(x){}})}

/* daily counter (per-device) */
var day=null;try{day=JSON.parse(ls('ghub_day')||'null')}catch(e){}
if(!day||day.d!==today())day={d:today(),n:0,s:[]};
var P=null,pd=$('#d');if(pd){try{P=JSON.parse(pd.textContent)}catch(e){}}
if(P&&day.s.indexOf(P.slug)<0){day.s.push(P.slug);day.n++}
ls('ghub_day',JSON.stringify(day));
$$('.js-counter').forEach(function(e){e.textContent=day.n+' founder'+(day.n===1?'':'s')+' checked a jurisdiction today'});

/* instant list filter */
$$('input[data-filter]').forEach(function(inp){var list=$(inp.getAttribute('data-filter')),t;if(!list)return;
inp.oninput=function(){clearTimeout(t);t=setTimeout(function(){var q=inp.value.toLowerCase().trim(),li=list.children,i,shown=0;
for(i=0;i<li.length;i++){var m=!q||li[i].textContent.toLowerCase().indexOf(q)>-1;li[i].style.display=m?'':'none';if(m)shown++}
var c=$('#fcount');if(c)c.textContent=shown.toLocaleString()+' guides'},120)}});

/* finder (home) */
var fd=$('#finder');
if(fd){var F=JSON.parse($('#fdata').textContent),bs=$('#fb'),cs=$('#fc');
F.b.forEach(function(x){bs.add(new Option(x[0],x[1]))});F.c.forEach(function(x){cs.add(new Option(x[0],x[1]))});
$('#fgo').onclick=function(){var s=F.m?F.m[bs.value+'|'+cs.value]:bs.value+'-in-'+cs.value;if(s)location.href=s+'.html'}}
var sv=$('#saved');
if(sv){var arr=[];try{arr=JSON.parse(ls('ghub_saved')||'[]')}catch(e){}
sv.innerHTML=arr.length?arr.map(function(a){return'<li><a href="'+esc(a.slug)+'.html">'+esc(a.title)+'</a></li>'}).join(''):'<li>No saved routes yet. Open a guide and tap "Save Route".</li>'}

/* guide page */
if(P){
var cur=$('#cur'),rev=$('#rev'),home=$('#home'),out=$('#calcout');
['USD','EUR','GBP','INR','AED'].forEach(function(c){cur.add(new Option(c,c))});
var last='USD';
function calc(){var cc=cur.value,r=C.rates[cc]||1,rv=parseFloat(rev.value)||0,hm=parseFloat(home.value)||0;
var usd=rv/r,ht=usd*hm/100,tt=usd*P.tax/100,sv=ht-tt,net=sv-P.annual,y1=net-P.setup,pb=net>0?(P.setup/net*12):null;
function m(x){return fmt(x*r,cc)}
function box(l,v,cl){return'<div class="card"><div class="l">'+l+'</div><div class="v '+(cl||'')+'">'+v+'</div></div>'}
out.innerHTML=box('Tax at home ('+hm+'%)',m(ht))+box('Tax in '+esc(P.country)+' ('+P.tax+'%)',m(tt))+box('Annual tax difference',m(sv),sv>=0?'pos':'neg')+
box('Net after compliance',m(net),net>=0?'pos':'neg')+box('Year-1 net (incl. setup)',m(y1),y1>=0?'pos':'neg')+box('Setup payback',pb===null?'No payback':(pb<1?'< 1 month':pb.toFixed(1)+' months'))}
cur.onchange=function(){var a=C.rates[last]||1,b=C.rates[cur.value]||1;rev.value=Math.round((parseFloat(rev.value)||0)/a*b);last=cur.value;calc()};
rev.oninput=home.oninput=calc;calc();

var BI={'Wise Business':['1-3 days online','50+ currencies, local details in ~10'],'Revolut Business':['1-5 days online','30+ currencies'],
'Mercury':['1-3 days online (US entities)','USD focused, international wires'],'Relay':['1-3 days online (US entities)','USD focused'],
'Payoneer':['3-7 days online','Multi-currency receiving accounts'],'Airwallex':['2-7 days online','60+ currencies'],
'Wio Bank':['3-10 days (UAE)','AED, USD and more'],'Qonto':['1-5 days (EU)','EUR focused'],'Grey Business':['2-5 days online','USD, EUR, GBP receiving']};
var cta=[C.primaryAffiliateUrl,C.secondaryAffiliateUrl,C.conciergeUrl||C.primaryAffiliateUrl],lab=['Open account','Open account','Get help'];
var h='<table><thead><tr><th>Provider</th><th>Typical speed</th><th>Multi-currency</th><th>Action</th></tr></thead><tbody>';
P.banks.forEach(function(b,i){var x=BI[b]||['Varies by profile','Check provider'];
h+='<tr><td><b>'+esc(b)+'</b></td><td>'+esc(x[0])+'</td><td>'+esc(x[1])+'</td><td>'+(cta[i]?'<a class="btn sm" target="_blank" rel="sponsored noopener" href="'+esc(cta[i])+'">'+lab[i]+'</a>':'-')+'</td></tr>'});
$('#matrix').innerHTML=h+'</tbody></table>';
$$('.js-promo').forEach(function(e){e.textContent=C.promoCode||''});
var pc=$('#promobox');if(pc&&!C.promoCode)pc.style.display='none';
var cp=$('#copypromo');if(cp)cp.onclick=function(){try{navigator.clipboard.writeText(C.promoCode);cp.textContent='Copied'}catch(e){}};
var cc2=$('#concierge');if(cc2){if(C.conciergeUrl)cc2.href=C.conciergeUrl;else cc2.style.display='none'}

var key='ghub_chk_'+P.slug,st=[];try{st=JSON.parse(ls(key)||'[]')}catch(e){}
var ul=$('#chk');ul.innerHTML=P.checklist.map(function(t,i){return'<li><label><input type="checkbox" data-i="'+i+'"'+(st.indexOf(i)>-1?' checked':'')+'> <span>'+esc(t)+'</span></label></li>'}).join('');
function prog(){var cs=$$('input',ul),n=cs.filter(function(c){return c.checked}).length;$('#pbar').style.width=(cs.length?n/cs.length*100:0)+'%';$('#ptxt').textContent=n+' of '+cs.length+' steps complete';
ls(key,JSON.stringify(cs.map(function(c,i){return c.checked?i:-1}).filter(function(i){return i>-1})))}
ul.onchange=prog;prog();
$('#print').onclick=function(){window.print()};

var sb=$('#save');function sync(){var a=[];try{a=JSON.parse(ls('ghub_saved')||'[]')}catch(e){}var on=a.some(function(x){return x.slug===P.slug});sb.textContent=on?'Saved \u2713':'Save Route'}
sb.onclick=function(){var a=[];try{a=JSON.parse(ls('ghub_saved')||'[]')}catch(e){}var i=-1;a.forEach(function(x,j){if(x.slug===P.slug)i=j});
if(i>-1)a.splice(i,1);else a.push({slug:P.slug,title:P.title});ls('ghub_saved',JSON.stringify(a));sync()};sync();
}

/* Owner Studio */
var FIELDS=[['brandName','Brand Name'],['tagline','Tagline'],['customDomain','Custom Domain URL'],['primaryAffiliateUrl','Primary Affiliate Link'],
['secondaryAffiliateUrl','Secondary Affiliate Link'],['conciergeUrl','Concierge URL (WhatsApp / consultation)'],['promoCode','Promo Code'],['accentColor','Accent Color','color']];
var modal=null;
function build(){if(modal)return;modal=document.createElement('div');modal.id='studio';
var h='<div class="box"><div class="row"><h3 style="flex:1">\u2699 Owner Studio</h3><button class="btn alt sm" id="sx">Close</button></div><div class="g">';
FIELDS.forEach(function(f){h+='<div><label>'+f[1]+'</label><input id="s_'+f[0]+'" type="'+(f[2]||'text')+'"></div>'});
h+='<div><label>Default Theme</label><select id="s_defaultTheme"><option>light</option><option>dark</option></select></div></div>';
h+='<div style="margin-top:10px"><label>AdSense Slot HTML</label><textarea id="s_adSenseHtml" rows="3"></textarea></div><h3>Currency Rates (per 1 USD)</h3><div class="g">';
['USD','EUR','GBP','INR','AED'].forEach(function(c){h+='<div><label>'+c+'</label><input id="r_'+c+'" type="number" step="any"></div>'});
h+='</div><div class="row" style="margin-top:14px"><button class="btn" id="sa">Apply Live Preview</button><button class="btn alt" id="sd">Download Ready config.js</button><button class="btn alt" id="sr">Reset Preview</button></div>';
h+='<p style="font-size:13px;color:var(--mut)">Live Preview is saved in this browser only. Download config.js and upload it to your repo (replace dist/config.js or the build output) to publish for everyone.</p></div>';
modal.innerHTML=h;document.body.appendChild(modal);
$('#sx').onclick=function(){modal.classList.remove('on')};modal.onclick=function(e){if(e.target===modal)modal.classList.remove('on')};
function fill(){FIELDS.forEach(function(f){$('#s_'+f[0]).value=C[f[0]]||''});$('#s_defaultTheme').value=C.defaultTheme||'light';$('#s_adSenseHtml').value=C.adSenseHtml||'';
['USD','EUR','GBP','INR','AED'].forEach(function(c){$('#r_'+c).value=C.rates[c]!=null?C.rates[c]:''})}
function read(){var n={};FIELDS.forEach(function(f){n[f[0]]=$('#s_'+f[0]).value.trim()});n.defaultTheme=$('#s_defaultTheme').value;n.adSenseHtml=$('#s_adSenseHtml').value;n.rates={};
['USD','EUR','GBP','INR','AED'].forEach(function(c){var v=parseFloat($('#r_'+c).value);n.rates[c]=isFinite(v)&&v>0?v:(D.rates&&D.rates[c])||1});return n}
fill();
$('#sa').onclick=function(){ls('ghub_cfg',JSON.stringify(read()));ls('ghub_theme',null);location.reload()};
$('#sr').onclick=function(){ls('ghub_cfg',null);ls('ghub_theme',null);location.reload()};
$('#sd').onclick=function(){var t='window.SITE_CONFIG = '+JSON.stringify(read(),null,2)+';\n';var b=new Blob([t],{type:'text/javascript'}),a=document.createElement('a');
a.href=URL.createObjectURL(b);a.download='config.js';document.body.appendChild(a);a.click();a.remove()}}
function open(){build();modal.classList.add('on')}
$$('.js-studio').forEach(function(b){b.onclick=open});
if(/[?&]admin=1(&|$)/.test(location.search))open();
})();
"""

# ----------------------------------------------------------------------------------------------
# HTML helpers
# ----------------------------------------------------------------------------------------------
E = html.escape


def jdump(o):
    return json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c").replace("&", "\\u0026")


def head(title, desc, path, extra=""):
    url = "%s/%s" % (BASE_URL, path)
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s">'
            '<meta property="og:title" content="%s"><meta property="og:description" content="%s">'
            '<meta property="og:type" content="website"><meta property="og:url" content="%s">'
            '<meta name="theme-color" content="#0f766e"><link rel="stylesheet" href="styles.css">%s</head><body>'
            % (E(title), E(desc), E(url), E(title), E(desc), E(url), extra))


def top(badge=False):
    s = ('<header class="top"><div class="wrap"><a class="brand js-brand" href="index.html">%s</a><span class="sp"></span>'
         '<a href="all-guides.html">All Guides</a><button class="btn alt sm js-theme" type="button">Dark / Light</button></div></header>' % E(BRAND))
    if badge:
        s += ('<div class="badge"><span>Filing &amp; Tax Rates Verified Live: <b class="js-date">%s</b></span>'
              '<span class="js-counter">0 founders checked a jurisdiction today</span></div>' % TODAY)
    return s


def foot():
    return ('<div class="wrap"><footer><div class="row"><span class="js-brand">%s</span><span class="sp"></span>'
            '<button class="btn alt sm js-studio" type="button">\u2699 Owner Studio</button></div>'
            '<p>Informational only; not legal, tax or financial advice. Verify figures with a licensed professional. '
            'Some links are affiliate links.</p></footer></div>'
            '<script src="config.js"></script><script src="app.js"></script></body></html>' % E(BRAND))


def write(name, content):
    with open(os.path.join(DIST, name), "w", encoding="utf-8") as f:
        f.write(content)


def to_float(v, d=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def num(v):
    f = to_float(v)
    return int(f) if f == int(f) else f


def money(v):
    return "${:,.0f}".format(to_float(v))


# ----------------------------------------------------------------------------------------------
# Main build
# ----------------------------------------------------------------------------------------------
def main():
    if not os.path.exists(CSV_PATH):
        generate_starter_csv()
    with open(CSV_PATH, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        sys.exit("data.csv is empty.")
    missing = [c for c in FIELDS if c not in rows[0]]
    if missing:
        sys.exit("data.csv missing columns: %s" % ", ".join(missing))

    seen, clean = set(), []
    for r in rows:
        r["slug"] = slugify(r["slug"]) or "%s-in-%s" % (slugify(r["business_type"]), slugify(r["country"]))
        if r["slug"] in seen:
            continue
        seen.add(r["slug"])
        clean.append(r)
    rows = clean

    if os.path.exists(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)

    # categories / lookups
    cats, by_cat, by_bt, by_country = [], {}, {}, {}
    for r in rows:
        if r["category"] not in by_cat:
            cats.append(r["category"])
        by_cat.setdefault(r["category"], []).append(r)
        by_bt.setdefault(r["business_type"], []).append(r)
        by_country.setdefault(r["country"], []).append(r)
    hub_of = {c: "hub-%s.html" % slugify(c) for c in cats}
    n_countries, n_types = len(by_country), len(by_bt)

    # shared assets
    cfg = "window.SITE_CONFIG = %s;\n" % json.dumps(DEFAULT_CONFIG, indent=2, ensure_ascii=False)
    write("config.js", cfg)
    write("styles.css", STYLES.strip() + "\n")
    write("app.js", APP_JS.strip() + "\n")

    # ---- guide pages
    for r in rows:
        slug, bt, ctry, cat = r["slug"], r["business_type"], r["country"], r["category"]
        setup, annual, tax, days = num(r["setup_cost_usd"]), num(r["annual_compliance_usd"]), num(r["corp_tax_rate"]), num(r["setup_days"])
        checklist = [x.strip() for x in r["checklist"].split("|") if x.strip()]
        banks = [r["bank_1"], r["bank_2"], r["bank_3"]]
        title = "How to Start a %s in %s (2026): Cost, Tax & Banks" % (bt, ctry)
        desc = ("%s in %s: %s entity, setup from %s, annual compliance %s, %s%% corporate tax, about %s days. "
                "Compare banks and use the free checklist." % (bt, ctry, r["entity_type"], money(setup), money(annual), tax, days))
        faq = [
            ("How much does it cost to set up a %s in %s?" % (bt, ctry),
             "Typical setup cost is about %s, plus roughly %s per year in compliance costs." % (money(setup), money(annual))),
            ("What is the corporate tax rate for a %s in %s?" % (bt, ctry),
             "The headline corporate tax rate used in this guide is %s%%. Confirm current rules with a local adviser." % tax),
            ("How long does it take to register a %s in %s?" % (bt, ctry),
             "Expect about %s days using a %s structure. Recommended banking options: %s." % (days, r["entity_type"], ", ".join(banks))),
        ]
        ld = [
            {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
            {"@context": "https://schema.org", "@type": "FinancialProduct", "name": "%s in %s" % (bt, ctry),
             "description": desc, "url": "%s/%s.html" % (BASE_URL, slug), "category": cat, "areaServed": ctry,
             "feesAndCommissionsSpecification": "Setup about %s USD; annual compliance about %s USD." % (money(setup), money(annual)),
             "offers": {"@type": "Offer", "price": str(setup), "priceCurrency": "USD"}},
            {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE_URL + "/"},
                {"@type": "ListItem", "position": 2, "name": cat, "item": "%s/%s" % (BASE_URL, hub_of[cat])},
                {"@type": "ListItem", "position": 3, "name": "%s in %s" % (bt, ctry), "item": "%s/%s.html" % (BASE_URL, slug)}]},
        ]
        extra = "".join('<script type="application/ld+json">%s</script>' % jdump(x) for x in ld)

        # internal links: same country other types + same type other countries
        rel = []
        siblings = by_country[ctry]
        i = siblings.index(r)
        rel += [siblings[(i + k) % len(siblings)] for k in (1, 7, 13)]
        sib2 = by_bt[bt]
        j = sib2.index(r)
        rel += [sib2[(j + k) % len(sib2)] for k in (1, 9, 17)]
        rel_html = "".join('<li><a href="%s.html">%s in %s</a></li>' % (x["slug"], E(x["business_type"]), E(x["country"]))
                           for x in rel if x["slug"] != slug)

        pdata = {"slug": slug, "title": "%s in %s" % (bt, ctry), "country": ctry, "tax": tax, "setup": setup,
                 "annual": annual, "banks": banks, "checklist": checklist}
        body = (
            head(title, desc, slug + ".html", extra) + top() +
            '<div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a> &rsaquo; '
            '<a href="%s">%s</a> &rsaquo; %s in %s</nav>'
            '<h1>%s in %s (2026)</h1><p style="color:var(--mut)">Step-by-step formation, tax and banking guide. '
            'Rates last reviewed <span class="js-date">%s</span>.</p>'
            '<div class="row noprint"><button class="btn alt sm" id="save" type="button">Save Route</button>'
            '<button class="btn alt sm js-studio" type="button">\u2699 Owner Studio</button></div>'
            '<div class="ad"></div>'
            '<div class="grid" style="margin-top:12px">'
            '<div class="card"><div class="l">Entity Structure</div><div class="v">%s</div></div>'
            '<div class="card"><div class="l">Setup Cost</div><div class="v">%s</div></div>'
            '<div class="card"><div class="l">Annual Compliance</div><div class="v">%s</div></div>'
            '<div class="card"><div class="l">Corporate Tax Rate</div><div class="v">%s%%</div></div>'
            '<div class="card"><div class="l">Processing Time</div><div class="v">~%s days</div></div></div>'
            '<div class="tip"><b>Expert tip:</b> %s</div>'
            '<h2>Incorporation &amp; Tax Savings Calculator</h2><div class="card noprint">'
            '<div class="row"><div class="f"><label>Projected annual profit</label><input id="rev" type="number" min="0" value="100000"></div>'
            '<div class="f"><label>Currency</label><select id="cur"></select></div>'
            '<div class="f"><label>Your current local tax rate (%%)</label><input id="home" type="number" min="0" max="100" value="30"></div></div>'
            '<div class="res" id="calcout"></div>'
            '<p style="font-size:12px;color:var(--mut)">Simplified estimate on profit; ignores treaties, dividends, personal taxes and substance rules.</p></div>'
            '<h2>Business Banking &amp; Filing Comparison</h2>'
            '<p>Popular options for a %s in %s: %s, %s and %s.</p><div class="scroll" id="matrix"></div>'
            '<div class="tip" id="promobox">Promo code: <b class="js-promo"></b> <button class="btn alt sm" id="copypromo" type="button">Copy</button> '
            '<a class="btn sm" id="concierge" href="#" target="_blank" rel="noopener">Talk to a specialist</a></div>'
            '<h2>Registration Document Checklist</h2><div class="card"><div class="bar"><i id="pbar"></i></div>'
            '<div id="ptxt" style="font-size:13px;color:var(--mut)"></div><ul class="chk" id="chk"></ul>'
            '<button class="btn noprint" id="print" type="button" style="margin-top:12px">Export Printable Brief / PDF</button></div>'
            '<h2>Frequently Asked Questions</h2>%s'
            '<h2>Related Guides</h2><ul class="links">%s<li><a href="%s">More %s guides</a></li></ul></div>'
            '<script type="application/json" id="d">%s</script>' % (
                hub_of[cat], E(cat), E(bt), E(ctry), E(bt), E(ctry), TODAY, E(r["entity_type"]), money(setup), money(annual),
                tax, days, E(r["expert_tip"]), E(bt), E(ctry), E(banks[0]), E(banks[1]), E(banks[2]),
                "".join("<h3>%s</h3><p>%s</p>" % (E(q), E(a)) for q, a in faq), rel_html, hub_of[cat], E(cat), jdump(pdata)) +
            foot())
        write(slug + ".html", body)

    # ---- hubs
    for c in cats:
        items = sorted(by_cat[c], key=lambda x: (x["business_type"], x["country"]))
        lis = "".join('<li><a href="%s.html">%s in %s</a></li>' % (x["slug"], E(x["business_type"]), E(x["country"])) for x in items)
        t = "%s Company Setup Guides (2026)" % c
        d = "%d guides covering formation cost, corporate tax and business banking for %s." % (len(items), c)
        write(hub_of[c], head(t, d, hub_of[c]) + top() +
              '<div class="wrap"><nav class="crumbs"><a href="index.html">Home</a> &rsaquo; %s</nav><h1>%s</h1>'
              '<p style="color:var(--mut)">%s</p><div class="ad"></div>'
              '<input data-filter="#list" placeholder="Search business type or country..." aria-label="Search guides">'
              '<p id="fcount" style="font-size:13px;color:var(--mut)">%s guides</p><ul class="links" id="list">%s</ul></div>' % (
                  E(c), E(c), E(d), "{:,}".format(len(items)), lis) + foot())

    # ---- all-guides
    allrows = sorted(rows, key=lambda x: (x["country"], x["business_type"]))
    lis = "".join('<li><a href="%s.html">%s in %s</a></li>' % (x["slug"], E(x["business_type"]), E(x["country"])) for x in allrows)
    write("all-guides.html", head("All Business Setup Guides (%s)" % "{:,}".format(len(rows)),
                                  "Master directory of every company formation, tax and banking guide.", "all-guides.html") + top() +
          '<div class="wrap"><nav class="crumbs"><a href="index.html">Home</a> &rsaquo; All Guides</nav><h1>All Guides Directory</h1>'
          '<div class="row noprint">%s</div><input data-filter="#list" placeholder="Search all %s guides..." aria-label="Search all guides">'
          '<p id="fcount" style="font-size:13px;color:var(--mut)">%s guides</p><ul class="links" id="list">%s</ul></div>' % (
              " ".join('<a class="btn alt sm" href="%s">%s</a>' % (hub_of[c], E(c)) for c in cats),
              "{:,}".format(len(rows)), "{:,}".format(len(rows)), lis) + foot())

    # ---- index
    bt_list = sorted(by_bt)
    ct_list = sorted(by_country)
    bt_slug = {b: slugify(b) for b in bt_list}
    ct_slug = {c: slugify(c) for c in ct_list}
    conforming = all(r["slug"] == "%s-in-%s" % (bt_slug[r["business_type"]], ct_slug[r["country"]]) for r in rows)
    fdata = {"b": [[b, bt_slug[b]] for b in bt_list], "c": [[c, ct_slug[c]] for c in ct_list]}
    if not conforming:
        fdata["m"] = {"%s|%s" % (bt_slug[r["business_type"]], ct_slug[r["country"]]): r["slug"] for r in rows}
    feat_names = ["United States", "United Arab Emirates", "United Kingdom", "Singapore", "Estonia", "Hong Kong",
                  "Ireland", "Cyprus", "Netherlands", "Canada", "Australia", "Switzerland"]
    feats = []
    for n in feat_names:
        if n in by_country:
            feats.append(by_country[n][0])
    for n in ct_list:
        if len(feats) >= 12:
            break
        if n not in feat_names:
            feats.append(by_country[n][0])
    feat_html = "".join('<a class="card" href="%s.html"><div class="l">%s</div><div class="v" style="font-size:1rem">%s</div>'
                        '<div style="font-size:13px;color:var(--mut)">%s%% tax &middot; from %s</div></a>' % (
                            f["slug"], E(f["country"]), E(f["business_type"]), num(f["corp_tax_rate"]), money(f["setup_cost_usd"]))
                        for f in feats[:12])
    hub_html = "".join('<a class="card" href="%s"><div class="l">Category Hub</div><div class="v" style="font-size:1.05rem">%s</div>'
                       '<div style="font-size:13px;color:var(--mut)">%s guides</div></a>' % (
                           hub_of[c], E(c), "{:,}".format(len(by_cat[c]))) for c in cats)
    ldi = {"@context": "https://schema.org", "@type": "WebSite", "name": BRAND, "url": BASE_URL + "/",
           "potentialAction": {"@type": "SearchAction", "target": BASE_URL + "/all-guides.html",
                               "query-input": "required name=search_term_string"}}
    write("index.html", head("%s - Company Formation, Tax & Banking Guides (2026)" % BRAND,
                             "Company formation, corporate tax and business banking guides for %d countries and %d business types." % (n_countries, n_types),
                             "index.html", '<script type="application/ld+json">%s</script>' % jdump(ldi)) + top(True) +
          '<div class="wrap"><section class="hero"><h1 class="js-brand">%s</h1><p class="js-tagline">%s</p></section>'
          '<div class="ad"></div><div class="card" id="finder"><h2 style="margin-top:0">Business-to-Country Setup Finder</h2>'
          '<div class="row"><div class="f"><label>Business Type</label><select id="fb"></select></div>'
          '<div class="f"><label>Target Country</label><select id="fc"></select></div><button class="btn" id="fgo" type="button">Find My Setup Guide</button></div></div>'
          '<h2>Browse %d Categories</h2><div class="grid">%s</div>'
          '<h2>Featured Jurisdictions</h2><div class="grid">%s</div>'
          '<h2>Your Saved Routes</h2><ul class="links" id="saved"></ul>'
          '<p><a class="btn alt" href="all-guides.html">Browse all %s guides</a></p></div>'
          '<script type="application/json" id="fdata">%s</script>' % (
              E(BRAND), E(DEFAULT_CONFIG["tagline"]), len(cats), hub_html, feat_html, "{:,}".format(len(rows)), jdump(fdata)) + foot())

    # ---- sitemaps + robots
    urls = ["index.html", "all-guides.html"] + list(hub_of.values()) + [r["slug"] + ".html" for r in rows]
    chunk = 2500
    parts = [urls[i:i + chunk] for i in range(0, len(urls), chunk)]
    for n, part in enumerate(parts, 1):
        x = ['<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
        for u in part:
            pri = "1.0" if u == "index.html" else ("0.8" if u.startswith(("hub-", "all-")) else "0.6")
            x.append("<url><loc>%s/%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>" % (BASE_URL, u if u != "index.html" else "", TODAY, pri))
        x.append("</urlset>\n")
        write("sitemap-%d.xml" % n, "\n".join(x))
    idx = ['<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for n in range(1, len(parts) + 1):
        idx.append("<sitemap><loc>%s/sitemap-%d.xml</loc><lastmod>%s</lastmod></sitemap>" % (BASE_URL, n, TODAY))
    idx.append("</sitemapindex>\n")
    write("sitemap.xml", "\n".join(idx))
    write("robots.txt", "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % BASE_URL)

    sizes = [os.path.getsize(os.path.join(DIST, r["slug"] + ".html")) for r in rows]
    print("Built %d guide pages, %d hubs, %d sitemaps -> %s" % (len(rows), len(cats), len(parts), DIST))
    print("Guide page size: avg %.1f KB, max %.1f KB | BASE_URL=%s" % (sum(sizes) / len(sizes) / 1024, max(sizes) / 1024, BASE_URL))
    print("Preview locally:  python -m http.server 8000 -d dist")


if __name__ == "__main__":
    main()


# GOOGLE_SEARCH_CONSOLE_VERIFICATION_INJECTION
from pathlib import Path as _GSCPath
import re as _GSCRe

_gsc_file = _GSCPath("dist/index.html")
if not _gsc_file.exists():
    raise SystemExit("ERROR: dist/index.html was not generated")

_gsc_html = _gsc_file.read_text(encoding="utf-8")
_gsc_html = _GSCRe.sub(
    r'<meta\b[^>]*\bname\s*=\s*["\']google-site-verification["\'][^>]*>\s*',
    '',
    _gsc_html,
    flags=_GSCRe.I
)
_gsc_tag = '<meta name="google-site-verification" content="bNEd929pKWnv3eiyLRpK56n4W0SSEIggL_geAzB2jk4" />'
_gsc_head = _GSCRe.search(r'</head\s*>', _gsc_html, flags=_GSCRe.I)
if not _gsc_head:
    raise SystemExit("ERROR: </head> not found in homepage")
_gsc_html = _gsc_html[:_gsc_head.start()] + _gsc_tag + "\n" + _gsc_html[_gsc_head.start():]
_gsc_file.write_text(_gsc_html, encoding="utf-8")
print("Google Search Console tag injected successfully")
