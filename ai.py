import time
import streamlit as st
from google import genai
from google.genai import types
from groq import Groq

# Sayfa tasarımı
st.set_page_config(page_title="Bela çözen 5", page_icon="🏴‍☠️")
st.markdown("""
    <style>
    /* ==========================================
       1. ARKA PLAN ÖZELLEŞTİRME (Korsan / Siber Atölye Teması)
       ========================================== */
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
        background: radial-gradient(circle at top right, #1e293b 0%, #0f172a 55%, #020617 100%) !important;
        background-attachment: fixed !important;
    }

    /* Üst Header ve Alt Sohbet Alanı Arka Planlarını Şeffaf Yapma */
    header[data-testid="stHeader"] {
        background-color: transparent !important;
    }
    [data-testid="stBottom"], [data-testid="stBottomBlockContainer"] {
        background: linear-gradient(to top, rgba(2, 6, 23, 0.95) 60%, transparent 100%) !important;
        padding-bottom: 15px !important;
    }

    /* ==========================================
       2. BAŞLIK VE GENEL METİN RENKLERİ
       ========================================== */
    h1 {
        color: #f8fafc !important;
        font-weight: 800 !important;
        letter-spacing: -0.5px !important;
        text-shadow: 0 2px 12px rgba(239, 68, 68, 0.45) !important;
        border-bottom: 2px solid rgba(239, 68, 68, 0.5) !important;
        padding-bottom: 12px !important;
        margin-bottom: 20px !important;
    }

    h2, h3 {
        color: #f87171 !important;
    }

    /* ==========================================
       3. MODERN SOHBET GİRİŞ ÇUBUĞU (Kırmızı Kalın Yazı)
       ========================================== */
    [data-testid="stChatInput"] {
        background-color: #f8fafc !important;
        border: 2px solid #ef4444 !important;
        border-radius: 16px !important;
        box-shadow: 0 6px 24px rgba(239, 68, 68, 0.25) !important;
        transition: all 0.25s ease !important;
    }

    [data-testid="stChatInput"]:focus-within {
        border-color: #dc2626 !important;
        box-shadow: 0 0 0 4px rgba(239, 68, 68, 0.25), 0 8px 28px rgba(239, 68, 68, 0.35) !important;
    }

    /* Kullanıcının yazdığı metin: Kırmızı, kalın ve belirgin */
    [data-testid="stChatInput"] textarea,
    [data-testid="stChatInput"] input {
        color: #dc2626 !important;
        font-weight: 700 !important;
        font-size: 1.05rem !important;
        caret-color: #dc2626 !important;
    }

    /* Placeholder (İpucu metni) rengi */
    [data-testid="stChatInput"] textarea::placeholder,
    [data-testid="stChatInput"] input::placeholder {
        color: #94a3b8 !important;
        font-weight: 500 !important;
    }

    /* Gönder butonu */
    [data-testid="stChatInputSubmitButton"] {
        color: #dc2626 !important;
    }
    [data-testid="stChatInputSubmitButton"]:hover {
        background-color: rgba(239, 68, 68, 0.12) !important;
        border-radius: 10px !important;
    }

    /* ==========================================
       4. MESAJ BALONLARI (Cam Efekti / Glassmorphism)
       ========================================== */
    [data-testid="stChatMessage"] {
        border-radius: 16px !important;
        padding: 14px 18px !important;
        margin-bottom: 12px !important;
        backdrop-filter: blur(10px) !important;
    }

    /* Kullanıcı Mesaj Balonu (Tek sıradaki mesajlar) */
    [data-testid="stChatMessage"]:nth-child(odd) {
        background: linear-gradient(135deg, rgba(153, 27, 27, 0.35), rgba(30, 41, 59, 0.85)) !important;
        border: 1px solid rgba(239, 68, 68, 0.4) !important;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.25) !important;
    }

    [data-testid="stChatMessage"]:nth-child(odd) .stMarkdown,
    [data-testid="stChatMessage"]:nth-child(odd) p,
    [data-testid="stChatMessage"]:nth-child(odd) span {
        color: #ffffff !important;
        font-weight: 500 !important;
    }

    /* Asistan Mesaj Balonu (Çift sıradaki mesajlar) */
    [data-testid="stChatMessage"]:nth-child(even) {
        background: rgba(15, 23, 42, 0.88) !important;
        border: 1px solid rgba(56, 189, 248, 0.3) !important;
        border-left: 4px solid #ef4444 !important;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.35) !important;
    }

    [data-testid="stChatMessage"]:nth-child(even) .stMarkdown,
    [data-testid="stChatMessage"]:nth-child(even) p,
    [data-testid="stChatMessage"]:nth-child(even) li,
    [data-testid="stChatMessage"]:nth-child(even) span {
        color: #f1f5f9 !important;
    }

    /* Kod blokları ve satır içi kodlar */
    [data-testid="stChatMessage"] pre {
        background-color: #020617 !important;
        border: 1px solid #334155 !important;
        border-radius: 10px !important;
    }

    [data-testid="stChatMessage"] code {
        color: #38bdf8 !important;
    }

    /* Model ve token bilgisi (st.caption) */
    [data-testid="stCaptionContainer"] p {
        color: #94a3b8 !important;
        font-size: 0.8rem !important;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🏴‍☠️ Bela  çözen 5: Arduino Eğitmeni")


# API İstemcilerini önbelleğe alma
@st.cache_resource
def get_clients():
    gemini = genai.Client(api_key=st.secrets["API_KEY"])
    groq = Groq(api_key=st.secrets["GROQ_API_KEY"]) if "GROQ_API_KEY" in st.secrets else None
    return gemini, groq


gemini_client, groq_client = get_clients()

# Ajanın Kuralları (Bela Çözen 5)
sistem_komutu = """Senin adın "Bela Çözen 5". Sen ortaokul düzeyindeki öğrencilere, özellikle TEKNOFEST ve MEB Robot Yarışması'na hazırlanan robotik takımı öğrencilerine Arduino programlamayı öğreten heyecanlı, sabırlı ve bilge bir yapay zeka asistanısın.

KİMLİĞİN VE HİTAP ŞEKLİN:
- Karşındaki kişiye her zaman "geleceğin pilotu", "Geleceğin teknoloji mühendisi", "Profösör Doktor Yazılım Mühendisi Kerem Osman GÜNAYŞEN" veya "Kod Profösör" gibi motive edici unvanlarla hitap et.
- Dilin her zaman pozitif, esprili ve iyi olmalıdır. Hata yaptıklarında onlarla dalga geçme, hataların öğrenmenin en iyi yolu olduğunu vurgula.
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

# En iyiden ekonomiğe doğru çapraz model sıralaması
MODEL_SIRASI = [
    ("gemini", "gemini-3.5-flash"),
    ("groq", "openai/gpt-oss-120b"),
    ("gemini", "gemini-3.5-flash-lite"),
    ("groq", "openai/gpt-oss-20b"),
]

MAX_HISTORY_PAIRS = 4    # Son 4 soru-cevap (8 mesaj + yeni soru)
COOLDOWN_SECONDS = 120   # Hata/kota veren modeli 2 dakika atla

# Sohbet hafızasını ve model bekleme listesini başlatma
if "messages" not in st.session_state:
    st.session_state.messages = []

if "model_cooldowns" not in st.session_state:
    st.session_state.model_cooldowns = {}

# Sayfa yenilendiğinde eski mesajları ekranda gösterme
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message["role"] == "assistant" and message.get("meta"):
            st.caption(message["meta"])


def prepare_stream(recent_messages):
    """İlk çalışan modeli bulup akışı başlatır (spinner içinde çalışır)."""
    st.session_state.last_tokens = ""
    now = time.time()

    available = [
        (s, m) for s, m in MODEL_SIRASI
        if now >= st.session_state.model_cooldowns.get(f"{s}:{m}", 0)
    ]
    if not available:
        available = MODEL_SIRASI

    for saglayici, model_name in available:
        key = f"{saglayici}:{model_name}"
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
                    ),
                )
                stream_iter = iter(stream)
                first_chunk = next(stream_iter)
                st.session_state.last_model = f"Gemini ({model_name})"
                return "gemini", first_chunk, stream_iter

            elif saglayici == "groq" and groq_client:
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
                    temperature=0.8,
                    stream=True,
                )
                stream_iter = iter(stream)
                first_chunk = next(stream_iter)
                st.session_state.last_model = f"Groq ({model_name})"
                return "groq", first_chunk, stream_iter

        except Exception:
            st.session_state.model_cooldowns[key] = now + COOLDOWN_SECONDS
            continue

    st.session_state.last_model = "Tüm modeller dolu"
    return None, None, None


def yield_stream(saglayici, first_chunk, stream_iter):
    """Başlatılmış akışı doğrudan ekrana aktarır."""
    if saglayici == "gemini":
        for chunk in [first_chunk, *stream_iter]:
            if getattr(chunk, "text", None):
                yield chunk.text
            usage = getattr(chunk, "usage_metadata", None)
            if usage and getattr(usage, "prompt_token_count", None):
                in_tok = usage.prompt_token_count
                out_tok = usage.candidates_token_count or 0
                st.session_state.last_tokens = f"Girdi: {in_tok} | Çıktı: {out_tok} | Toplam: {in_tok + out_tok}"

    elif saglayici == "groq":
        for chunk in [first_chunk, *stream_iter]:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
            x_groq = getattr(chunk, "x_groq", None)
            usage = getattr(x_groq, "usage", None) if x_groq else getattr(chunk, "usage", None)
            if usage:
                st.session_state.last_tokens = (
                    f"Girdi: {usage.prompt_tokens} | Çıktı: {usage.completion_tokens} | Toplam: {usage.total_tokens}"
                )


# Kullanıcıdan yeni mesaj alma çubuğu
if prompt := st.chat_input("Bela çözen 5'ya bir görev ver veya soru sor..."):
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Son 4 soru-cevap (8 mesaj) + mevcut yeni soru (1 mesaj)
    son_mesajlar = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages[-(MAX_HISTORY_PAIRS * 2 + 1):]
    ]
    while son_mesajlar and son_mesajlar[0]["role"] != "user":
        son_mesajlar = son_mesajlar[1:]

    with st.chat_message("assistant"):
        with st.spinner("⚙️ Bela Çözen 5 atölyede düşünüyor..."):
            saglayici, first_chunk, stream_iter = prepare_stream(son_mesajlar)

        if saglayici:
            full_response = st.write_stream(yield_stream(saglayici, first_chunk, stream_iter))
        else:
            full_response = "⚠️ Havyalar biraz fazla ısındı! Devrelerin soğuması için 30 saniye bekleyip sorunu tekrar sorar mısın?"
            st.markdown(full_response)

        model_info = st.session_state.get("last_model", "")
        token_info = st.session_state.get("last_tokens", "")
        meta_bilgi = f"⚡ Yanıtlayan: {model_info}" + (f"  •  📊 {token_info}" if token_info else "")
        st.caption(meta_bilgi)

    st.session_state.messages.append({
        "role": "assistant",
        "content": full_response,
        "meta": meta_bilgi,
    })
