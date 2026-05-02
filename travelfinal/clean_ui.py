import re

with open('c:/Users/somu5/Downloads/final_no_auth/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Remove the localhost reference
html = re.sub(r'<code style="color:var\(--accent\);.*?>http://localhost:8000</code>', '', html)

# Remove the algorithm badges 
html = re.sub(r'<span class="badge .*?">.*?</span>', '', html)

# Clean up english translation
html = html.replace(
    'hero_desc: "Fill in your trip details. All results come live from your FastAPI ML backend. Open this page at",',
    'hero_desc: "Fill in your trip details. Our Artificial Intelligence models will instantly generate your personalized travel itinerary.",'
)
# Clean up telugu
html = html.replace(
    'hero_desc: "మీ ట్రిప్ వివరాలను పూరించండి. మీ FastAPI ML బ్యాకెండ్ నుండి అన్ని ఫలితాలు ప్రత్యక్షంగా వస్తాయి. ఈ పేజీని ఇక్కడ తెరవండి",',
    'hero_desc: "మీ పర్యటన వివరాలను పూరించండి. మా AI మీ కోసం వ్యక్తిగతీకరించిన ప్రయాణ ప్రణాళికను తక్షణమే రూపొందిస్తుంది.",'
)
# Clean up hindi
html = html.replace(
    'hero_desc: "अपनी यात्रा का विवरण भरें। सभी परिणाम आपके FastAPI ML बैकएंड से लाइव आते हैं। इस पेज को यहाँ खोलें",',
    'hero_desc: "अपनी यात्रा का विवरण भरें। हमारा AI तुरंत आपकी व्यक्तिगत यात्रा योजना तैयार करेगा।",'
)

# Clean out developer hints in forms
html = html.replace('<div class="form-card-tag">// Trip Parameters → ML Feature Inputs → FastAPI /plan</div>', '')
html = html.replace('<span style="color:var(--teal);font-size:.65rem;" data-i18n="f_style_nlp">(NLP Intent Input)</span>', '')
html = html.replace('<span style="color:var(--teal);font-size:.65rem;" data-i18n="f_hotel_nlp">(Budget model input)</span>', '')

# Clean out FastAPI references in buttons
html = html.replace('🤖 Generate ML Itinerary via FastAPI', '🤖 Generate AI Itinerary')
html = html.replace('🤖 FastAPI ద్వారా ML ప్రయాణ ప్రణాళికను రూపొందించండి', '🤖 AI ప్రయాణ ప్రణాళికను రూపొందించండి')
html = html.replace('🤖 FastAPI के माध्यम से ML यात्रा योजना जनरेट करें', '🤖 AI यात्रा योजना बनाएं')

with open('c:/Users/somu5/Downloads/final_no_auth/index.html', 'w', encoding='utf-8') as f:
    f.write(html)
print("Finished cleaning UI tags")
