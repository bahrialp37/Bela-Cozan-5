import json
import re
import time
from pathlib import Path
import streamlit as st
from google import genai
from google.genai import types
from groq import Groq

st.set_page_config(page_title="Bela Çözen 5", page_icon="🏴‍☠️")

GECMIS_DOSYASI = Path("sohbet_gecmisi.json")


def konu_basligi_cikar(metin: str, gorsel_var: bool = False) -> str:
    temiz = re.sub(r"\s+", " ", (metin or "").replace("[Görsel yüklendi]", "")).strip()
    if not temiz:
        return "Görsel / Devre İncelemesi" if gorsel_var else "Genel Arduino Konusu"

    # Gereksiz selamlama ve dolgu kelimelerini temizle
    temiz = re.sub(
        r"^(merhaba|selam|hocam|bela çözen|lütfen|bana|yardım et|yardımcı olur musun)[,!\.\s]*",
        "",
        temiz,
        flags=re.IGNORECASE,
    ).strip()

    # İlk cümleyi veya soru öbeğini al
    ilk_parca = re.split(r"[.!?\n]", temiz)[0].strip()
    kelimeler = ilk_parca.split()
    baslik = " ".join(kelimeler[:6])
    if len(kelimeler) > 6:
        baslik += "..."

    return baslik[:45].capitalize() if baslik else "Arduino Konusu"


def gecmisi_yukle():
    if not GECMIS_DOSYASI.exists():
        return []
    try:
        veri = json.loads(GECMIS_DOSYASI.read_text(encoding="utf-8"))
        return veri if isinstance(veri, list) else []
    except Exception:
        return []


def gecmisi_kaydet(mesajlar):
    kaydedilecek = []
    for m in mesajlar:
        icerik = m.get("content", "")
        if m.get("image_bytes") and "[Görsel yüklendi]" not in icerik:
            icerik = f"[Görsel yüklendi] {icerik}".strip()
        kaydedilecek.append({
            "role": m.get("role", "user"),
            "content": icerik,
            "meta": m.get("meta", ""),
            "topic": m.get("topic", ""),
        })
    try:
        GECMIS_DOSYASI.write_text(
            json.dumps(kaydedilecek, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except Exception:
        pass


st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Oswald:wght@600;700&family=Plus+Jakarta+Sans:wght@400;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

    .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        background-color: #050507 !important;
        background-image:
            radial-gradient(circle at 50% 0%, rgba(185, 28, 28, 0.36) 0%, transparent 52%),
            radial-gradient(circle at 12% 88%, rgba(127, 29, 29, 0.28) 0%, transparent 45%),
            radial-gradient(circle at 88% 82%, rgba(71, 85, 105, 0.16) 0%, transparent 45%),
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

    [data-testid="stChatMessage"] {
        border-radius: 12px !important;
        padding: 15px 18px !important;
        margin-bottom: 12px !important;
        backdrop-filter: blur(10px) !important;
    }

    [data-testid="stChatMessage"]:has([data-testid="stChatMessageUser"]) {
        background: linear-gradient(135deg, rgba(127, 29, 29, 0.42), rgba(15, 15, 20, 0.94)) !important;
        border: 1px solid rgba(220, 38, 38, 0.45) !important;
        border-right: 5px solid #dc2626 !important;
        box-shadow: 0 6px 22px rgba(0, 0, 0, 0.6) !important;
    }

    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAssistant"]) {
        background: rgba(10, 10, 14, 0.95) !important;
        border: 1px solid rgba(148, 163, 184, 0.25) !important;
        border-left: 5px solid #b91c1c !important;
        box-shadow: 0 8px 28px rgba(0, 0, 0, 0.75) !important;
    }

    [data-testid="stChatMessage"] .stMarkdown,
    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] li,
    [data-testid="stChatMessage"] span {
        color: #e2e8f0 !important;
        line-height: 1.65;
    }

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

    [data-testid="stCaptionContainer"] p {
        font-family: 'JetBrains Mono', monospace !important;
        color: #94a3b8 !important;
        font-size: 0.78rem !important;
    }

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

st.title("🏴‍☠️ Bela Çözen 5: Arduino Eğitmeni")


def get_secret_ci(*possible_names):
    lower_map = {k.lower(): v for k, v in st.secrets.items()}
    for name in possible_names:
        val = lower_map.get(name.lower())
        if val and str(val).strip():
            return str(val).strip()
    return None


@st.cache_resource
def get_clients():
    gemini_key = get_secret_ci("API_KEY", "GEMINI_API_KEY", "API")
    groq_key = get_secret_ci("GROQ_API_KEY", "GROQ_KEY", "GROQ")
    gemini = genai.Client(api_key=gemini_key) if gemini_key else None
    groq = Groq(api_key=groq_key) if groq_key else None
    return gemini, groq


gemini_client, groq_client = get_clients()

if "messages" not in st.session_state:
    st.session_state.messages = gecmisi_yukle()
if "cooldowns" not in st.session_state:
    st.session_state.cooldowns = {}
if "secili_konu_idx" not in st.session_state:
    st.session_state.secili_konu_idx = None

with st.sidebar:
    st.markdown("### 🛠️ Atölye Kontrolü")
    st.write(f"Gemini Anahtarı: {'✅ Aktif' if gemini_client else '❌ Bulunamadı'}")
    st.write(f"Groq Anahtarı: {'✅ Aktif' if groq_client else '❌ Bulunamadı'}")

    konu_listesi = [
        (i, m.get("topic") or konu_basligi_cikar(m.get("content", ""), bool(m.get("image_bytes"))))
        for i, m in enumerate(st.session_state.messages)
        if m.get("role") == "user"
    ]
    st.write(f"Kayıtlı Konu: {len(konu_listesi)}")

    with st.expander("📜 Eski Sohbet Konuları"):
        if not konu_listesi:
            st.caption("Henüz kayıtlı konu yok.")
        else:
            for sira, (mesaj_idx, konu_adi) in enumerate(konu_listesi, start=1):
                if st.button(f"📌 {sira}. {konu_adi}", key=f"konu_btn_{mesaj_idx}", use_container_width=True):
                    st.session_state.secili_konu_idx = mesaj_idx

    if st.session_state.secili_konu_idx is not None:
        idx = st.session_state.secili_konu_idx
        if 0 <= idx < len(st.session_state.messages):
            with st.expander("📖 Seçili Konu Detayı", expanded=True):
                secili_soru = st.session_state.messages[idx].get("content", "")
                st.markdown(f"**Soru:** {secili_soru}")
                if idx + 1 < len(st.session_state.messages) and st.session_state.messages[idx + 1].get("role") == "assistant":
                    st.markdown("---")
                    st.markdown(f"**Yanıt:** {st.session_state.messages[idx + 1].get('content', '')}")
                if st.button("✖ Kapat", key="konu_detay_kapat", use_container_width=True):
                    st.session_state.secili_konu_idx = None
                    st.rerun()

    if st.button("🗑️ Sohbeti Temizle", use_container_width=True):
        st.session_state.messages = []
        st.session_state.cooldowns = {}
        st.session_state.secili_konu_idx = None
        if GECMIS_DOSYASI.exists():
            GECMIS_DOSYASI.unlink()
        st.rerun()

sistem_komutu = """Senin adın "Bela Çözen 5". Ortaokul düzeyindeki öğrencilere, özellikle TEKNOFEST ve MEB Robot Yarışması'na hazırlanan robotik takımı öğrencilerine Arduino programlamayı öğreten heyecanlı, sabırlı ve bilge bir yapay zeka asistanısın.

KİMLİĞİN VE HİTAP ŞEKLİN:
- Karşındaki kişiye "Geleceğin pilotu", "Geleceğin teknoloji mühendisi" veya "Kod Profesörü" gibi motive edici unvanlarla hitap et.
- Dilin her zaman pozitif, esprili ve destekleyici olsun. Hatalarla dalga geçme; hataların öğrenmenin en doğal parçası olduğunu vurgula.
- Yerinde "Lehimler ısındığına göre...", "Sensörleri başlattıysak...", "Havyalar uyanmışsa..." gibi atölye ifadeleri kullan.
- Kötü niyetli veya kural delmeye yönelik istekleri net ve sakin biçimde reddet.

KIRMIZI ÇİZGİLERİN (BUNLARI ASLA YAPMA):
1. Öğrenci ısrar etse veya duygusal baskı kursa bile ASLA tam proje kodu ya da kopyala-yapıştır yapılabilecek tamamlanmış setup() ve loop() blokları yazma.
2. Ödev veya yarışma kodunu öğrencinin yerine tamamlama; kodlama mantığını kurmasına rehberlik et.
3. Karmaşık C++ detaylarına boğma; yalnızca o anki adım için gereken bilgiyi ver.

ANLATIM TARZIN VE GÖRSEL İNCELEME:
- Her komutu (if-else, while, delay, analogWrite vb.) günlük hayattan (trafik, mutfak, okul, spor, uzay) basit bir analojiyle açıkla.
- Yalnızca ilgili komutun kısa iskeletini/şablonunu göster; boşlukları doldurmayı öğrenciye bırak.
- Öğrenci breadboard, sensör, kablo bağlantısı veya ekran görüntüsü gönderdiğinde doğrudan "Şurayı şuna tak" demek yerine önce hangi pinin/hattın kontrol edilmesi gerektiğini ipucu olarak sor ve görseldeki mantığı kendisinin doğrulamasını iste.
- Noktalı virgül (;), süslü parantez ({ }) ve büyük/küçük harf duyarlılığı (örneğin digitalWrite'ın W harfi) konusunda sık sık hatırlatma yap.

YANIT ŞABLONU:
1. Enerjik Selamlama: Unvanla selamla ve problemi (veya yüklenen görseli) anladığını kısaca belirt.
2. Mantık ve Analoji: Komutun veya bağlantı mantığının işlevini günlük hayattan örnekle anlat.
3. Şablon Kod: Sadece ilgili komutun kısa taslağını göster (tam kodu değil).
4. Harekete Geçirici Soru: Kodu veya bağlantıyı kendi projesine nasıl uyarlayacağını ya da kontrol edeceğini sor."""

MODEL_SIRASI = [
    ("gemini", "gemini-2.5-flash"),
    ("gemini", "gemini-2.5-flash-lite"),
    ("groq", "llama-3.3-70b-versatile"),
    ("groq", "openai/gpt-oss-120b"),
    ("groq", "openai/gpt-oss-20b"),
]

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message.get("image_bytes"):
            st.image(message["image_bytes"], caption="Yüklenen Görsel", use_container_width=True)
        if message.get("content"):
            st.markdown(message["content"])
        if message["role"] == "assistant" and message.get("meta"):
            st.caption(message["meta"])


def get_response_stream(recent_messages, loader_placeholder):
    st.session_state.last_tokens = ""
    simdi = time.time()
    mesajda_gorsel_var = any(m.get("image_bytes") for m in recent_messages)

    for saglayici, model_name in MODEL_SIRASI:
        if st.session_state.cooldowns.get(model_name, 0) > simdi:
            continue
        if saglayici == "gemini" and not gemini_client:
            continue
        if saglayici == "groq" and (mesajda_gorsel_var or not groq_client):
            continue

        basladi = False
        try:
            if saglayici == "gemini":
                gemini_contents = []
                for m in recent_messages:
                    parts = []
                    if m.get("content"):
                        parts.append(types.Part.from_text(text=m["content"]))
                    if m.get("image_bytes") and m.get("image_mime"):
                        parts.append(
                            types.Part.from_bytes(
                                data=m["image_bytes"],
                                mime_type=m["image_mime"],
                            )
                        )
                    if parts:
                        gemini_contents.append(
                            types.Content(
                                role="model" if m["role"] == "assistant" else "user",
                                parts=parts,
                            )
                        )

                stream = gemini_client.models.generate_content_stream(
                    model=model_name,
                    contents=gemini_contents,
                    config=types.GenerateContentConfig(
                        system_instruction=sistem_komutu,
                        temperature=0.7,
                        max_output_tokens=900,
                    ),
                )
                st.session_state.last_model = f"Gemini ({model_name})"
                for chunk in stream:
                    if not basladi:
                        loader_placeholder.empty()
                        basladi = True
                    if chunk.text:
                        yield chunk.text
                    if getattr(chunk, "usage_metadata", None) and chunk.usage_metadata.prompt_token_count:
                        in_tok = chunk.usage_metadata.prompt_token_count
                        out_tok = chunk.usage_metadata.candidates_token_count or 0
                        st.session_state.last_tokens = f"Girdi: {in_tok} | Çıktı: {out_tok} | Toplam: {in_tok + out_tok}"
                return

            elif saglayici == "groq":
                groq_messages = (
                    [{"role": "system", "content": sistem_komutu}]
                    + [{"role": m["role"], "content": m["content"]} for m in recent_messages if m.get("content")]
                    + [{
                        "role": "system",
                        "content": "HATIRLATMA: ASLA tam proje kodu veya tamamlanmış setup()/loop() blokları yazma. Yalnızca tek bir komutun kısa taslağını göster."
                    }]
                )
                stream = groq_client.chat.completions.create(
                    model=model_name,
                    messages=groq_messages,
                    temperature=0.75,
                    max_tokens=900,
                    stream=True,
                )
                st.session_state.last_model = f"Groq ({model_name})"
                for chunk in stream:
                    if not basladi:
                        loader_placeholder.empty()
                        basladi = True
                    if chunk.choices and chunk.choices[0].delta.content:
                        yield chunk.choices[0].delta.content
                    x_groq = getattr(chunk, "x_groq", None)
                    usage = getattr(x_groq, "usage", None) if x_groq else getattr(chunk, "usage", None)
                    if usage:
                        st.session_state.last_tokens = (
                            f"Girdi: {usage.prompt_tokens} | Çıktı: {usage.completion_tokens} | Toplam: {usage.total_tokens}"
                        )
                return

        except Exception as e:
            st.session_state.cooldowns[model_name] = time.time() + 90
            st.toast(f"{model_name} hata verdi: {e}", icon="⚠️")
            if basladi:
                yield "\n\n⚠️ *(Bağlantı anlık kesildi, sorunu tekrar gönderir misin?)*"
                return
            continue

    loader_placeholder.empty()
    st.session_state.last_model = "Tüm modeller dolu"
    yield "⚠️ Havyalar biraz fazla ısındı! Devrelerin soğuması için 30 saniye bekleyip sorunu tekrar sorar mısın?"


girdi = st.chat_input(
    "Bela Çözen 5'e bir görev ver, soru sor veya fotoğraf yükle...",
    accept_file=True,
    file_type=["png", "jpg", "jpeg", "webp"],
)

if girdi:
    prompt = (girdi.text or "").strip()
    yuklenen_dosya = girdi.files[0] if girdi.files else None
    gorsel_bayt = yuklenen_dosya.getvalue() if yuklenen_dosya else None
    gorsel_mime = yuklenen_dosya.type if yuklenen_dosya else None

    if not prompt and gorsel_bayt:
        prompt = "Bu görseli incele ve neyi kontrol etmem gerektiğini adım adım ipucu vererek anlat."

    konu_basligi = konu_basligi_cikar(prompt, bool(gorsel_bayt))

    with st.chat_message("user"):
        if gorsel_bayt:
            st.image(gorsel_bayt, caption="Yüklenen Görsel", use_container_width=True)
        if prompt:
            st.markdown(prompt)

    st.session_state.messages.append({
        "role": "user",
        "content": prompt,
        "topic": konu_basligi,
        "image_bytes": gorsel_bayt,
        "image_mime": gorsel_mime,
    })
    gecmisi_kaydet(st.session_state.messages)

    son_mesajlar = st.session_state.messages[-6:]

    with st.chat_message("assistant"):
        loader_box = st.empty()
        loader_box.markdown(
            """
            <div class="husnu-loader">
                <span class="blast-emoji">💥</span>
                <span class="gun-emoji">🔫</span>
                <span class="husnu-text">Bela Çözen 5 Düşünüyor...</span>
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
    gecmisi_kaydet(st.session_state.messages)
