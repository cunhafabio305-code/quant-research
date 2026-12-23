"""Local Streamlit interface for Quant Fenix Lab read-only AI agent."""
from __future__ import annotations

import os
import streamlit as st

from agent.run import run_agent

st.set_page_config(page_title="Quant Fenix Lab", page_icon="📈", layout="wide")
st.title("Quant Fenix Lab")
st.caption("Agente de pesquisa quantitativa · MT5 + Profit CSV · simulação sem ordens reais")

with st.sidebar:
    st.subheader("Estado do agente")
    st.write("Modelo:", os.getenv("OPENAI_MODEL") or "Não configurado")
    st.write("MT5 WIN:", os.getenv("MT5_SYMBOL_WIN") or "Não configurado")
    st.write("MT5 WDO:", os.getenv("MT5_SYMBOL_WDO") or "Não configurado")
    st.write("Profit:", "CSV histórico")
    st.write("Execução:", "Paper trading; ordens reais desabilitadas")
    st.warning("O agente lê candles fechados e arquivos CSV. Não envia ordens reais.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Pergunte sobre WIN, WDO, dados ou simulações...")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Analisando dados e consultando ferramentas..."):
            try:
                answer = run_agent(prompt)
            except Exception as exc:
                answer = f"Falha ao executar o agente: {type(exc).__name__}: {exc}"
            st.markdown(answer)
    st.session_state.messages.append({"role": "assistant", "content": answer})
