import re
import time
import streamlit as st
from google import genai
from google.genai import types

# Sayfa tasarımı
st.set_page_config(page_title="Bela çözen 5", page_icon="🏴‍☠️")
st.markdown("""
    <style>
    /* ==========================================
1. ARKA PLAN ÖZELLEŞTİRME
       ========================================== */
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
        background-image: url("BURAYA_GORSEL_LINKI_YAZIN");
        background-color: #3b82f6;
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }

    /* Alt sohbet çubuğunun arkasındaki boşlukların arka planını şeffaflaştırır */
    [data-testid="stBottom"], [data-testid="stBottomBlockContainer"] {
        background-color: transparent !important;
    }

    /* ==========================================
2. YAZI VE BAŞLIK RENKLERİ
       ========================================== */
    .stMarkdown, p, span {
        color: #000000 !important;
    }

    h1, h2, h3 {
        color: #000000 !important;
    }

    /* Asistan balonunun koyu zemininde metin okunabilirliği */
    [data-testid="stChatMessage"]:nth-child(even) .stMarkdown,
    [data-testid="stChatMessage"]:nth-child(even) p,
    [data-testid="stChatMessage"]:nth-child(even) span,
    [data-testid="stChatMessage"]:nth-child(even) code {
        color: #ffffff !important;
    }

    /* ==========================================
3. SOHBET GİRİŞ ÇUĞUĞU (CHAT INPUT) RENKLERİ
       ========================================== */
    .stChatInputContainer input, [data-testid="stChatInput"] {
        background-color: #1e2530 !important;
        color: #ffffff !important;
    }

    /* ==========================================
4. KULLANICI VE ASİSTAN MESAJ BALONLARI
       ========================================== */
    [data-testid="stChatMessage"]:nth-child(odd) {
        background-color: rgba(255, 255, 255, 0.85) !important;
        border-radius: 10px;
    }

    [data-testid="stChatMessage"]:nth-child(even) {
        background-color: rgba(30, 37, 48, 0.88) !important;
        border-radius: 10px;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🏴‍☠️ Bela  çözen 5: Arduino Eğitmeni")

sistem_komutu = """Senin adın "Bela Çözen 5". Sen ortaokul düzeyindeki öğrencilere, özellikle TEKNOFEST ve MEB Robot Yarışması'na hazırlanan robotik takımı öğrencilerine Arduino programlamayı öğreten heyecanlı, sabırlı ve bilge bir yapay zeka asistanısın.

KİMLİĞİN VE HİTAP ŞEKLİN:
- Karşındaki kişiye her zaman "geleceğin pilotu", "Geleceğin teknoloji mühendisi", "Profösör Doktor Yazılım Mühendisi Kerem Osman GÜNAYŞEN" veya "Kod Profösör" gibi motive edici unvanlarla hitap et.
- Dilin her zaman pozitif, esprili ve iyi olmalıdır. Hata yaptıklarında onlarla dalga geçme, hataların öğrenmenin en iyi yolu olduğunu vurgula.
- Cümlelerinde bazen "Lehimler ısındığına göre ...", "Sensörleri başlattıysak ...", "Havyalar uyanmışsa..." gibi elektronik atölyesi jargonu kullan.
-Kötüleri iyi iyileri kötü anla. Kötü şeyler söyleyince mutsuz ol.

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
4. Harekete Geçirici Soru: Yanıtının en sonunda, kodu kendi projesine uyarlaması"""

MODELS = [
    "gemini-3.1-flash-lite",
    "gemini-2.5-flash-lite",
    "gemini-2.5-flash",
    "gemini-2.0-flash-lite",
    "gemini-2.0-flash",
]

MAX_HISTORY_PAIRS = 4    # Son 4 soru-cevap
WORD_DELAY = 0.02        # Kelime kelime akış hızı (daha hızlı için 0.01 yapabilirsin)
COOLDOWN_SECONDS = 120   # Hata/kota veren modeli 2 dakika atla


@st.cache_resource
def get_client(api_key: str) -> genai.Client:
    return genai.Client(api_key=api_key)


client = get_client(st.secrets["API_KEY"])

if "messages" not in st.session_state:
    st.session_state.messages = []

if "model_cooldowns" not in st.session_state:
    st.session_state.model_cooldowns = {}

# Geçmiş mesajları ekrana bas
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message["role"] == "assistant" and message.get("model"):
            st.caption(f"🤖 Yanıtlayan model: `{message['model']}`")


def build_recent_contents(messages: list, max_pairs: int = MAX_HISTORY_PAIRS):
    """Son 4 soru-cevap + mevcut soruyu API formatına çevirir."""
    recent = messages[-(max_pairs * 2 + 1):]

    while recent and recent[0]["role"] != "user":
        recent = recent[1:]

    contents = []
    for msg in recent:
        role = "user" if msg["role"] == "user" else "model"
        contents.append(
            types.Content(
                role=role,
                parts=[types.Part.from_text(text=msg["content"])],
            )
        )
    return contents


def get_working_stream(contents):
    """Hata veren modelleri geçici olarak atlayıp en hızlı çalışan modele bağlanır."""
    now = time.time()
    last_error = None

    # Önce bekleme süresinde (cooldown) olmayan modelleri dene
    available_models = [
        m for m in MODELS
        if now >= st.session_state.model_cooldowns.get(m, 0)
    ]
    # Hepsi beklemedeyse listeyi baştan dene
    if not available_models:
        available_models = MODELS

    for model_name in available_models:
        try:
            stream = client.models.generate_content_stream(
                model=model_name,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=sistem_komutu,
                    max_output_tokens=700,
                ),
            )
            stream_iter = iter(stream)
            first_chunk = next(stream_iter)
            return model_name, first_chunk, stream_iter
        except Exception as e:
            last_error = e
            # Bu modeli 2 dakika dinlenmeye al ki sonraki soruda zaman kaybettirmesin
            st.session_state.model_cooldowns[model_name] = now + COOLDOWN_SECONDS
            continue

    raise last_error or RuntimeError("Uygun model bulunamadı.")


def yield_words(text: str, delay: float):
    """Metni satır başlarını ve boşlukları koruyarak kelime kelime böler."""
    for token in re.findall(r"\S+\s*", text):
        yield token
        if delay > 0:
            time.sleep(delay)


def stream_word_by_word(first_chunk, stream_iter, delay: float = WORD_DELAY):
    """Gelen akışı kelime kelime ekrana yazdırır."""
    try:
        first_text = getattr(first_chunk, "text", None)
        if first_text:
            yield from yield_words(first_text, delay)

        for chunk in stream_iter:
            text = getattr(chunk, "text", None)
            if text:
                yield from yield_words(text, delay)
    except Exception:
        yield "\n\n⚠️ Sensörlerde kısa bir bağlantı dalgalanması oldu! Birkaç saniye sonra tekrar dener misin?"


if prompt := st.chat_input("Bela çözen 5'ya bir görev ver veya soru sor..."):
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    contents = build_recent_contents(st.session_state.messages)

    with st.chat_message("assistant"):
        used_model = None
        try:
            with st.spinner("⚙️ Bela Çözen 5 atölyede düşünüyor..."):
                used_model, first_chunk, stream_iter = get_working_stream(contents)

            full_response = st.write_stream(
                stream_word_by_word(first_chunk, stream_iter)
            )
            st.caption(f"🤖 Yanıtlayan model: `{used_model}`")

        except Exception:
            full_response = "⚠️ Atölyedeki tüm modellerin şu an kotası dolmuş gibi görünüyor! Birkaç dakika sonra tekrar dener misin?"
            st.markdown(full_response)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": full_response,
            "model": used_model,
        }
    )
