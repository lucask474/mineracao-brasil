# 📊 Análise de Mineração no Brasil

Aplicação Streamlit para tese macroeconômica aplicada: sensibilidade do setor mineral brasileiro ao crescimento chinês, eficiência de capital (PTF), concentração de mercado e riscos de cauda.

## 🎯 Objetivo

- **Macro**: Elasticidade entre PIB da China e mineração no Brasil (beta, correlação móvel)
- **Micro**: Estrutura oligopolista (HHI, market share)
- **Risco**: Monte Carlo com caudas espessas, cenários de estresse e termômetro de risco

## 🚀 Como rodar (Windows)

1) Criar/ativar o ambiente virtual
```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

2) Instalar dependências
```powershell
pip install -r requirements.txt
```

3) Executar o app
```powershell
python -m streamlit run src/app.py
```

Abra `http://localhost:8501` no navegador.

## 📁 Estrutura

```
mineracao-brasil/
├── src/
│   ├── app.py        # Aplicação Streamlit
│   └── config.py     # Paleta de cores e limites centralizados
├── requirements.txt  # Dependências
├── README.md         # Este arquivo
└── data/             # (Opcional) entrada externa, se quiser substituir os hardcodes
```

## 📊 Dados (hardcoded de propósito)

- Séries históricas (PIB China, mineração BR, PTF proxy), market share, HHI, ROE/margens estão codificadas diretamente em `src/app.py` para demonstração rápida e reprodutível.
- Fontes referenciais: Banco Mundial (PIB), IBGE (mineração % PIB), estimativas de mercado para participação/HHI, relatórios da Vale para ROE/margens.
- Para uso em produção, troque por arquivos em `data/` ou conectores de API; aqui mantive hardcoded para facilitar divulgação e reprodutibilidade.

## 🛠️ Tecnologias

- Streamlit, Plotly, Pandas, NumPy (todos declarados em requirements)

## 📈 Insights exibidos no app

- Beta macro, correlação/R², regressão e rolling beta
- Concentração de exportações (China vs resto) e “boca do jacaré”
- Monte Carlo (normal vs t-Student) com VaR, prob. de colapso/boom e termômetro de risco
- HHI e pizza de market share; margens e ROE histórico com eventos de cauda

## ⚠️ Riscos narrativos

- Geopolítico (US–China), ambiental/ESG, demanda (transição energética), cambial (USD receita vs BRL custos)

## 👤 Autor

Lucas Kilian — projeto demonstrativo.
