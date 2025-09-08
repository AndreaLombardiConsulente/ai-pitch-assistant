import streamlit as st
import openai
import tempfile

st.title("AI Pitch Assistant - MVP")

# Caricamento API Key (da secrets su Streamlit Cloud o input locale)
openai.api_key = st.secrets.get("OPENAI_API_KEY") or st.text_input("OpenAI API key", type="password")

st.write("Carica un file audio del cliente (wav o mp3).")

# Upload file audio
audio_file = st.file_uploader("Carica audio cliente", type=["wav", "mp3"])

# Selezione fase della chiamata
call_phase = st.selectbox("Fase della chiamata", [
    "1 - Profilazione",
    "2 - Primo trade",
    "3 - Free margin & diversificazione",
    "4 - Pitch aumento capitale"
])

if st.button("Elabora"):
    if not audio_file:
        st.error("Carica un file audio prima.")
    else:
        # --- Trascrizione con Whisper ---
        with st.spinner("Trascrivo audio con Whisper..."):
            t = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
            t.write(audio_file.read())
            t.flush()
            t.close()
            with open(t.name, "rb") as f:
                transcript_resp = openai.audio.transcriptions.create(
                    model="whisper-1",
                    file=f
                )
            transcript = transcript_resp.text

        st.subheader("Trascrizione cliente")
        st.write(transcript)

        # --- Generazione pitch con GPT-5 ---
        with st.spinner("Genero pitch con GPT-5..."):
            prompt_system = """
Sei un assistente AI che supporta un account manager nel settore investimenti.
Il tuo compito è generare script brevi, domande e pitch da usare in chiamata con i clienti.
Ogni cliente segue un percorso strutturato in più chiamate: il tuo output deve essere sempre
coerente con la fase in cui si trova il cliente.

[Incolla qui tutto il prompt-sistema delle 4 chiamate che abbiamo scritto prima]
            """

            user_message = f"""
Siamo nella fase: {call_phase}.
Trascrizione cliente: {transcript}

Genera uno script breve (30-60 secondi), chiaro e persuasivo che il consulente può leggere.
"""

            response = openai.chat.completions.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": prompt_system},
                    {"role": "user", "content": user_message}
                ],
                max_tokens=300
            )

            pitch = response.choices[0].message.content

        st.subheader("Pitch suggerito")
        st.text_area("Copialo e leggilo", pitch, height=200)
