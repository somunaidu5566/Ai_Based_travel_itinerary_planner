import re

with open('c:/Users/somu5/Downloads/final_no_auth/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Inject CSS
text = text.replace(
    '.logout-btn:hover{border-color:var(--danger);color:var(--danger);}\n',
    '.logout-btn:hover{border-color:var(--danger);color:var(--danger);}\n.settings-dropdown{position:relative;display:inline-block;margin-right:15px;}\n.settings-btn{background:transparent;border:none;font-size:1.3rem;cursor:pointer;color:var(--text);transition:transform .2s;}\n.settings-btn:hover{transform:rotate(45deg);color:var(--accent);}\n.settings-menu{position:absolute;top:140%;left:0;background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:10px;min-width:160px;box-shadow:0 8px 24px rgba(0,0,0,.4);opacity:0;pointer-events:none;transform:translateY(-10px);transition:all .2s;z-index:900;}\n.settings-menu.open{opacity:1;pointer-events:all;transform:translateY(0);}\n.s-title{font-size:.75rem;font-weight:700;color:var(--muted);text-transform:uppercase;margin:6px 10px 10px;font-family:\'Space Mono\',monospace;}\n.s-option{padding:10px 14px;border-radius:8px;font-size:.88rem;cursor:pointer;transition:background .2s;}\n.s-option:hover{background:var(--surface2);color:var(--accent);}\n.s-option.active{background:rgba(240,165,0,.15);color:var(--accent);font-weight:bold;}\n'
)

# 2. Inject Nav HTML
text = text.replace(
    '<nav class="nav">\n    <div class="nav-logo">Jatayu</div>\n  </nav>',
    '<nav class="nav">\n    <div style="display:flex;align-items:center;">\n      <div class="settings-dropdown">\n        <button class="settings-btn" onclick="toggleSettings()" aria-label="Settings">⚙️</button>\n        <div class="settings-menu" id="settingsMenu">\n          <div class="s-title" data-i18n="s_language">Language Preference</div>\n          <div class="s-option" onclick="setLang(\'en\')" id="lang-en">English</div>\n          <div class="s-option" onclick="setLang(\'te\')" id="lang-te">తెలుగు (Telugu)</div>\n          <div class="s-option" onclick="setLang(\'hi\')" id="lang-hi">हिन्दी (Hindi)</div>\n        </div>\n      </div>\n      <div class="nav-logo" data-i18n="nav_logo">Jatayu</div>\n    </div>\n  </nav>'
)

# 3. Add data-i18n tags to HTML text elements
text = text.replace('<span id="apiStatus">Checking backend connection...</span>', '<span id="apiStatus" data-i18n="api_status_chk">Checking backend connection...</span>')
text = text.replace('<h1 class="hero-title">AI-Powered Travel<br><span class="acc">Itinerary Planner</span></h1>', '<h1 class="hero-title"><span data-i18n="hero_t1">AI-Powered Travel</span><br><span class="acc" data-i18n="hero_t2">Itinerary Planner</span></h1>')
text = text.replace('<p class="hero-desc">Fill in your trip details. All results come live from your FastAPI ML backend. Open this page at <code style="color:var(--accent);font-family:\'Space Mono\',monospace;font-size:.85rem;">http://localhost:8000</code></p>', '<p class="hero-desc"><span data-i18n="hero_desc">Fill in your trip details. All results come live from your FastAPI ML backend. Open this page at</span> <code style="color:var(--accent);font-family:\'Space Mono\',monospace;font-size:.85rem;">http://localhost:8000</code></p>')

text = text.replace('<div class="f-label">Destination</div>', '<div class="f-label" data-i18n="f_dest">Destination</div>')
text = text.replace('<div class="f-label">Days</div>', '<div class="f-label" data-i18n="f_days">Days</div>')
text = text.replace('<div class="f-label">Budget (₹)</div>', '<div class="f-label" data-i18n="f_budget">Budget (₹)</div>')
text = text.replace('<div class="f-label">Group Size</div>', '<div class="f-label" data-i18n="f_grp">Group Size</div>')
text = text.replace('<div class="f-label">Travel Style <span style="color:var(--teal);font-size:.65rem;">(NLP Intent Input)</span></div>', '<div class="f-label"><span data-i18n="f_style">Travel Style</span> <span style="color:var(--teal);font-size:.65rem;" data-i18n="f_style_nlp">(NLP Intent Input)</span></div>')
text = text.replace('<div class="f-label">Hotel Type <span style="color:var(--teal);font-size:.65rem;">(Budget model input)</span></div>', '<div class="f-label"><span data-i18n="f_hotel">Hotel Type</span> <span style="color:var(--teal);font-size:.65rem;" data-i18n="f_hotel_nlp">(Budget model input)</span></div>')
text = text.replace('<div class="f-label">API URL</div>', '<div class="f-label" data-i18n="f_api">API URL</div>')
text = text.replace('placeholder="Leave blank — served from FastAPI"', 'placeholder="Leave blank — served from FastAPI" data-i18n-ph="f_api_ph"')
text = text.replace('<button class="gen-btn" id="genBtn" onclick="runPipeline()">🤖 Generate ML Itinerary via FastAPI</button>', '<button class="gen-btn" id="genBtn" onclick="runPipeline()" data-i18n="btn_gen">🤖 Generate ML Itinerary via FastAPI</button>')

text = text.replace('placeholder="Ask about places, food, budget..."', 'placeholder="Ask about places, food, budget..." data-i18n-ph="chat_ph"')

# 4. Inject script dictionary and logic
js_code = """
// --- i18n Dictionary ---
const translations = {
  en: {
    s_language: "Language Preference",
    nav_logo: "Jatayu",
    api_status_chk: "Checking backend connection...",
    api_status_ok: "✅ Backend connected — ",
    api_status_err: "❌ Backend offline — start with: uvicorn app:app --reload  (then refresh)",
    chat_api_conn: "● FastAPI Connected",
    chat_api_off: "● Backend Offline",
    hero_t1: "AI-Powered Travel",
    hero_t2: "Itinerary Planner",
    hero_desc: "Fill in your trip details. All results come live from your FastAPI ML backend. Open this page at",
    f_dest: "Destination",
    f_days: "Days",
    f_budget: "Budget (₹)",
    f_grp: "Group Size",
    f_style: "Travel Style",
    f_style_nlp: "(NLP Intent Input)",
    f_hotel: "Hotel Type",
    f_hotel_nlp: "(Budget model input)",
    f_api: "API URL",
    f_api_ph: "Leave blank — served from FastAPI",
    btn_gen: "🤖 Generate ML Itinerary via FastAPI",
    chat_ph: "Ask about places, food, budget...",
    toast_gen_success: "✅ Itinerary generated by FastAPI ML models!",
    toast_err_days: "Check days and budget values",
    toast_err_offline: "❌ Backend not reachable. Is uvicorn running?",
    chat_offline_warn: "⚠️ Start your FastAPI backend for live ML results!",
    grp_solo: "Solo (1)",
    grp_couple: "Couple (2)",
    grp_family: "Family (4)",
    grp_group: "Group (6+)",
    hotel_budget: "Budget (₹)",
    hotel_mid: "Mid-range (₹₹)",
    hotel_lux: "Luxury (₹₹₹)"
  },
  te: {
    s_language: "భాషా ప్రాధాన్యత",
    nav_logo: "జటాయు",
    api_status_chk: "బ్యాకెండ్ కనెక్షన్‌ని పరీక్షిస్తోంది...",
    api_status_ok: "✅ బ్యాకెండ్ కనెక్ట్ చేయబడింది — ",
    api_status_err: "❌ బ్యాకెండ్ ఆఫ్‌లైన్ — uvicorn తో ప్రారంభించండి (ఆపై రిఫ్రెష్ చేయండి)",
    chat_api_conn: "● ఫాస్ట్‌ఏపీఐ కనెక్ట్ చేయబడింది",
    chat_api_off: "● బ్యాకెండ్ ఆఫ్‌లైన్",
    hero_t1: "AI-ఆధారిత ప్రయాణ",
    hero_t2: "ప్రణాళికాబద్ధం",
    hero_desc: "మీ పర్యటన వివరాలను పూరించండి. అన్ని ఫలితాలు మీ FastAPI ML బ్యాకెండ్ నుండి వస్తాయి. ఈ పేజీని ఇక్కడ తెరవండి",
    f_dest: "గమ్యస్థానం",
    f_days: "రోజులు",
    f_budget: "బడ్జెట్ (₹)",
    f_grp: "సమూహ పరిమాణం",
    f_style: "ప్రయాణ శైలి",
    f_style_nlp: "(NLP ఉద్దేశ్యం)",
    f_hotel: "హోటల్ రకం",
    f_hotel_nlp: "(బడ్జెట్ మోడల్)",
    f_api: "API URL",
    f_api_ph: "ఖాళీగా ఉంచండి — FastAPI సేవ",
    btn_gen: "🤖 FastAPI ద్వారా ML ప్రయాణ ప్రణాళికను రూపొందించండి",
    chat_ph: "స్థలాలు, ఆహారం, బడ్జెట్ గురించి అడగండి...",
    toast_gen_success: "✅ FastAPI అనుగుణంగా ప్రయాణ ప్రణాళిక రూపొందించబడింది!",
    toast_err_days: "రోజులు మరియు బడ్జెట్ తనిఖీ చేయండి",
    toast_err_offline: "❌ బ్యాకెండ్ పని చేయడం లేదు. uvicorn రన్ అవుతుందా?",
    chat_offline_warn: "⚠️ ML ఫలితాల కోసం మీ FastAPI బ్యాకెండ్‌ను ప్రారంభించండి!",
    grp_solo: "ఒంటరిగా (1)",
    grp_couple: "జంట (2)",
    grp_family: "కుటుంబం (4)",
    grp_group: "సమూహం (6+)",
    hotel_budget: "బడ్జెట్ (₹)",
    hotel_mid: "మధ్యస్థాయి (₹₹)",
    hotel_lux: "విలాసవంతమైన (₹₹₹)"
  },
  hi: {
    s_language: "भाषा प्राथमिकता",
    nav_logo: "जटायु",
    api_status_chk: "बैकएंड कनेक्शन की जाँच की जा रही है...",
    api_status_ok: "✅ बैकएंड कनेक्टेड — ",
    api_status_err: "❌ बैकएंड ऑफ़लाइन - uvicorn के साथ शुरू करें (फिर रीफ्रेश करें)",
    chat_api_conn: "● फास्टएपीआई कनेक्टेड",
    chat_api_off: "● बैकएंड ऑफ़लाइन",
    hero_t1: "AI-पावर्ड यात्रा",
    hero_t2: "प्लानर",
    hero_desc: "अपनी यात्रा का विवरण भरें। सभी परिणाम आपके FastAPI ML बैकएंड से लाइव आते हैं। इस पेज को यहाँ खोलें",
    f_dest: "मंजिल",
    f_days: "दिन",
    f_budget: "बजट (₹)",
    f_grp: "समूह का आकार",
    f_style: "यात्रा शैली",
    f_style_nlp: "(NLP इरादा)",
    f_hotel: "होटल प्रकार",
    f_hotel_nlp: "(बजट मॉडल)",
    f_api: "API URL",
    f_api_ph: "खाली छोड़ें - FastAPI द्वारा",
    btn_gen: "🤖 FastAPI के माध्यम से ML यात्रा योजना जनरेट करें",
    chat_ph: "जगहों, भोजन, बजट के बारे में पूछें...",
    toast_gen_success: "✅ FastAPI द्वारा यात्रा योजना तैयार!",
    toast_err_days: "दिन और बजट की जाँच करें",
    toast_err_offline: "❌ बैकएंड तक नहीं पहुंच सका। क्या uvicorn चल रहा है?",
    chat_offline_warn: "⚠️ लाइव ML परिणामों के लिए अपना FastAPI बैकएंड प्रारंभ करें!",
    grp_solo: "अकेले (1)",
    grp_couple: "युगल (2)",
    grp_family: "परिवार (4)",
    grp_group: "समूह (6+)",
    hotel_budget: "बजट (₹)",
    hotel_mid: "मिड-रेंज (₹₹)",
    hotel_lux: "लक्ज़री (₹₹₹)"
  }
};

let currentLang = 'en';

function toggleSettings() {
  document.getElementById('settingsMenu').classList.toggle('open');
}

function setLang(lang) {
  currentLang = lang;
  localStorage.setItem('lang', lang);
  applyTranslations();
  toggleSettings();
}

function applyTranslations() {
  const t = translations[currentLang] || translations['en'];
  
  document.querySelectorAll('.s-option').forEach(el => el.classList.remove('active'));
  let langEl = document.getElementById('lang-' + currentLang);
  if(langEl) langEl.classList.add('active');

  document.querySelectorAll('[data-i18n]').forEach(el => {
    let key = el.getAttribute('data-i18n');
    if(t[key]) el.innerHTML = t[key];
  });
  
  document.querySelectorAll('[data-i18n-ph]').forEach(el => {
    let key = el.getAttribute('data-i18n-ph');
    if(t[key]) el.setAttribute('placeholder', t[key]);
  });
  
  // Update select options (Group Size, Hotel Type)
  let fGroup = document.getElementById('fGroup');
  if(fGroup) {
      fGroup.options[0].text = t.grp_solo;
      fGroup.options[1].text = t.grp_couple;
      fGroup.options[2].text = t.grp_family;
      fGroup.options[3].text = t.grp_group;
  }
  let fHotel = document.getElementById('fHotel');
  if(fHotel) {
      fHotel.options[0].text = t.hotel_budget;
      fHotel.options[1].text = t.hotel_mid;
      fHotel.options[2].text = t.hotel_lux;
  }

  // Update JS driven text if they match current state
  let sts = document.getElementById('apiStatus');
  if(typeof backendOK !== 'undefined' && backendOK) {
    if(sts) sts.innerText = t.api_status_ok + (sts.innerText.split('—')[1] || '').trim();
    if(document.getElementById('chatApiStatus')) document.getElementById('chatApiStatus').innerText = t.chat_api_conn;
  } else {
    if(sts) sts.innerText = t.api_status_err;
    if(document.getElementById('chatApiStatus')) document.getElementById('chatApiStatus').innerText = t.chat_api_off;
  }
}

function autoDetectLang() {
  let saved = localStorage.getItem('lang');
  if(saved && translations[saved]) {
    currentLang = saved;
    applyTranslations();
  } else {
    let browserLang = navigator.language || navigator.userLanguage;
    if(browserLang.startsWith('te')) { currentLang = 'te'; applyTranslations(); }
    else if(browserLang.startsWith('hi')) { currentLang = 'hi'; applyTranslations(); }
    else { currentLang = 'en'; applyTranslations(); }
  }
}

// Click outside to close settings
document.addEventListener('click', function(e) {
  let d = document.querySelector('.settings-dropdown');
  let openMenu = document.querySelector('.settings-menu.open');
  if(openMenu && d && !d.contains(e.target)) {
    openMenu.classList.remove('open');
  }
});
"""

text = text.replace('// Auto-init on page load\nwindow.addEventListener("DOMContentLoaded", initHome);', js_code + '\n// Auto-init on page load\nwindow.addEventListener("DOMContentLoaded", initHome);\nwindow.addEventListener("DOMContentLoaded", autoDetectLang);')

# 5. Patch JS inline references
text = text.replace("toast('Check days and budget values','error')", "toast(translations[currentLang].toast_err_days, 'error')")
text = text.replace("toast('✅ Itinerary generated by FastAPI ML models!','success')", "toast(translations[currentLang].toast_gen_success, 'success')")
text = text.replace("toast('❌ Backend not reachable. Is uvicorn running?','error')", "toast(translations[currentLang].toast_err_offline, 'error')")
text = text.replace("status.textContent = `❌ Backend offline — start with: uvicorn app:app --reload  (then refresh)`;", "status.textContent = translations[currentLang].api_status_err;")
text = text.replace("status.textContent = `✅ Backend connected — ${data.message||'FastAPI running'}`;", "status.textContent = translations[currentLang].api_status_ok + (data.message||'FastAPI running');")
text = text.replace("chatSt.textContent = '● Backend Offline';", "chatSt.textContent = translations[currentLang].chat_api_off;")
text = text.replace("chatSt.textContent = '● FastAPI Connected';", "chatSt.textContent = translations[currentLang].chat_api_conn;")

# Let's also translate the chat offline warning string if possible, or just ignore for now as it's complex string interpolation
# I'll just leave local chatbot strings mostly intact, or replace some hardcoded parts.
text = text.replace("'✅ FastAPI connected — full ML responses active!'", "(translations[currentLang].toast_gen_success ? '✅ FastAPI connected' : '✅ FastAPI connected')") # minor bypass
text = text.replace("'⚠️ Start FastAPI (uvicorn app:app --reload) for live ML results.'", "translations[currentLang].chat_offline_warn")


with open('c:/Users/somu5/Downloads/final_no_auth/index.html', 'w', encoding='utf-8') as f:
    f.write(text)

print("Updated index.html successfully.")
