import streamlit as st
import google.generativeai as genai
from PIL import Image
import os
import time

# --- 1. KONFIGURASI HALAMAN & LUXURY UI ---
st.set_page_config(page_title="Nexus Visionary AI", page_icon="👁️", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');
        html, body, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif; }
        
        .gradient-text {
            background: linear-gradient(135deg, #00C9FF 0%, #92FE9D 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 800; font-size: 3.2rem; margin-bottom: 5px; text-align: center;
        }
        .subtitle { color: #A0AEC0; font-size: 1.1rem; text-align: center; margin-bottom: 40px; font-weight: 400; }
        
        .stButton>button {
            border-radius: 12px; font-weight: 600; transition: all 0.3s ease;
            border: 1px solid rgba(0, 201, 255, 0.3); background-color: transparent;
        }
        .stButton>button:hover {
            transform: translateY(-2px); box-shadow: 0 6px 20px rgba(0, 201, 255, 0.2);
            border-color: rgba(0, 201, 255, 0.8);
        }
        [data-testid="baseButton-primary"] {
            background: linear-gradient(135deg, #00C9FF 0%, #92FE9D 100%);
            color: #000000; border: none; font-size: 1.1rem;
        }
        
        /* Styling Tabs biar rapi */
        .stTabs [data-baseweb="tab-list"] {
            gap: 10px;
        }
        .stTabs [data-baseweb="tab"] {
            height: 50px; border-radius: 10px 10px 0 0;
        }
    </style>
""", unsafe_allow_html=True)

# --- 2. SETTING API KEY ---
if "GOOGLE_API_KEY" in st.secrets:
    genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])
else:
    st.error("⚠️ API Key tidak ditemukan di secrets.toml!")

# --- 3. LOGIC ENGINE (AUTO-DETECT MODEL) ---
def get_gemini_response(input_text, image):
    model_hidup = None
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            if 'flash' in m.name.lower() or 'pro' in m.name.lower() or 'vision' in m.name.lower():
                model_hidup = m.name
                break
    
    if not model_hidup:
        model_hidup = "gemini-1.5-flash"
        
    model = genai.GenerativeModel(model_hidup)
    
    if input_text != "":
        response = model.generate_content([input_text, image])
    else:
        response = model.generate_content(["Tolong deskripsikan gambar ini secara detail.", image])
    return response.text

# --- 4. TAMPILAN UI UTAMA ---
st.markdown('<p class="gradient-text">👁️ Nexus Visionary AI</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Enterprise-Grade Multimodal Intelligence: Berikan AI Mata untuk Membaca Dunia Visual</p>', unsafe_allow_html=True)

col1, col2 = st.columns([1.1, 1], gap="large")

# Variabel untuk nampung gambar dari sumber manapun
img_to_process = None

with col1:
    st.markdown("### 📸 1. Sumber Visual")
    
    # FITUR DEWA: TABS UPLOAD vs WEBCAM
    tab1, tab2 = st.tabs(["📁 Upload File", "📸 Kamera Langsung"])
    
    with tab1:
        uploaded_file = st.file_uploader("Seret & lepas gambar di sini (JPG, PNG)", type=["jpg", "jpeg", "png"], label_visibility="collapsed")
        if uploaded_file:
            img_to_process = uploaded_file
            
    with tab2:
        camera_file = st.camera_input("Jepret foto langsung!")
        if camera_file:
            img_to_process = camera_file

    # Tampilkan preview gambar yang terpilih
    if img_to_process is not None:
        image = Image.open(img_to_process)
        st.image(image, caption="Visual siap dianalisis", use_container_width=True, clamp=True)
        if "img_loaded" not in st.session_state or st.session_state.img_loaded != img_to_process.name:
            st.toast("Gambar berhasil ditangkap!", icon="✅")
            st.session_state.img_loaded = img_to_process.name

with col2:
    st.markdown("### 🧠 2. Instruksi Analisis")
    
    st.markdown("<span style='color:#888;'>💡 <b>Pilih Mode Cepat:</b></span>", unsafe_allow_html=True)
    preset_cols = st.columns(3)
    
    # Default prompt statis biar gampang diakses di tombol
    if "prompt_text" not in st.session_state:
        st.session_state.prompt_text = ""
        
    with preset_cols[0]:
        if st.button("📝 Ekstrak Teks", use_container_width=True):
            st.session_state.prompt_text = "Tuliskan kembali SEMUA teks yang ada di dalam gambar ini dengan format yang rapi. Jika ini struk belanja atau invoice, buatkan dalam bentuk tabel harga."
    with preset_cols[1]:
        if st.button("🔍 Cek Detail", use_container_width=True):
            st.session_state.prompt_text = "Deskripsikan secara sangat detail apa saja yang ada di dalam gambar ini. Jika ada objek utama, sebutkan ciri-cirinya."
    with preset_cols[2]:
        if st.button("💻 Cek Kodingan", use_container_width=True):
            st.session_state.prompt_text = "Baca kodingan atau pesan error di gambar ini. Jelaskan dengan bahasa Indonesia yang mudah dimengerti di mana letak kesalahannya, dan berikan solusi kodingan yang benarnya."

    user_prompt = st.text_area("Atau ketik instruksi spesifik Anda di sini:", value=st.session_state.prompt_text, height=120, placeholder="Contoh: 'Apa nama makanan di gambar ini dan bagaimana resepnya?'")
    
    st.markdown("<br>", unsafe_allow_html=True)
    submit = st.button("🚀 Jalankan Analisis Visionary", type="primary", use_container_width=True)

    if submit:
        if img_to_process is not None:
            with st.spinner("Mata AI sedang membedah piksel gambar..."):
                try:
                    time.sleep(0.5)
                    response = get_gemini_response(user_prompt, image)
                    st.toast("Analisis selesai!", icon="✨")
                    
                    st.markdown("---")
                    st.markdown("### 🎯 Hasil Analisis:")
                    st.info(response)
                    
                    # FITUR DEWA 2: DOWNLOAD HASIL!
                    st.download_button(
                        label="📥 Download Hasil Analisis (.txt)",
                        data=response,
                        file_name="Nexus_Visionary_Result.txt",
                        mime="text/plain",
                        use_container_width=True
                    )
                    
                except Exception as e:
                    st.error(f"Terjadi kesalahan saat menghubungi satelit Google: {e}")
        else:
            st.error("⚠️ Bosku belum ngasih gambar! Pilih tab Upload atau Kamera di sebelah kiri dulu.")

# --- FOOTER ---
st.markdown("---")
st.caption("🔒 Privacy Note: Gambar hanya diproses sementara untuk analisis via API dan tidak disimpan di server aplikasi.")