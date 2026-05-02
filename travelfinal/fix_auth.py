import re

with open('c:/Users/somu5/Downloads/final_no_auth/app.py', 'r', encoding='utf-8') as f:
    text = f.read()

text = text.replace('from passlib.context import CryptContext', 'import bcrypt')
text = text.replace('pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")\n', '')
text = text.replace('hashed_password = pwd_context.hash(user.password)', "salt = bcrypt.gensalt()\n    hashed_password = bcrypt.hashpw(user.password.encode('utf-8'), salt).decode('utf-8')")
text = text.replace('if not db_user or not pwd_context.verify(user.password, db_user[\'password_hash\']):', "if not db_user or not bcrypt.checkpw(user.password.encode('utf-8'), db_user['password_hash'].encode('utf-8')):")

with open('c:/Users/somu5/Downloads/final_no_auth/app.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("Fixed passlib error in app.py")
