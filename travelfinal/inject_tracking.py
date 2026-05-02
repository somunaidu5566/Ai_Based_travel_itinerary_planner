import re

with open('c:/Users/somu5/Downloads/final_no_auth/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# CSS injection
css_snippet = """
.track-card{background:var(--surface);border:1px solid rgba(0,201,167,.3);border-radius:16px;padding:26px;margin-top:20px;display:flex;flex-direction:column;gap:15px;}
.track-header{display:flex;align-items:center;gap:10px;margin-bottom:5px;}
.track-title{font-size:.92rem;font-weight:600;}
.track-desc{font-size:.8rem;color:var(--muted);line-height:1.5;}
.track-btn{align-self:flex-start;background:rgba(0,201,167,.15);border:1px solid rgba(0,201,167,.4);color:var(--teal);padding:10px 18px;border-radius:10px;font-family:'DM Sans',sans-serif;font-size:.85rem;font-weight:600;cursor:pointer;transition:all .2s;display:flex;align-items:center;gap:8px;}
.track-btn:hover{background:rgba(0,201,167,.25);}
.track-btn.stop{background:rgba(224,92,42,.15);border-color:rgba(224,92,42,.4);color:var(--danger);}
.track-btn.stop:hover{background:rgba(224,92,42,.25);}
.telemetry-grid{display:none;grid-template-columns:1fr 1fr;gap:12px;background:var(--surface2);border:1px solid var(--border);border-radius:12px;padding:16px;}
.telemetry-grid.show{display:grid;}
.tel-item{display:flex;flex-direction:column;gap:4px;}
.tel-label{font-family:'Space Mono',monospace;font-size:.65rem;color:var(--muted);text-transform:uppercase;letter-spacing:1px;}
.tel-val{font-size:.9rem;font-weight:600;color:var(--text);font-family:'Space Mono',monospace;}
.share-link-box{display:none;align-items:center;justify-content:space-between;background:var(--surface2);border:1px dashed var(--accent);border-radius:10px;padding:12px 16px;margin-top:10px;}
.share-link-box.show{display:flex;}
.share-url{font-family:'Space Mono',monospace;font-size:.8rem;color:var(--accent);word-break:break-all;}
.copy-btn{background:transparent;border:none;color:var(--muted);cursor:pointer;font-size:1rem;transition:color .2s;}
.copy-btn:hover{color:var(--text);}
"""
html = html.replace("</style>", css_snippet + "\n</style>")

# HTML injection at the end of #results
html_snippet = """
      <!-- LIVE TRACKING -->
      <div class="track-card">
        <div class="track-header">
          <span class="badge teal" data-i18n="track_badge">LIVE SAFETY</span>
          <span class="track-title" data-i18n="track_title">Live Location Sharing</span>
        </div>
        <div class="track-desc" data-i18n="track_desc">Traveling solo or want to keep your family updated? Start live tracking to generate a private, shareable link of your real-time GPS location.</div>
        
        <button class="track-btn" id="trackBtn" onclick="toggleTracking()">
          <span class="api-dot" style="animation:none;background:currentColor;" id="trackDot"></span>
          <span id="trackBtnText" data-i18n="track_btn_start">Start Live Tracking</span>
        </button>

        <div class="telemetry-grid" id="telGrid">
          <div class="tel-item"><span class="tel-label" data-i18n="tel_lat">Latitude</span><span class="tel-val" id="telLat">--</span></div>
          <div class="tel-item"><span class="tel-label" data-i18n="tel_lng">Longitude</span><span class="tel-val" id="telLng">--</span></div>
          <div class="tel-item"><span class="tel-label" data-i18n="tel_acc">Accuracy</span><span class="tel-val" id="telAcc">--</span></div>
          <div class="tel-item"><span class="tel-label" data-i18n="tel_spd">Speed</span><span class="tel-val" id="telSpd">--</span></div>
        </div>

        <div class="share-link-box" id="shareBox">
          <div>
            <div style="font-size:.75rem;color:var(--muted);margin-bottom:4px;" data-i18n="share_label">Share this link with family/friends:</div>
            <div class="share-url" id="shareUrl">http://localhost:8000/track?session=</div>
          </div>
          <button class="copy-btn" onclick="copyShareLink()" title="Copy Link">📋</button>
        </div>
      </div>
"""
html = html.replace('    </div><!-- /results -->', html_snippet + '\n    </div><!-- /results -->')

# JS injection before </script>
js_snippet = """
let watchId = null;

function toggleTracking() {
  const btn = document.getElementById('trackBtn');
  const txt = document.getElementById('trackBtnText');
  const dot = document.getElementById('trackDot');
  const grid = document.getElementById('telGrid');
  const share = document.getElementById('shareBox');

  const t = translations[currentLang] || translations['en'];

  if (watchId) {
    navigator.geolocation.clearWatch(watchId);
    watchId = null;
    toast(t.track_stopped || "Tracking stopped", "info");
    
    btn.classList.remove('stop');
    txt.innerText = t.track_btn_start || "Start Live Tracking";
    dot.style.animation = "none";
    grid.classList.remove('show');
    share.classList.remove('show');
    
    document.getElementById('telLat').innerText = "--";
    document.getElementById('telLng').innerText = "--";
    document.getElementById('telAcc').innerText = "--";
    document.getElementById('telSpd').innerText = "--";
  } else {
    if (!navigator.geolocation) {
      toast("Geolocation is not supported by your browser.", "error");
      return;
    }
    
    btn.classList.add('stop');
    txt.innerText = t.track_btn_stop || "Stop Tracking";
    dot.style.animation = "pulse 1.5s infinite";
    grid.classList.add('show');
    share.classList.add('show');
    
    const sessionId = Math.random().toString(36).substring(2, 9).toUpperCase();
    document.getElementById('shareUrl').innerText = window.location.origin + "/track?session=" + sessionId;
    
    toast(t.track_started || "Live tracking started. Location shared.", "success");

    watchId = navigator.geolocation.watchPosition(
      (pos) => {
        document.getElementById('telLat').innerText = pos.coords.latitude.toFixed(6);
        document.getElementById('telLng').innerText = pos.coords.longitude.toFixed(6);
        document.getElementById('telAcc').innerText = "±" + Math.round(pos.coords.accuracy) + "m";
        document.getElementById('telSpd').innerText = pos.coords.speed && pos.coords.speed > 0 ? Math.round(pos.coords.speed * 3.6) + " km/h" : "0 km/h";
      },
      (err) => {
        toast("Location error: " + err.message, "error");
        toggleTracking(); 
      },
      { enableHighAccuracy: true, maximumAge: 0 }
    );
  }
}

function copyShareLink() {
  const url = document.getElementById('shareUrl').innerText;
  navigator.clipboard.writeText(url).then(() => {
    const t = translations[currentLang] || translations['en'];
    toast(t.track_copied || "Link copied to clipboard!", "success");
  });
}
"""
html = html.replace('// Auto-init on page load', js_snippet + '\n// Auto-init on page load')

# i18n Dictionary Injection
# Add english
html = html.replace('hotel_lux: "Luxury (₹₹₹)"\n  },', 'hotel_lux: "Luxury (₹₹₹)",\n    track_badge: "LIVE SAFETY",\n    track_title: "Live Location Sharing",\n    track_desc: "Traveling solo or want to keep your family updated? Start live tracking to generate a private, shareable link of your real-time GPS location.",\n    track_btn_start: "Start Live Tracking",\n    track_btn_stop: "Stop Tracking",\n    tel_lat: "Latitude",\n    tel_lng: "Longitude",\n    tel_acc: "Accuracy",\n    tel_spd: "Speed",\n    share_label: "Share this link with family/friends:",\n    track_stopped: "Tracking stopped",\n    track_started: "Live tracking started. Location shared.",\n    track_copied: "Link copied to clipboard!"\n  },')

# Add telugu
html = html.replace('hotel_lux: "విలాసవంతమైన (₹₹₹)"\n  },', 'hotel_lux: "విలాసవంతమైన (₹₹₹)",\n    track_badge: "లైవ్ సేఫ్టీ",\n    track_title: "లైవ్ లొకేషన్ షేరింగ్",\n    track_desc: "ఒంటరిగా ప్రయాణిస్తున్నారా లేదా మీ కుటుంబానికి ఎప్పటికప్పుడు సమాచారం అందించాలనుకుంటున్నారా? మీ నిజ-సమయ GPS స్థానం యొక్క ప్రైవేట్ లింక్‌ను రూపొందించడానికి ప్రారంభించండి.",\n    track_btn_start: "లైవ్ ట్రాకింగ్ ప్రారంభించండి",\n    track_btn_stop: "ట్రాకింగ్ ఆపు",\n    tel_lat: "అక్షాంశం",\n    tel_lng: "రేఖాంశం",\n    tel_acc: "ఖచ్చితత్వం",\n    tel_spd: "వేగం",\n    share_label: "ఈ లింక్‌ను కుటుంబం/స్నేహితులతో పంచుకోండి:",\n    track_stopped: "ట్రాకింగ్ ఆగిపోయింది",\n    track_started: "లైవ్ ట్రాకింగ్ ప్రారంభించబడింది. స్థానం భాగస్వామ్యం చేయబడింది.",\n    track_copied: "లింక్ కాపీ చేయబడింది!"\n  },')

# Add hindi
html = html.replace('hotel_lux: "लक्ज़री (₹₹₹)"\n  }', 'hotel_lux: "लक्ज़री (₹₹₹)",\n    track_badge: "लाइव सेफ्टी",\n    track_title: "लाइव लोकेशन शेयरिंग",\n    track_desc: "अकेले यात्रा कर रहे हैं या अपने परिवार को अपडेट रखना चाहते हैं? अपने रीयल-टाइम GPS स्थान का एक निजी लिंक जेनरेट करने के लिए लाइव ट्रैकिंग प्रारंभ करें।",\n    track_btn_start: "लाइव ट्रैकिंग प्रारंभ करें",\n    track_btn_stop: "ट्रैकिंग रोकें",\n    tel_lat: "अक्षांश",\n    tel_lng: "देशांतर",\n    tel_acc: "सटीकता",\n    tel_spd: "गति",\n    share_label: "इस लिंक को परिवार/दोस्तों के साथ साझा करें:",\n    track_stopped: "ट्रैकिंग बंद",\n    track_started: "लाइव ट्रैकिंग शुरू हुई। लोकेशन शेयर किया गया।",\n    track_copied: "लिंक कॉपी किया गया!"\n  }')

with open('c:/Users/somu5/Downloads/final_no_auth/index.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("Injected live tracking successfully.")
