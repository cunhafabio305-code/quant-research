"""Local Streamlit interface for Quant Fenix Lab read-only AI agent."""
from __future__ import annotations

import os
import streamlit as st

from agent.run import run_agent

st.set_page_config(page_title="Quant Fenix Lab", page_icon="📈", layout="wide")
st.title("Quant Fenix Lab")
st.caption("Agente de pesquisa quantitativa para WIN e WDO · MT5 + Profit CSV · simulação sem ordens reais")

with st.sidebar:
    st.subheader("Estado do agente")
    st.write("Modelo:", os.getenv("OPENAI_MODEL") or "Não configurado")
    st.write("Dados:", "CSV M15 versionados no repositório")
    st.write("Plataformas:", "MT5 leitura / Profit CSV histórico")\n    st.write("Execução:", "Paper trading somente; ordens reais desabilitadas")
    st.warning("O agente lê candles fechados do MT5 e CSV exportado do Profit. Não envia ordens reais.")
    st.markdown("[Documentação de configuração](docs/AI_AGENT_V1.md)")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Pergunte sobre WIN, WDO, volatilidade, correlação ou backtests...")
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
