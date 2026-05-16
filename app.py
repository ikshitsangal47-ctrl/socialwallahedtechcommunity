import streamlit as st
import streamlit.components.v1 as components
import random
import smtplib
from email.mime.text import MIMEText
import time
import requests

# --- CONFIGURATION ---
st.set_page_config(page_title="Social Wallah | Student Portal", layout="centered")

# --- SET YOUR CREDENTIALS HERE ---
SENDER_EMAIL = "ikshitsangal47@gmail.com"
SENDER_PASSWORD = "svcg lazo cyzb dead" # 16 letter ka Google App Password (bina space ke)

# Teri Asli Google Script URL
SCRIPT_URL = "https://script.google.com/macros/s/AKfycbzE23nS2IS-92Yr7r56FJR7UaQ5Xm5-7v31mP8FJKCoLykIGaxJYWA-gwe1vUhx4axzyA/exec"

# --- EMAIL SENDING FUNCTION ---
def send_otp_email(receiver_email, otp):
    msg = MIMEText(f"Bhai, tera SOCIAL WALLAH login OTP ye hai: {otp}\n\nKisi ke sath share mat karna!")
    msg['Subject'] = '🔑 Social Wallah Verification Code'
    msg['From'] = SENDER_EMAIL
    msg['To'] = receiver_email

    try:
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, receiver_email, msg.as_string())
        server.quit()
        return True
    except:
        return False

# --- FUNCTION TO FETCH LIVE NOTICE FROM SHEET (CELL A1) ---
def get_live_notice():
    try:
        # Yeh tumhari sheet se Cell A1 ka live notification text uthayega
        response = requests.get(f"{SCRIPT_URL}?action=getStatus")
        if response.status_code == 200:
            return response.text.strip()
    except:
        pass
    return "Welcome to Social Wallah Student Portal! 👍" # Backup text agar net down ho

# --- SESSION STATES ---
if "auth_status" not in st.session_state:
    st.session_state.auth_status = "loading"
if "generated_otp" not in st.session_state:
    st.session_state.generated_otp = None
if "student_name" not in st.session_state:
    st.session_state.student_name = ""
if "student_phone" not in st.session_state:
    st.session_state.student_phone = ""
if "student_email" not in st.session_state:
    st.session_state.student_email = ""

# --- 1. 5-SECOND LOADING ANIMATION ---
if st.session_state.auth_status == "loading":
    placeholder = st.empty()
    with placeholder.container():
        components.html("""
            <div style="display:flex; flex-direction:column; justify-content:center; align-items:center; height:90vh; background:#000; color:#D4AF37; font-family:sans-serif;">
                <div style="border: 8px solid #333; border-top: 8px solid #D4AF37; border-radius: 50%; width: 60px; height: 60px; animation: spin 1s linear infinite;"></div>
                <h1 style="margin-top:20px; letter-spacing:5px;">SOCIAL WALLAH</h1>
                <p style="color:#666;">Taiyari Jeet Ki...</p>
            </div>
            <style>
                @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
            </style>
        """, height=600)
    time.sleep(5)
    st.session_state.auth_status = "login"
    st.rerun()

# --- CUSTOM CSS ---
custom_style = """
<style>
    body { background: #000; color: #fff; font-family: sans-serif; }
    .gold { color: #D4AF37; }
    .glass { background: rgba(255,255,255,0.05); border: 1px solid #D4AF37; border-radius: 15px; padding: 25px; margin-bottom: 20px; }
    .stButton>button { background: #D4AF37 !important; color: #000 !important; font-weight: bold !important; width: 100%; border-radius: 8px !important; border: none !important; padding: 10px !important;}
    input { background: #000 !important; color: #fff !important; border: 1px solid #333 !important; }
</style>
<h1 style="text-align:center; color:#D4AF37; letter-spacing:5px; font-weight:bold; font-size:35px; margin-bottom:30px;">SOCIAL WALLAH</h1>
"""
st.markdown(custom_style, unsafe_allow_html=True)

# --- 2. LOGIN PHASE ---
if st.session_state.auth_status == "login":
    with st.container():
        st.markdown('<div class="glass">', unsafe_allow_html=True)
        st.markdown("<h3 style='text-align:center; color:#D4AF37; margin-bottom:15px;'>STUDENT REGISTRATION / LOGIN</h3>", unsafe_allow_html=True)
        
        name = st.text_input("Full Name", placeholder="Enter your name")
        phone = st.text_input("Mobile Number", placeholder="10 Digit Number", max_chars=10)
        email = st.text_input("Gmail Address", placeholder="username@gmail.com")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        if st.button("SEND OTP TO GMAIL"):
            if not name or len(phone) != 10 or not phone.isdigit() or "@" not in email or "." not in email:
                st.error("Bhai Poora Form Sahi Se Bharo! Name, 10-digit Phone aur Valid Email zaroori hai.")
            else:
                otp = random.randint(100000, 999999)
                st.session_state.generated_otp = otp
                st.session_state.student_name = name
                st.session_state.student_phone = phone
                st.session_state.student_email = email
                
                with st.spinner("Processing... Data Sheet me save ho raha hai aur OTP bheja ja raha hai..."):
                    # Google Sheet me data save karna
                    try:
                        sheet_url = f"{SCRIPT_URL}?action=register&name={name}&phone={phone}&utr=Email_OTP_User"
                        requests.get(sheet_url)
                    except:
                        pass
                    
                    mail_sent = send_otp_email(email, otp)
                
                if mail_sent:
                    st.success(f"Data Saved & OTP successfully sent to {email}!")
                else:
                    st.warning(f"Data Saved to Sheet! (Gmail setup pending - Testing Code: {otp})")
                
                st.session_state.auth_status = "otp_verify"
                st.sidebar.write(f"Debug OTP: {otp}")
                time.sleep(2)
                st.rerun()
                
        # UPI Payment Section
        st.markdown("<hr style='border:0.5px solid #333; margin:20px 0;'>", unsafe_allow_html=True)
        st.image("https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=upi://pay?pa=7248365731@upi", width=150)
        st.markdown("<p style='text-align:center; font-size:12px; color:#D4AF37;'>UPI ID: 7248365731</p>", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

# --- 3. OTP VERIFICATION PHASE ---
elif st.session_state.auth_status == "otp_verify":
    with st.container():
        st.markdown('<div class="glass">', unsafe_allow_html=True)
        st.info(f"OTP sent to: {st.session_state.student_email}")
        user_otp = st.text_input("Enter 6-Digit Email OTP", placeholder="XXXXXX", max_chars=6)
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("VERIFY & ENTER"):
                if user_otp == str(st.session_state.generated_otp):
                    st.session_state.auth_status = "verified"
                    st.balloons()
                    st.rerun()
                else:
                    st.error("❌ Galat OTP hai bhai, firse check kar!")
        with col2:
            if st.button("BACK / CHANGE DETAILS"):
                st.session_state.auth_status = "login"
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

# --- 4. MAIN DASHBOARD PHASE (Instant Entry + Live Sheet Notice) ---
elif st.session_state.auth_status == "verified":
    
    # --- AUTOMATIC HIGH QUALITY SLIDESHOW ---
    slideshow_html = """
    <div style="width:100%; height:220px; overflow:hidden; border-radius:15px; border:1px solid #D4AF37; margin-bottom:20px;">
        <img id="slider" src="https://images.unsplash.com/photo-1434030216411-0b793f4b4173?auto=format&fit=crop&w=800&q=80" style="width:100%; height:100%; object-fit:cover; transition: all 0.5s ease-in-out;">
    </div>
    <script>
        const images = [
            "https://images.unsplash.com/photo-1434030216411-0b793f4b4173?auto=format&fit=crop&w=800&q=80",
            "https://images.unsplash.com/photo-1522202176988-66273c2fd55f?auto=format&fit=crop&w=800&q=80",
            "https://images.unsplash.com/photo-1501504905252-473c47e087f8?auto=format&fit=crop&w=800&q=80"
        ];
        let i = 0;
        setInterval(() => {
            i = (i + 1) % images.length;
            document.getElementById('slider').src = images[i];
        }, 3500);
    </script>
    """
    components.html(slideshow_html, height=240)

    st.markdown(f"<h4 style='color:#D4AF37;'>Welcome, {st.session_state.student_name}! 👋</h4>", unsafe_allow_html=True)
    
    # --- 📢 LIVE NOTICE FROM GOOGLE SHEET (CELL A1) ---
    sheet_notice = get_live_notice()
    st.markdown(f'<div class="glass" style="border-left: 5px solid #D4AF37; padding:15px;">📢 <b>Notice From Admin:</b> {sheet_notice}</div>', unsafe_allow_html=True)

    # Study Material & Live Class Grid
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f'''<a href="https://drive.google.com/drive/folders/11tMHxngej4bq1hVKfiM-VDEYDhrz9kHx" target="_blank" style="text-decoration:none;">
            <div class="glass" style="text-align:center; height:120px; display:flex; flex-direction:column; justify-content:center; align-items:center;">
                <span style="font-size:25px;">📚</span><br><b style="color:#D4AF37; font-size:14px;">STUDY MATERIAL</b>
            </div>
        </a>''', unsafe_allow_html=True)
    with col2:
        st.markdown(f'''<a href="https://meet.google.com" target="_blank" style="text-decoration:none;">
            <div class="glass" style="text-align:center; height:120px; display:flex; flex-direction:column; justify-content:center; align-items:center; border-color:#dc2626;">
                <span style="font-size:25px;">🎥</span><br><b style="color:#dc2626; font-size:14px;">JOIN LIVE CLASS</b>
            </div>
        </a>''', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("LOGOUT"):
        st.session_state.auth_status = "login"
        st.rerun()