import time
import streamlit as st
from google import genai
from google.genai import types
from groq import Groq

# Sayfa tasarımı
st.set_page_config(page_title="Bela çözen 5", page_icon="🏴‍☠️")
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Oswald:wght@600;700&family=Plus+Jakarta+Sans:wght@400;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

    /* ==========================================
       1. NOİR MAFYA, GECE SİYAHI & KAN KIRMIZISI ARKA PLAN
       ========================================== */
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        background-color: #050507 !important;
        background-image: 
            /* Üstten süzülen kan kırmızısı spot parıltısı */
            radial-gradient(circle at 50% 0%, rgba(185, 28, 28, 0.36) 0%, transparent 52%),
            /* Alt köşelerde koyu kan gölgesi ve çelik yansıması */
            radial-gradient(circle at 12% 88%, rgba(127, 29, 29, 0.28) 0%, transparent 45%),
            radial-gradient(circle at 88% 82%, rgba(71, 85, 105, 0.16) 0%, transparent 45%),
            /* İnce gece yağmuru / çelik dokuma çizgileri */
            repeating-linear-gradient(90deg, rgba(255, 255, 255, 0.018) 0px, rgba(255, 255, 255, 0.018) 1px, transparent 1px, transparent 22px) !important;
        background-attachment: fixed !important;
    }

    header[data-testid="stHeader"] {
        background: rgba(5, 5, 7, 0.85) !important;
        backdrop-filter: blur(12px) !important;
        border-bottom: 1px solid rgba(220, 38, 38, 0.35) !important;
    }

    [data-testid="stBottom"], [data-testid="stBottomBlockContainer"] {
        background: linear-gradient(to top, rgba(5, 5, 7, 0.98) 65%, transparent 100%) !important;
        padding-bottom: 15px !important;
    }

    /* ==========================================
       2. YERALTI / MAFYA BAŞLIK KARTI (Oswald & Kan Şeridi)
       ========================================== */
    h1 {
        font-family: 'Oswald', sans-serif !important;
        text-transform: uppercase !important;
        background: linear-gradient(90deg, #0c0c10 0%, #2a0808 50%, #0c0c10 100%) !important;
        border: 1px solid rgba(220, 38, 38, 0.55) !important;
        border-left: 8px solid #dc2626 !important;
        border-right: 2px solid #94a3b8 !important;
        border-radius: 10px !important;
        padding: 16px 24px !important;
        color: #f8fafc !important;
        font-weight: 700 !important;
        letter-spacing: 1.5px !important;
        text-shadow: 0 0 18px rgba(220, 38, 38, 0.75), 0 3px 6px rgba(0, 0, 0, 0.95) !important;
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.85), inset 0 0 22px rgba(220, 38, 38, 0.2) !important;
        margin-bottom: 22px !important;
    }

    h2, h3 {
        font-family: 'Oswald', sans-serif !important;
        color: #ef4444 !important;
        letter-spacing: 0.8px;
    }

    /* ==========================================
       3. SİLAH PATLATAN DÜŞÜNME ANİMASYONU (Kan & Çelik)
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
        background: linear-gradient(90deg, rgba(153, 27, 27, 0.45), rgba(15, 15, 20, 0.92));
        border: 1px solid #dc2626;
        border-radius: 10px;
        width: fit-content;
        box-shadow: 0 0 20px rgba(220, 38, 38, 0.25);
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
        filter: drop-shadow(0 0 10px #dc2626);
    }

    .husnu-text {
        font-family: 'Oswald', sans-serif;
        font-size: 0.98rem;
        font-weight: 700;
        color: #fecaca;
        letter-spacing: 0.8px;
        margin-left: 10px;
        text-shadow: 0 0 12px rgba(220, 38, 38, 0.65);
    }

    /* ==========================================
       4. KAN & ÇELİK SOHBET GİRİŞ ÇUBUĞU
       ========================================== */
    [data-testid="stChatInput"],
    [data-testid="stChatInput"] > div {
        background: #0d0d12 !important;
        border: 1.5px solid #dc2626 !important;
        border-radius: 12px !important;
        box-shadow: 0 8px 28px rgba(0, 0, 0, 0.8), 0 0 18px rgba(220, 38, 38, 0.25) !important;
        transition: all 0.25s ease !important;
    }

    [data-testid="stChatInput"]:focus-within {
        border-color: #ef4444 !important;
        box-shadow: 0 0 0 3px rgba(220, 38, 38, 0.35), 0 10px 30px rgba(220, 38, 38, 0.35) !important;
    }

    /* Kullanıcının yazdığı yazı: Parlak kan kırmızısı & beyaz kontrast */
    [data-testid="stChatInput"] textarea,
    [data-testid="stChatInput"] input {
        color: #fca5a5 !important;
        -webkit-text-fill-color: #fca5a5 !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
        caret-color: #ef4444 !important;
    }

    [data-testid="stChatInput"] textarea::placeholder,
    [data-testid="stChatInput"] input::placeholder {
        color: #64748b !important;
        -webkit-text-fill-color: #64748b !important;
    }

    [data-testid="stChatInputSubmitButton"],
    [data-testid="stChatInput"] button {
        background: linear-gradient(135deg, #991b1b, #dc2626) !important;
        color: #ffffff !important;
        border-radius: 8px !important;
    }

    /* ==========================================
       5. YERALTI DÜNYASI MESAJ BALONLARI
       ========================================== */
    [data-testid="stChatMessage"] {
        border-radius: 12px !important;
        padding: 15px 18px !important;
        margin-bottom: 12px !important;
        backdrop-filter: blur(10px) !important;
    }

    /* Öğrenci (Kullanıcı) Balonu - Kan Kırmızısı Gölge & Gümüş Çizgi */
    [data-testid="stChatMessage"]:nth-child(odd) {
        background: linear-gradient(135deg, rgba(127, 29, 29, 0.42), rgba(15, 15, 20, 0.94)) !important;
        border: 1px solid rgba(220, 38, 38, 0.45) !important;
        border-right: 5px solid #dc2626 !important;
        box-shadow: 0 6px 22px rgba(0, 0, 0, 0.6) !important;
    }
    [data-testid="stChatMessage"]:nth-child(odd) .stMarkdown,
    [data-testid="stChatMessage"]:nth-child(odd) p,
    [data-testid="stChatMessage"]:nth-child(odd) span {
        color: #f8fafc !important;
        font-weight: 500 !important;
    }

    /* BELA ÇÖZEN (Asistan) Balonu - Koyu Çelik Siyahı & Keskin Kan Şeridi */
    [data-testid="stChatMessage"]:nth-child(even) {
        background: rgba(10, 10, 14, 0.95) !important;
        border: 1px solid rgba(148, 163, 184, 0.25) !important;
        border-left: 5px solid #b91c1c !important;
        box-shadow: 0 8px 28px rgba(0, 0, 0, 0.75) !important;
    }
    [data-testid="stChatMessage"]:nth-child(even) .stMarkdown,
    [data-testid="stChatMessage"]:nth-child(even) p,
    [data-testid="stChatMessage"]:nth-child(even) li,
    [data-testid="stChatMessage"]:nth-child(even) span {
        color: #e2e8f0 !important;
        line-height: 1.65;
    }

    /* Kod blokları - Gece Terminal & Kırmızı Vurgu */
    [data-testid="stChatMessage"] pre {
        background-color: #030305 !important;
        border: 1px solid rgba(220, 38, 38, 0.4) !important;
        border-radius: 8px !important;
        box-shadow: inset 0 0 14px rgba(220, 38, 38, 0.1) !important;
    }
    [data-testid="stChatMessage"] code {
        font-family: 'JetBrains Mono', monospace !important;
        color: #f87171 !important;
    }

    /* Model ve token bilgisi */
    [data-testid="stCaptionContainer"] p {
        font-family: 'JetBrains Mono', monospace !important;
        color: #94a3b8 !important;
        font-size: 0.78rem !important;
    }

    /* Yan Menü (Sidebar) - Zırhlı Siyah & Kan Kırmızısı */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #050507 0%, #160707 100%) !important;
        border-right: 1px solid rgba(220, 38, 38, 0.35) !important;
    }
    section[data-testid="stSidebar"] * {
        color: #f1f5f9 !important;
    }
    section[data-testid="stSidebar"] button {
        background: linear-gradient(90deg, #7f1d1d, #dc2626) !important;
        border: 1px solid #f87171 !important;
        color: #ffffff !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 14px rgba(220, 38, 38, 0.35);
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
