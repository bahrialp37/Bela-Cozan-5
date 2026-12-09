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
