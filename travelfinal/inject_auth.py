import re

with open('c:/Users/somu5/Downloads/final_no_auth/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Inject Auth CSS
auth_css = """
.auth-wrapper{position:fixed;inset:0;background:var(--bg);display:flex;align-items:center;justify-content:center;z-index:9000;transition:opacity .4s, visibility .4s;}
.auth-wrapper.hidden{opacity:0;visibility:hidden;}
.auth-card{background:var(--surface);border:1px solid var(--border);border-radius:24px;width:100%;max-width:420px;padding:40px;box-shadow:0 24px 60px rgba(0,0,0,.6);position:relative;overflow:hidden;}
.auth-card::before{content:'';position:absolute;top:-50px;left:-50px;width:150px;height:150px;background:var(--accent);filter:blur(100px);opacity:.2;border-radius:50%;}
.auth-title{font-family:'Playfair Display',serif;font-size:2rem;font-weight:900;margin-bottom:8px;text-align:center;}
.auth-subtitle{font-size:.9rem;color:var(--muted);text-align:center;margin-bottom:30px;}
.auth-form{display:flex;flex-direction:column;gap:18px;}
.auth-inp{width:100%;background:var(--surface2);border:1px solid var(--border);border-radius:12px;padding:14px 16px;color:var(--text);font-family:'DM Sans',sans-serif;font-size:.95rem;outline:none;transition:border .2s;}
.auth-inp:focus{border-color:var(--accent);}
.auth-btn{width:100%;background:linear-gradient(135deg,var(--accent),var(--accent2));border:none;border-radius:12px;padding:16px;color:#fff;font-family:'DM Sans',sans-serif;font-size:1rem;font-weight:700;cursor:pointer;transition:transform .2s;}
.auth-btn:hover{transform:translateY(-2px);}
.auth-switch{text-align:center;font-size:.85rem;color:var(--muted);margin-top:20px;}
.auth-switch span{color:var(--accent);cursor:pointer;font-weight:600;}
"""
html = html.replace("</style>", auth_css + "\n</style>")

# 2. Inject Auth HTML
auth_html = """
<div class="auth-wrapper" id="authWrapper">
  <div class="auth-card" id="loginCard">
    <div class="auth-title">Welcome Back</div>
    <div class="auth-subtitle">Login to access Jatayu AI Planner</div>
    <div class="auth-form">
      <input type="email" class="auth-inp" id="logEmail" placeholder="Email Address">
      <input type="password" class="auth-inp" id="logPass" placeholder="Password">
      <button class="auth-btn" id="logBtn" onclick="doLogin()">Login via MySQL</button>
    </div>
    <div class="auth-switch">New here? <span onclick="toggleAuth('register')">Create an Account</span></div>
  </div>

  <div class="auth-card" id="regCard" style="display:none;">
    <div class="auth-title">Join Jatayu</div>
    <div class="auth-subtitle">Create a new account</div>
    <div class="auth-form">
      <input type="text" class="auth-inp" id="regName" placeholder="Full Name">
      <input type="email" class="auth-inp" id="regEmail" placeholder="Email Address">
      <input type="password" class="auth-inp" id="regPass" placeholder="Password">
      <button class="auth-btn" id="regBtn" onclick="doRegister()">Register Now</button>
    </div>
    <div class="auth-switch">Already have an account? <span onclick="toggleAuth('login')">Login Here</span></div>
  </div>
</div>
"""
html = html.replace("<body>\n", "<body>\n" + auth_html)

# 3. Inject Auth JS logic
auth_js = """
function toggleAuth(mode) {
  document.getElementById('loginCard').style.display = mode === 'login' ? 'block' : 'none';
  document.getElementById('regCard').style.display = mode === 'register' ? 'block' : 'none';
}

async function doLogin() {
  const email = document.getElementById('logEmail').value;
  const pass = document.getElementById('logPass').value;
  if(!email || !pass) return toast("Enter email and password", "error");
  
  const btn = document.getElementById('logBtn');
  btn.innerText = "Authenticating...";
  
  try {
    const res = await fetch(API_BASE + '/api/login', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({email: email, password: pass})
    });
    const data = await res.json();
    if(res.ok) {
      localStorage.setItem('token', data.access_token);
      localStorage.setItem('userName', data.user.name);
      completeLogin(data.user.name);
      toast("Welcome back, " + data.user.name + "!", "success");
    } else {
      toast(data.detail || "Login failed", "error");
    }
  } catch(e) {
    toast("Server error: " + e.message, "error");
  } finally {
    btn.innerText = "Login via MySQL";
  }
}

async function doRegister() {
  const name = document.getElementById('regName').value;
  const email = document.getElementById('regEmail').value;
  const pass = document.getElementById('regPass').value;
  if(!name || !email || !pass) return toast("Fill all fields", "error");
  
  const btn = document.getElementById('regBtn');
  btn.innerText = "Registering...";
  
  try {
    const res = await fetch(API_BASE + '/api/register', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({name: name, email: email, password: pass})
    });
    const data = await res.json();
    if(res.ok) {
      toast("Registration successful. Please login.", "success");
      toggleAuth('login');
      document.getElementById('logEmail').value = email;
    } else {
      toast(data.detail || "Registration failed", "error");
    }
  } catch(e) {
    toast("Server error: " + e.message, "error");
  } finally {
    btn.innerText = "Register Now";
  }
}

function completeLogin(name) {
  document.getElementById('authWrapper').classList.add('hidden');
  document.getElementById('userNameLabel').innerText = name;
  const avatar = document.querySelector('.avatar');
  if (avatar) avatar.innerText = name.charAt(0).toUpperCase();
}

function doLogout() {
  localStorage.removeItem('token');
  localStorage.removeItem('userName');
  document.getElementById('authWrapper').classList.remove('hidden');
  document.getElementById('logPass').value = '';
  toast("Logged out successfully", "info");
}

function checkAuthOnLoad() {
  const token = localStorage.getItem('token');
  const name = localStorage.getItem('userName');
  if(token && name) {
    completeLogin(name);
  } else {
    document.getElementById('authWrapper').classList.remove('hidden');
  }
}
"""
html = html.replace("// --- i18n Dictionary ---", auth_js + "\n// --- i18n Dictionary ---")

html = html.replace('<div class="user-name">', '<div class="user-name" id="userNameLabel">')
html = html.replace('class="logout-btn"', 'class="logout-btn" onclick="doLogout()"')
html = html.replace('window.addEventListener("DOMContentLoaded", initHome);', 'window.addEventListener("DOMContentLoaded", initHome);\nwindow.addEventListener("DOMContentLoaded", checkAuthOnLoad);')

with open('c:/Users/somu5/Downloads/final_no_auth/index.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("Injected auth correctly.")
