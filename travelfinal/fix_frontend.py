import re

with open('c:/Users/somu5/Downloads/final_no_auth/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Fix 1: Add user-pill if missing
if 'class="user-pill"' not in html:
    html = html.replace(
        '<div class="nav-logo" data-i18n="nav_logo">Jatayu</div>',
        '<div class="nav-logo" data-i18n="nav_logo">Jatayu</div>\n    <div class="user-pill" id="userPill" style="display:none;">\n      <div class="avatar" id="avatarLetter">U</div>\n      <div class="user-name" id="userNameLabel">User</div>\n      <button class="logout-btn" onclick="doLogout()">Logout</button>\n    </div>'
    )

# Fix 2: Modify completeLogin to toggle user-pill display
html = html.replace(
    "document.getElementById('userNameLabel').innerText = name;",
    "const pill = document.getElementById('userPill'); if(pill) pill.style.display = 'flex';\n  document.getElementById('userNameLabel').innerText = name;"
)
html = html.replace(
    "const avatar = document.querySelector('.avatar');",
    "const avatar = document.getElementById('avatarLetter');"
)

# Fix 3: Modify doLogout to hide user-pill
html = html.replace(
    "document.getElementById('logPass').value = '';",
    "document.getElementById('logPass').value = '';\n  const pill = document.getElementById('userPill'); if(pill) pill.style.display = 'none';"
)

# Fix 4: Fix API Status overriding bug in i18n
html = re.sub(
    r"if\(typeof backendOK !== 'undefined' && backendOK\) \{.*?\} else \{.*?\}",
    """if(typeof backendOK !== 'undefined' && backendOK) {
    if(sts) sts.innerText = t.api_status_ok + (sts.innerText.split('—')[1] || '').trim();
    if(document.getElementById('chatApiStatus')) document.getElementById('chatApiStatus').innerText = t.chat_api_conn;
  }""",
    html, flags=re.DOTALL
)

with open('c:/Users/somu5/Downloads/final_no_auth/index.html', 'w', encoding='utf-8') as f:
    f.write(html)
print("Frontend bugs patched gracefully.")
