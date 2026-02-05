# Quant Dominante Research: Dossiê Estatístico WIN/WDO 2025

Este repositório contém um estudo quantitativo profundo sobre a microestrutura e sazonalidade dos ativos **Mini Índice (WIN)** e **Mini Dólar (WDO)** na B3. Através de 12 meses de dados capturados tick-a-tick via MQL5, realizamos o "fatiamento" estatístico do comportamento institucional brasileiro.

---

## 📊 O Estudo: 16 Pilares de Inteligência de Mercado

A análise foi estruturada em 16 pontos fundamentais que separam o ruído aleatório da vantagem estatística (Edge).

### 1. Sazonalidade e Liquidez
*   **Mapa de Calor de Volatilidade:** Identificação visual das "Janelas de Ignição" (Hotspots) e "Zonas de Exaustão".
*   **DNA de Volatilidade (Violin Plots):** Anatomia do risco por hora, revelando onde a volatilidade é consistente e onde ocorrem os "Cisnes Negros".
*   **Impacto de Wall Street (US Open):** Prova estatística do salto de **+19.4%** na volatilidade durante a abertura das bolsas americanas.
*   **Sazonalidade Semanal:** Por que as segundas-feiras têm **80% de confiança** no range de abertura, enquanto as sextas-feiras são erráticas.

### 2. Microestrutura e Momentum
*   **Assimetria de Momentum às 10h15:** Comparativo de continuidade entre fluxos de compra e venda na abertura do mercado à vista.
*   **Opening Range Breakout (ORB):** Análise da probabilidade de os extremos do dia serem cravados na primeira hora de pregão.
*   **Probabilidade de "Streaks":** Estudo de inércia institucional (sequências de 3 candles da mesma cor) e sua variação horária.
*   **O Efeito Gap:** O impacto do deslocamento *overnight* na dinâmica do primeiro movimento do dia.

### 3. Dinâmica de Volume e Fluxo
*   **Eficiência do Volume (Correlação):** Regressão linear mapeando o esforço (volume) vs. resultado (amplitude).
*   **Power-Candles:** Cálculo de eficiência (Pontos/Volume) para detectar vácuos de liquidez e manipulação de preço.
*   **Filtro de Volume Exausto:** Identificação de clímax de mercado com **66.67% de probabilidade de reversão**.
*   **Estudo de Rejeição (Wicks):** Desmistificando o uso de pavios isolados como sinal de entrada (Mito do 50/50).

### 4. Engenharia de Risco (Quant Trading)
*   **Risco Ótimo (MAE vs MFE):** Cálculo matemático da "Fronteira do Violino" para definição de Stop Loss e Take Profit com expectativa positiva.
*   **Correlação Dinâmica WIN vs WDO:** O impacto da rejeição no Dólar como indicador antecedente para o Índice.
*   **Janela de Exaustão (12h00):** A prova matemática da perda de 35% da amplitude durante o horário de almoço.

---

## 🛠️ Tecnologia e Metodologia

### Coleta de Dados (MQL5)
Utilizamos um robô coletor de alta precisão (`mql5/RobotDataCollector.mq5`) que:
*   Captura dados em modo **"Cada Tick"**.
*   Implementa reconhecimento automático de **Calendário DST (USA)** para isolar o efeito real da abertura externa.
*   Exporta métricas avançadas de MAE/MFE e Tick Volume por candle.

### Análise de Dados (Python)
Processamento realizado em ambiente Jupyter Notebook (`notebooks/Analise_Exploratoria.ipynb`) utilizando:
*   **Pandas:** Manipulação de séries temporais e merges de correlação.
*   **Seaborn/Matplotlib:** Visualização estatística avançada.
*   **NumPy:** Cálculos de eficiência e assimetria.

---

## 🚀 Como Reproduzir este Estudo

1.  **Coleta:** Compile e execute o `RobotDataCollector.mq5` no MetaTrader 5 (Modo Backtest Visual ou Real).
2.  **Dados:** Coloque os arquivos `.csv` gerados no diretório `/data`.
3.  **Análise:** Execute o Jupyter Notebook em `/notebooks` para regenerar todos os 16 pontos de análise.

---

> **Aviso:** Este estudo tem fins educacionais e de pesquisa quantitativa. Rentabilidade passada não é garantia de retorno futuro. Opere sempre com gerenciamento de risco.

*Desenvolvido por Gean Machado*
---
- [LinkedIn](https://www.linkedin.com/in/gean-machado/)
- Email: geansm2@gmail.com
- [LinkedIn](https://www.linkedin.com/in/gean-machado/)
- Email: geansm2@gmail.com

