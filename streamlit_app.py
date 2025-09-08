import streamlit as st
from openai import OpenAI
import tempfile

st.title("🎙️ AI Pitch Assistant - MVP")

# --- Lettura API Key ---
if "OPENAI_API_KEY" in st.secrets:
    api_key = st.secrets["OPENAI_API_KEY"]
    st.success("✅ API Key caricata dai Secrets")
else:
    api_key = st.text_input("Inserisci la tua OpenAI API Key", type="password")

if not api_key:
    st.warning("⚠️ Inserisci una API Key per continuare")
    st.stop()

# Inizializza il client
client = OpenAI(api_key=api_key)

# --- Upload audio ---
uploaded_file = st.file_uploader("Carica un file audio (.mp3 o .wav)", type=["mp3", "wav"])

# --- Seleziona fase della chiamata ---
fase = st.selectbox(
    "Seleziona la fase della chiamata:",
    [
        "1 - Conoscere il cliente",
        "2 - Accesso piattaforma e primo trade",
        "3 - Focus sul free margin e diversificazione",
        "4 - Pitch per aumento capitale"
    ]
)

if uploaded_file and st.button("Elabora"):
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp.write(uploaded_file.read())
        tmp_path = tmp.name

    try:
        # --- Trascrizione con Whisper ---
        with open(tmp_path, "rb") as f:
            transcript_resp = client.audio.transcriptions.create(
                model="whisper-1",
                file=f
            )
        transcript = transcript_resp.text
        st.subheader("📄 Trascrizione")
        st.write(transcript)

        # --- Prompt per GPT-5 ---
        system_prompt = f"""
        Sei un assistente che aiuta un consulente a condurre chiamate di trading.
        Fase attuale: {fase}.
        Trascrizione della chiamata: {transcript}.
        
        Obiettivo: scrivi una pitch chiara, semplice e persuasiva che il consulente può leggere al cliente.
        """

        response = client.chat.completions.create(
            model="gpt-4o-mini",  # puoi sostituire con "gpt-5" quando disponibile
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": "Genera la pitch ora."}
            ],
            max_tokens=300
        )

        pitch = response.choices[0].message.content
        st.subheader("💡 Pitch generata")
        st.write(pitch)

    except Exception as e:
        st.error(f"❌ Errore: {e}")
