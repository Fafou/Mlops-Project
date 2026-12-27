import requests
import streamlit as st

st.title("ToxiGuard")
st.write("Détection de commentaires toxiques (en anglais)")
text = st.text_area("Commentaire")

if st.button("Analyser") and text.strip():
    scores = requests.post("http://127.0.0.1:8000/predict", json={"text": text}, timeout=10).json()
    if max(scores.values()) >= 0.5:
        st.error("Commentaire à vérifier par un modérateur")
    else:
        st.success("Commentaire accepté")
    for label, score in scores.items():
        st.progress(score, text=f"{label} : {score:.0%}")