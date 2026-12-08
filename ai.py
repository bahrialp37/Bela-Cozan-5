import os
import google.generativeai as genai
import streamlit as st

st.set_page_config(page_title="Hızlı Asistan", page_icon="⚡")
st.title("⚡ Hızlı Yapay Zeka Asistanı")


@st.cache_resource
def load_model(api_key: str):
  genai.configure(api_key=api_key)
  return genai.GenerativeModel(
      model_name="gemini-2.5-flash",
      system_instruction="Kısa, net ve doğrudan cevap ver.",
      generation_config=genai.GenerationConfig(
          max_output_tokens=600,
          temperature=0.7,
      ),
  )


# API anahtarını Streamlit Secrets veya ortam değişkeninden al
api_key = st.secrets.get("GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY")
if not api_key:
  api_key = st.text_input("Gemini API Anahtarını gir:", type="password")

if not api_key:
  st.info("Devam etmek için API anahtarını gir.")
  st.stop()

model = load_model(api_key)

if "messages" not in st.session_state:
  st.session_state.messages = []

for msg in st.session_state.messages:
  with st.chat_message(msg["role"]):
    st.markdown(msg["content"])

if prompt := st.chat_input("Bir şey sor..."):
  st.session_state.messages.append({"role": "user", "content": prompt})
  with st.chat_message("user"):
    st.markdown(prompt)

  # Geçmişi son 6 mesajla sınırla (hız için)
  recent_history = [
      {
          "role": "model" if m["role"] == "assistant" else "user",
          "parts": [m["content"]],
      }
      for m in st.session_state.messages[:-1][-6:]
  ]
  chat = model.start_chat(history=recent_history)

  with st.chat_message("assistant"):
    response_stream = chat.send_message(prompt, stream=True)

    def stream_parser():
      for chunk in response_stream:
        if chunk.text:
          yield chunk.text

    full_response = st.write_stream(stream_parser())

  st.session_state.messages.append(
      {"role": "assistant", "content": full_response}
  )

 
