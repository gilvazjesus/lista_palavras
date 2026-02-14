import streamlit as st
import pandas as pd
from gtts import gTTS
import tempfile
import io
import time

st.set_page_config(page_title="Treinador de Palavras", layout="centered")

st.title("📚 Treinador de Palavras")

# -----------------------------
# Upload do Excel
# -----------------------------
arquivo = st.file_uploader("Selecione o arquivo Excel", type=["xlsx"])

if arquivo is None:
    st.stop()

# -----------------------------
# Inicialização do estado
# -----------------------------
if "df" not in st.session_state:
    df = pd.read_excel(arquivo)
    df = df.iloc[:, :5]
    df.columns = [
        "Status",
        "Inglês",
        "Português",
        "FraseExemploIngles",
        "FraseExemploPortugues",
    ]
    df["MostrarTradução"] = True

    st.session_state.df = df
    st.session_state.indice = 0
    st.session_state.auto = False
    st.session_state.last_update = time.time()

df = st.session_state.df

# -----------------------------
# Lista de ativos
# -----------------------------
ativos = df.index[df["Status"] == "Ativo"].tolist()

if not ativos:
    st.warning("Nenhuma palavra ativa!")
    st.stop()

# Corrige índice se necessário
if st.session_state.indice >= len(ativos):
    st.session_state.indice = 0

indice = st.session_state.indice
linha = ativos[indice]

# -----------------------------
# Função TTS
# -----------------------------
def falar(texto):
    tts = gTTS(text=texto, lang="en")
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
        tts.save(tmp.name)
        st.audio(tmp.name)

# -----------------------------
# Exibição
# -----------------------------
st.markdown(f"## 🔵 {df.at[linha, 'Inglês']}")

if df.at[linha, "MostrarTradução"]:
    st.markdown(f"### 🟢 {df.at[linha, 'Português']}")

st.markdown(f"**Frase (EN):** {df.at[linha, 'FraseExemploIngles']}")

if df.at[linha, "MostrarTradução"]:
    st.markdown(f"**Frase (PT):** {df.at[linha, 'FraseExemploPortugues']}")

st.write(f"📍 {indice+1} / {len(ativos)}")

# -----------------------------
# Navegação
# -----------------------------
col1, col2 = st.columns(2)

with col1:
    if st.button("⬅ Anterior"):
        if indice > 0:
            st.session_state.indice -= 1
        else:
            st.session_state.indice = len(ativos) - 1
        st.rerun()

with col2:
    if st.button("Próximo ➡"):
        if indice < len(ativos) - 1:
            st.session_state.indice += 1
        else:
            st.session_state.indice = 0
        st.rerun()

# -----------------------------
# Leitura
# -----------------------------
col3, col4 = st.columns(2)

with col3:
    if st.button("🔊 Ler Palavra"):
        falar(df.at[linha, "Inglês"])

with col4:
    if st.button("🔊 Ler Frase"):
        falar(df.at[linha, "FraseExemploIngles"])

# -----------------------------
# Ativar / Desativar palavra
# -----------------------------
if st.button("🔁 Ativar/Desativar Palavra"):
    atual = df.at[linha, "Status"]
    df.at[linha, "Status"] = "Inativo" if atual == "Ativo" else "Ativo"
    st.session_state.indice = 0
    st.rerun()

# -----------------------------
# Ativar / Desativar tudo
# -----------------------------
if st.button("🔁 Ativar/Desativar Tudo"):
    todos_ativos = df["Status"].eq("Ativo").all()
    df["Status"] = "Inativo" if todos_ativos else "Ativo"
    st.session_state.indice = 0
    st.rerun()

# -----------------------------
# Mostrar / Esconder tradução
# -----------------------------
if st.button("👁 Mostrar/Esconder Tradução"):
    df.at[linha, "MostrarTradução"] = not df.at[linha, "MostrarTradução"]
    st.rerun()

if st.button("👁 Mostrar/Esconder Tradução Tudo"):
    mostrar = df["MostrarTradução"].all()
    df["MostrarTradução"] = not mostrar
    st.rerun()

# -----------------------------
# Download Excel Corrigido
# -----------------------------
buffer = io.BytesIO()
with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
    df.to_excel(writer, index=False)

st.download_button(
    label="💾 Baixar Excel Atualizado",
    data=buffer.getvalue(),
    file_name="palavras_atualizado.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)

# -----------------------------
# Avanço automático não travante
# -----------------------------
col5, col6 = st.columns(2)

with col5:
    if st.button("▶ Iniciar avanço automático (3s)"):
        st.session_state.auto = True
        st.session_state.last_update = time.time()

with col6:
    if st.button("⏹ Parar avanço automático"):
        st.session_state.auto = False

# Loop automático
if st.session_state.auto:
    if time.time() - st.session_state.last_update > 3:
        if st.session_state.indice < len(ativos) - 1:
            st.session_state.indice += 1
        else:
            st.session_state.indice = 0
        st.session_state.last_update = time.time()
        st.rerun()
