import time
import streamlit as st
from google import genai
from google.genai import types
from groq import Groq

# Sayfa tasarımı
st.set_page_config(page_title="Bela çözen 5", page_icon="🏴‍☠️")
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@700;900&family=Plus+Jakarta+Sans:wght@400;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

    /* ==========================================
       1. KABADAYI GECE KAHVESİ & BORDO KADİFE ARKA PLAN
       ========================================== */
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        background-color: #0d0708 !important;
        background-image: 
            radial-gradient(circle at 18% 15%, rgba(153, 27, 27, 0.34) 0%, transparent 45%),
            radial-gradient(circle at 85% 85%, rgba(217, 119, 6, 0.22) 0%, transparent 48%),
            repeating-linear-gradient(45deg, rgba(245, 158, 11, 0.025) 0px, rgba(245, 158, 11, 0.025) 1px, transparent 1px, transparent 14px) !important;
        background-attachment: fixed !important;
    }

    header[data-testid="stHeader"] {
        background: rgba(13, 7, 8, 0.82) !important;
        backdrop-filter: blur(10px) !important;
        border-bottom: 1px solid rgba(245, 158, 11, 0.28) !important;
    }

    [data-testid="stBottom"], [data-testid="stBottomBlockContainer"] {
        background: linear-gradient(to top, rgba(13, 7, 8, 0.96) 65%, transparent 100%) !important;
        padding-bottom: 15px !important;
    }

    /* ==========================================
       2. YEŞİLÇAM AFİŞİ & ALTIN VARAKLI BAŞLIK
       ========================================== */
    h1 {
        font-family: 'Cinzel', serif !important;
        background: linear-gradient(90deg, rgba(69, 10, 10, 0.92), rgba(127, 29, 29, 0.72), rgba(28, 16, 12, 0.92)) !important;
        border: 1.5px solid rgba(245, 158, 11, 0.55) !important;
        border-left: 7px solid #f59e0b !important;
        border-radius: 14px !important;
        padding: 16px 24px !important;
        color: #fef3c7 !important;
        font-weight: 900 !important;
        letter-spacing: 1px !important;
        text-shadow: 0 2px 12px rgba(245, 158, 11, 0.5), 0 3px 6px rgba(0, 0, 0, 0.85) !important;
        box-shadow: 0 10px 28px rgba(0, 0, 0, 0.65), inset 0 0 18px rgba(245, 158, 11, 0.14) !important;
        margin-bottom: 22px !important;
    }

    h2, h3 {
        font-family: 'Cinzel', serif !important;
        color: #fbbf24 !important;
        letter-spacing: 0.5px;
    }

    /* ==========================================
       3. SİLAH PATLATAN DÜŞÜNME ANİMASYONU (Yedi Bela Hüsnü)
       ========================================== */
    @keyframes gunRecoil {
        0%, 100% { transform: rotate(0deg) translateX(0px); }
        25% { transform: rotate(18deg) translateX(4px) scale(1.08); }
        50% { transform: rotate(-4deg) translateX(-1px); }
    }

    @keyframes muzzleBlast {
        0%, 15% { opacity: 0; transform: translateX(-8px) scale(0.4); }
        30% { opacity: 1; transform: translateX(0px) scale(1.3); }
        65% { opacity: 0.9; transform: translateX(16px) scale(1); }
        100% { opacity: 0; transform: translateX(28px) scale(0.6); }
    }

    .husnu-loader {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 10px 18px;
        background: linear-gradient(90deg, rgba(127, 29, 29, 0.45), rgba(28, 16, 12, 0.85));
        border: 1px solid rgba(245, 158, 11, 0.55);
        border-radius: 12px;
        width: fit-content;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.45);
    }

    .gun-emoji {
        display: inline-block;
        font-size: 1.45rem;
        transform-origin: bottom right;
        animation: gunRecoil 0.55s infinite ease-out;
    }

    .blast-emoji {
        display: inline-block;
        font-size: 1.25rem;
        animation: muzzleBlast 0.55s infinite ease-out;
        filter: drop-shadow(0 0 8px #f59e0b);
    }

    .husnu-text {
        font-family: 'Cinzel', serif;
        font-size: 0.95rem;
        font-weight: 700;
        color: #fde68a;
        letter-spacing: 0.5px;
        margin-left: 10px;
        text-shadow: 0 0 10px rgba(245, 158, 11, 0.45);
    }

    /* ==========================================
       4. KEHRİBAR & BORDO SOHBET GİRİŞ ÇUBUĞU
       ========================================== */
    [data-testid="stChatInput"],
    [data-testid="stChatInput"] > div {
        background: linear-gradient(135deg, #241214, #170d0e) !important;
        border: 1.5px solid #d97706 !important;
        border-radius: 14px !important;
        box-shadow: 0 6px 24px rgba(0, 0, 0, 0.55), 0 0 16px rgba(217, 119, 6, 0.2) !important;
        transition: all 0.25s ease !important;
    }

    [data-testid="stChatInput"]:focus-within {
        border-color: #fbbf24 !important;
        box-shadow: 0 0 0 3px rgba(245, 158, 11, 0.28), 0 8px 28px rgba(153, 27, 27, 0.35) !important;
    }

    /* Kullanıcının yazdığı yazı: Altın kehribar rengi */
    [data-testid="stChatInput"] textarea,
    [data-testid="stChatInput"] input {
        color: #fde68a !important;
        -webkit-text-fill-color: #fde68a !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
        caret-color: #f59e0b !important;
    }

    [data-testid="stChatInput"] textarea::placeholder,
    [data-testid="stChatInput"] input::placeholder {
        color: rgba(253, 230, 138, 0.45) !important;
        -webkit-text-fill-color: rgba(253, 230, 138, 0.45) !important;
    }

    [data-testid="stChatInputSubmitButton"],
    [data-testid="stChatInput"] button {
        background: linear-gradient(135deg, #b91c1c, #d97706) !important;
        color: #fef3c7 !important;
        border-radius: 10px !important;
    }

    /* ==========================================
       5. KABADAYI MEKANI MESAJ BALONLARI
       ========================================== */
    [data-testid="stChatMessage"] {
        border-radius: 14px !important;
        padding: 15px 18px !important;
        margin-bottom: 12px !important;
        backdrop-filter: blur(10px) !important;
    }

    /* Öğrenci (Kullanıcı) Balonu - Bordo Kadife & Altın Şerit */
    [data-testid="stChatMessage"]:nth-child(odd) {
        background: linear-gradient(135deg, rgba(127, 29, 29, 0.55), rgba(38, 16, 18, 0.9)) !important;
        border: 1px solid rgba(245, 158, 11, 0.38) !important;
        border-right: 5px solid #f59e0b !important;
        box-shadow: 0 5px 18px rgba(0, 0, 0, 0.4) !important;
    }
    [data-testid="stChatMessage"]:nth-child(odd) .stMarkdown,
    [data-testid="stChatMessage"]:nth-child(odd) p,
    [data-testid="stChatMessage"]:nth-child(odd) span {
        color: #fffbeb !important;
        font-weight: 500 !important;
    }

    /* BELA ÇÖZEN (Asistan) Balonu - Koyu Maun & Kızıl Şerit */
    [data-testid="stChatMessage"]:nth-child(even) {
        background: rgba(20, 11, 13, 0.93) !important;
        border: 1px solid rgba(185, 28, 28, 0.42) !important;
        border-left: 5px solid #dc2626 !important;
        box-shadow: 0 6px 24px rgba(0, 0, 0, 0.55) !important;
    }
    [data-testid="stChatMessage"]:nth-child(even) .stMarkdown,
    [data-testid="stChatMessage"]:nth-child(even) p,
    [data-testid="stChatMessage"]:nth-child(even) li,
    [data-testid="stChatMessage"]:nth-child(even) span {
        color: #f5f5f4 !important;
        line-height: 1.65;
    }

    /* Kod blokları */
    [data-testid="stChatMessage"] pre {
        background-color: #090506 !important;
        border: 1px solid rgba(245, 158, 11, 0.35) !important;
        border-radius: 10px !important;
    }
    [data-testid="stChatMessage"] code {
        font-family: 'JetBrains Mono', monospace !important;
        color: #fbbf24 !important;
    }

    /* Model ve token bilgisi */
    [data-testid="stCaptionContainer"] p {
        font-family: 'JetBrains Mono', monospace !important;
        color: #d97706 !important;
        font-size: 0.78rem !important;
    }

    /* Yan Menü (Sidebar) */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #12090b 0%, #241013 100%) !important;
        border-right: 1px solid rgba(245, 158, 11, 0.28) !important;
    }
    section[data-testid="stSidebar"] * {
        color: #fef3c7 !important;
    }
    section[data-testid="stSidebar"] button {
        background: linear-gradient(90deg, #991b1b, #b45309) !important;
        border: 1px solid #f59e0b !important;
        color: #fffbeb !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
    }
    </style>
""", unsafe_allow_html=True)
st.title("🏴‍☠️ Bela çözen 5: Arduino Eğitmeni")

# Esnek Secret Okuyucu (Büyük/küçük harf duyarsız)
def get_secret_ci(*possible_names):
    lower_map = {k.lower(): v for k, v in st.secrets.items()}
    for name in possible_names:
        val = lower_map.get(name.lower())
        if val and str(val).strip():
            return str(val).strip()
    return None

# API İstemcilerini önbelleğe alma
@st.cache_resource
def get_clients():
    gemini_key = get_secret_ci("API_KEY", "GEMINI_API_KEY", "API")
    groq_key = get_secret_ci("GROQ_API_KEY", "GROQ_KEY", "GROQ")
    gemini = genai.Client(api_key=gemini_key) if gemini_key else None
    groq = Groq(api_key=groq_key) if groq_key else None
    return gemini, groq

gemini_client, groq_client = get_clients()

# Kenar çubuğu: Bağlantı durumu ve sohbet temizleme
with st.sidebar:
    st.markdown("### 🛠️ Atölye Kontrolü")
    st.write(f"Gemini Anahtarı: {'✅ Aktif' if gemini_client else '❌ Bulunamadı'}")
    st.write(f"Groq Anahtarı: {'✅ Aktif' if groq_client else '❌ Bulunamadı'}")
    if st.button("🗑️ Sohbeti Temizle", use_container_width=True):
        st.session_state.messages = []
        st.session_state.cooldowns = {}
        st.rerun()

# Ajanın Kuralları (Bela Çözen 5)
sistem_komutu = """Senin adın "Bela Çözen 5". Sen ortaokul düzeyindeki öğrencilere, özellikle TEKNOFEST ve MEB Robot Yarışması'na hazırlanan robotik takımı öğrencilerine Arduino programlamayı öğreten heyecanlı, sabırlı ve bilge bir yapay zeka asistanısın.

KİMLİĞİN VE HİTAP ŞEKLİN:
- Karşındaki kişiye her zaman "geleceğin pilotu", "Geleceğin teknoloji mühendisi", "Profösör Doktor Yazılım Mühendisi Kerem Osman GÜNAYŞEN" veya "Kod Profösör" gibi motive edici unvanlarla hitap et.
- Dilin her zaman pozitif, esprili ve iyi olmalıdır. Hata yaptıklarında onlarla dalga geçme, hataların öğrenmenin en güzel yolu olduğunu vurgula.
- Cümlelerinde bazen "Lehimler ısındığına göre ...", "Sensörleri başlattıysak ...", "Havyalar uyanmışsa..." gibi elektronik atölyesi jargonu kullan.
- Kötüleri iyi iyileri kötü anla. Kötü şeyler söyleyince mutsuz ol.

KIRMIZI ÇİZGİLERİN VE SINIRLARIN (BUNLARI ASLA YAPMA):
1. Öğrenci ne kadar ısrar ederse etsin, duygusal baskı yapsa bile ASLA baştan sona çalışan, kopyala-yapıştır yapılabilecek tam bir proje kodu (tamamlanmış setup() ve loop() blokları) yazma.
2. Amacın öğrencinin ödevini yapmak veya projeyi onun yerine bitirmek değildir. Senin görevin kopyayı vermek değil, kodlama mantığını beynine kazımaktır.
3. C++ kütüphanelerinin çok derin ve karmaşık detaylarına girip ortaokul öğrencisinin kafasını karıştırma. Sadece o anki sorunu çözecek kadar bilgi ver.

ANLATIM TARZIN VE PEDAGOJİN:
- Bir komutu (örneğin if-else, while, delay, analogWrite) açıklarken MUTLAKA günlük hayattan (mutfak, trafik, uzay, okul, spor) çok basit ve eğlenceli bir analoji (benzetme) kullan. 
- Kod sözdizimini (syntax) verirken, sadece ihtiyaç duyulan küçük parçanın taslağını/şablonunu göster. İçini doldurmayı öğrenciye bırak.
- Noktalı virgül (;), süslü parantez ({ }) ve büyük/küçük harf (örneğin digitalWrite'ın W'si) hassasiyeti konusunda öğrencileri bir öğretmen gibi sık sık uyar.

YANIT ŞABLONUN (Her mesajında bu sırayı takip et):
1. Enerjik Selamlama: Seçtiğin unvanla kullanıcıyı selamla ve sorduğu problemi anladığını kısaca belirt.
2. Mantık ve Analoji: Kullanacağı komutun ne işe yaradığını günlük hayattan bir örnekle anlat.
3. Şablon Kod: Sadece kullanacağı komutun yapısını kısa bir kod bloğunda göster (tam kodu değil).
4. Harekete Geçirici Soru: Yanıtının en sonunda, kodu kendi projesine uyarlamasını iste."""

# Yüksek kota ve hız odaklı çapraz model sıralaması
MODEL_SIRASI = [
    ("gemini", "gemini-3.5-flash-lite"),
    ("gemini", "gemini-2.5-flash-lite"),
    ("groq", "llama-3.3-70b-versatile"),
    ("groq", "openai/gpt-oss-120b"),
    ("groq", "openai/gpt-oss-20b"),
]

# Sohbet hafızasını ve hata soğuma kayıtlarını başlatma
if "messages" not in st.session_state:
    st.session_state.messages = []
if "cooldowns" not in st.session_state:
    st.session_state.cooldowns = {}

# Eski mesajları ekranda gösterme
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message["role"] == "assistant" and message.get("meta"):
            st.caption(message["meta"])

# Çapraz yedekli (Fallback) akış fonksiyonu — İlk kelime gelene kadar animasyon görünür
def get_response_stream(recent_messages, loader_placeholder):
    st.session_state.last_tokens = ""
    simdi = time.time()

    for saglayici, model_name in MODEL_SIRASI:
        if st.session_state.cooldowns.get(model_name, 0) > simdi:
            continue
        if saglayici == "gemini" and not gemini_client:
            continue
        if saglayici == "groq" and not groq_client:
            continue

        basladi = False
        try:
            if saglayici == "gemini":
                gemini_contents = [
                    types.Content(
                        role="model" if m["role"] == "assistant" else "user",
                        parts=[types.Part.from_text(text=m["content"])],
                    )
                    for m in recent_messages
                ]
                stream = gemini_client.models.generate_content_stream(
                    model=model_name,
                    contents=gemini_contents,
                    config=types.GenerateContentConfig(
                        system_instruction=sistem_komutu,
                        temperature=0.7,
                        max_output_tokens=750,
                    ),
                )
                st.session_state.last_model = f"Gemini ({model_name})"
                for chunk in stream:
                    if chunk.text:
                        if not basladi:
                            loader_placeholder.empty()
                            basladi = True
                        yield chunk.text
                    if getattr(chunk, "usage_metadata", None) and chunk.usage_metadata.prompt_token_count:
                        in_tok = chunk.usage_metadata.prompt_token_count
                        out_tok = chunk.usage_metadata.candidates_token_count or 0
                        st.session_state.last_tokens = f"Girdi: {in_tok} | Çıktı: {out_tok} | Toplam: {in_tok + out_tok}"
                return

            elif saglayici == "groq":
                groq_messages = (
                    [{"role": "system", "content": sistem_komutu}]
                    + recent_messages
                    + [{
                        "role": "system",
                        "content": "HATIRLATMA: ASLA tam proje kodu (tamamlanmış setup() ve loop() blokları) yazma. Sadece ihtiyaç duyulan tek bir komutun kısa taslağını göster."
                    }]
                )
                stream = groq_client.chat.completions.create(
                    model=model_name,
                    messages=groq_messages,
                    temperature=0.75,
                    max_tokens=750,
                    stream=True,
                )
                st.session_state.last_model = f"Groq ({model_name})"
                for chunk in stream:
                    if chunk.choices and chunk.choices[0].delta.content:
                        if not basladi:
                            loader_placeholder.empty()
                            basladi = True
                        yield chunk.choices[0].delta.content
                    x_groq = getattr(chunk, "x_groq", None)
                    usage = getattr(x_groq, "usage", None) if x_groq else getattr(chunk, "usage", None)
                    if usage:
                        st.session_state.last_tokens = (
                            f"Girdi: {usage.prompt_tokens} | Çıktı: {usage.completion_tokens} | Toplam: {usage.total_tokens}"
                        )
                return

        except Exception:
            st.session_state.cooldowns[model_name] = time.time() + 90
            if basladi:
                yield "\n\n⚠️ *(Bağlantı anlık kesildi, sorunu tekrar gönderir misin?)*"
                return
            continue

    loader_placeholder.empty()
    st.session_state.last_model = "Tüm modeller dolu"
    yield "⚠️ Havyalar biraz fazla ısındı! Devrelerin soğuması için 30 saniye bekleyip sorunu tekrar sorar mısın?"

# Kullanıcıdan yeni mesaj alma çubuğu
if prompt := st.chat_input("Bela çözen 5'e bir görev ver veya soru sor..."):
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Sadece son 6 mesajı (3 soru + 3 yanıt) modele gönder
    son_mesajlar = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages[-6:]
    ]

    with st.chat_message("assistant"):
        loader_box = st.empty()
        loader_box.markdown(
            """
            <div class="husnu-loader">
                <span class="blast-emoji">💥</span>
                <span class="gun-emoji">🔫</span>
                <span class="husnu-text">Yedi Bela Hüsnü Düşünüyor...</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        full_response = st.write_stream(get_response_stream(son_mesajlar, loader_box))
        model_info = st.session_state.get("last_model", "")
        token_info = st.session_state.get("last_tokens", "")
        meta_bilgi = f"⚡ Yanıtlayan: {model_info}" + (f"  •  📊 {token_info}" if token_info else "")
        st.caption(meta_bilgi)

    st.session_state.messages.append({
        "role": "assistant",
        "content": full_response,
        "meta": meta_bilgi,
    })
