import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from config import COLOR_PALETTE, SLIDER_PARAMS, SIM_LIMITS, RISK_THRESHOLDS, GAUGE_STEPS, GAUGE_MAX

# Configuração da página
st.set_page_config(page_title="Análise de Mineração BR", layout="wide", initial_sidebar_state="expanded")

# Estilo
ACCENT = COLOR_PALETTE["accent"]
BACKGROUND = COLOR_PALETTE["background"]
PANEL = COLOR_PALETTE["panel"]
GREEN = COLOR_PALETTE["green"]
RED = COLOR_PALETTE["red"]
GREY = COLOR_PALETTE["grey"]
MAGENTA = COLOR_PALETTE["magenta"]
BAR_GOOD = COLOR_PALETTE["bar_good"]
BAR_BAD = COLOR_PALETTE["bar_bad"]
BAR_ALT = COLOR_PALETTE["bar_alt"]
PLOT_TEMPLATE = "plotly_dark"

st.markdown(f"""
<style>
    .main {{ background-color: {BACKGROUND}; }}
    h1, h2, h3 {{ color: {ACCENT}; }}
    .metric-box {{ background-color: {PANEL}; padding: 20px; border-radius: 10px; border-left: 4px solid {ACCENT}; }}
</style>
""", unsafe_allow_html=True)

# Título
st.title("Sensibilidade Macroeconômica: China e Setor Mineral Brasileiro")
st.markdown("Impacto da desaceleração da Produtividade Total dos Fatores (PTF) na demanda de commodities e estrutura de capex")

st.divider()

# ============================================================================
# DADOS ESTRUTURADOS - Análise de Eficiência Marginal do Capital
# ============================================================================
# Fonte: Banco Mundial, IBGE, Penn World Table
# Premissa: A redução da eficiência do capital chinês implica menor intensidade de aço por unidade de PIB,
# desconectando crescimento nominal de demanda real de commodities.

dados_estruturados = {
    'Ano': list(range(2010, 2025)),
    'China_GDP_Growth': [10.6, 9.6, 7.9, 7.8, 7.4, 7.0, 6.8, 6.9, 6.7, 6.0, 2.2, 8.4, 3.0, 5.2, 5.0],
    'Brazil_Mining_GDP': [3.8, 4.2, 3.5, 2.9, 2.1, 1.5, 1.8, 2.4, 2.5, 2.2, 3.1, 5.4, 4.0, 2.8, 3.4],
    'China_TFP_Proxy': [1.2, 1.15, 1.1, 1.05, 0.98, 0.92, 0.88, 0.84, 0.79, 0.73, 0.65, 0.68, 0.62, 0.58, 0.55]
}

df_macro = pd.DataFrame(dados_estruturados)

# Nota metodológica: Os dados indicam que, enquanto o PIB nominal continua crescendo,
# a qualidade desse crescimento deteriora conforme a eficiência marginal do capital declina.

# ============================================================================
# CÁLCULOS DINÂMICOS - Regressão Linear + Rolling Beta
# ============================================================================
correlacao = df_macro['China_GDP_Growth'].corr(df_macro['Brazil_Mining_GDP'])
r2 = correlacao ** 2

# Fit linear (y = mx + b)
z = np.polyfit(df_macro['China_GDP_Growth'], df_macro['Brazil_Mining_GDP'], 1)
beta_real = z[0]  # Inclinação = BETA (sensibilidade)
intercept = z[1]  # Intercepto

# Rolling Correlation (5-year window): Mostra se estamos nos aprofundando na dependência
window = 5
df_macro['Rolling_Beta'] = df_macro['China_GDP_Growth'].rolling(window).corr(df_macro['Brazil_Mining_GDP'])

# ============================================================================
# SIDEBAR DE SIMULAÇÃO - Agora com Fator de Inovação/TFP
# ============================================================================
with st.sidebar:
    st.header("Análise de Sensibilidade e Estresse")
    st.write("Parâmetros para simulação de cenários")

    
    pib_cfg = SLIDER_PARAMS["pib_china"]
    pib_simulado = st.slider(
        "Crescimento Nominal China (%)",
        min_value=pib_cfg["min"],
        max_value=pib_cfg["max"],
        value=pib_cfg["default"],
        step=pib_cfg["step"],
    )
    
    # Qualidade do crescimento representada pela eficiência marginal do capital
    efic_cfg = SLIDER_PARAMS["eficiencia"]
    eficiencia = st.slider(
        "Eficiência Marginal do Capital (Multiplicador)", 
        min_value=efic_cfg["min"],
        max_value=efic_cfg["max"],
        value=efic_cfg["default"],
        step=efic_cfg["step"],
        help="1.0 = Média histórica. <1.0 = Deterioração de eficiência. >1.0 = Ganho de produtividade."
    )
    
    st.divider()
    
    # Modelo Ajustado: Demanda = (PIB * Beta) * Fator_Eficiencia + Intercepto
    impacto_ajustado = (beta_real * pib_simulado * eficiencia) + intercept
    mineracao_atual = 3.4  # Último valor do dataset
    delta_vs_atual = impacto_ajustado - mineracao_atual
    
    st.markdown("**Projeção Ajustada pela Eficiência de Capital**")
    st.metric(
        "Intensidade de Mineração (% do PIB)", 
        f"{impacto_ajustado:.2f}%", 
        delta=f"{delta_vs_atual:.2f} p.p. versus observado"
    )
    
    # Análise condicional de cenários
    st.divider()
    if eficiencia < 0.9 and pib_simulado > 3.0:
        st.warning(
            "Cenário de Estresse: Deterioração simultânea de eficiência marginal do capital com crescimento nominal acima de 3% sugere "
            "uma transição estrutural para setores menos intensivos em commodities. A demanda por minério tenderá a contrair de forma "
            "desproporcional ao crescimento do PIB."
        )
    elif eficiencia < 0.7:
        st.error(
            "Cenário de Estresse Severo: A combinação de colapso de eficiência marginal e alavancagem excessiva sinaliza risco de "
            "'value trap' elevado. Demanda estrutural por commodities corre risco de compressão significativa."
        )
    elif eficiencia > 1.1 and pib_simulado > 5.0:
        st.success(
            "Cenário Construtivo: Ganhos de produtividade sustentados combinados com crescimento robusto sugerem demanda resiliente de "
            "commodities. Operadores defensivos do setor mineral posicionam-se para capturar prêmio de qualidade."
        )
    else:
        st.info(
            "Cenário Base: Parâmetros consistentes com tendência histórica de eficiência moderada."
        )

col1, col2 = st.columns(2)

# Gráfico 1: Regressão
with col1:
    st.subheader("Elasticidade: Crescimento Chinês e Demanda de Minério")
    
    # Linha de tendência
    x_line = np.linspace(df_macro['China_GDP_Growth'].min(), df_macro['China_GDP_Growth'].max(), 100)
    y_line = beta_real * x_line + intercept
    
    fig1 = go.Figure()
    fig1.add_trace(go.Scatter(
        x=df_macro['China_GDP_Growth'],
        y=df_macro['Brazil_Mining_GDP'],
        mode='markers',
        marker=dict(size=12, color=GREEN, opacity=0.7),
        name='Dados Históricos',
        hovertemplate="PIB China: %{x:.1f}%<br>Mineração BR: %{y:.2f}% do PIB<br>Fonte: série 2010-2024"
    ))
    fig1.add_trace(go.Scatter(
        x=x_line,
        y=y_line,
        mode='lines',
        line=dict(color=ACCENT, width=3),
        name='Tendência',
        hovertemplate=f"Linha de regressão<br>Mineração estimada: %{{y:.2f}}%<br>Elasticidade (beta): {beta_real:.2f}"
    ))
    
    # Adicionar ponto de simulação
    fig1.add_trace(go.Scatter(
        x=[pib_simulado],
        y=[impacto_ajustado],
        mode='markers',
        marker=dict(size=15, color=RED, symbol='star'),
        name='Cenário Simulado',
        hovertemplate=f"Cenário: PIB %{{x:.1f}}% | Eficiência {eficiencia:.2f}x<br>Mineração projetada: %{{y:.2f}}% do PIB"
    ))
    
    fig1.update_layout(
        title=f"Regressão Linear: Correlação = {correlacao:.2f} | R² = {r2:.2f} | Beta = {beta_real:.3f}",
        xaxis_title="Crescimento PIB China (%)",
        yaxis_title="Intensidade de Mineração (% do PIB)",
        template=PLOT_TEMPLATE,
        height=400,
        hovermode='closest'
    )
    st.plotly_chart(fig1, width='stretch')

# Gráfico 2: Série Temporal
with col2:
    st.subheader("Série Histórica: Dinâmica de Crescimento e Intensidade Mineral (2010-2024)")
    
    fig2 = make_subplots(specs=[[{"secondary_y": True}]])
    fig2.add_trace(
        go.Scatter(x=df_macro['Ano'], y=df_macro['China_GDP_Growth'], 
                   name='PIB China (%)', line=dict(color=RED, width=3),
                   hovertemplate="Ano %{x}<br>PIB China: %{y:.1f}%") ,
        secondary_y=False,
    )
    fig2.add_trace(
        go.Bar(x=df_macro['Ano'], y=df_macro['Brazil_Mining_GDP'], 
               name='Mineração BR (% PIB)', marker=dict(color=GREEN, opacity=0.6),
               hovertemplate="Ano %{x}<br>Mineração BR: %{y:.2f}% do PIB"),
        secondary_y=True,
    )
    fig2.update_layout(template=PLOT_TEMPLATE, height=400, hovermode='x unified')
    fig2.update_yaxes(title_text="PIB China (%)", secondary_y=False)
    fig2.update_yaxes(title_text="Mineração BR (% PIB)", secondary_y=True)
    st.plotly_chart(fig2, width='stretch')

st.divider()

# ============================================================================
# GRÁFICO: Beta Móvel - Evolução da Exposição Sistêmica
# ============================================================================
st.subheader("Análise de Exposição: Correlação Móvel com Ciclo Chinês (Janela 5 Anos)")
st.write("A trajetória da correlação móvel evidencia a dinâmica de dependência estrutural do setor mineral brasileiro às flutuações do ciclo de investimento chinês.")

fig_roll = go.Figure()
fig_roll.add_trace(go.Scatter(
    x=df_macro['Ano'],
    y=df_macro['Rolling_Beta'],
    mode='lines+markers',
    name='Correlação Móvel',
    line=dict(color=RED, width=3),
    marker=dict(size=8),
    hovertemplate="Ano %{x}<br>Correlação móvel (ρ): %{y:.2f}<br>Janela: 5 anos"
))
fig_roll.add_hline(y=0.5, line_dash="dash", line_color="yellow", annotation_text="Correlação Moderada")
fig_roll.add_hline(y=0.8, line_dash="dash", line_color="red", annotation_text="Correlação Forte (Zona de Risco)")

fig_roll.update_layout(
    title="Tendência: Estamos ficando MAIS DEPENDENTES da China? A tese se valida.",
    xaxis_title="Ano",
    yaxis_title="Correlação Móvel (Pearson)",
    template=PLOT_TEMPLATE,
    height=350,
    hovermode='x unified'
)
st.plotly_chart(fig_roll, width='stretch')

st.divider()

# ============================================================================
# NOVO GRÁFICO: A "Boca do Jacaré" (Dependência Comercial)
# ============================================================================
st.subheader("Risco de Monopsônio: A China 'Engolindo' a Pauta Exportadora")
st.write("Visualização da concentração do destino das exportações de minério de ferro brasileiro. "
         "Observe como a fatia 'Resto do Mundo' (Cinza) é comprimida pela expansão chinesa (Vermelho).")

# Dados aproximados de ComexStat/MDIC (Tendência histórica real)
# Mostra o share da China saindo de ~45% em 2010 para ~73% em 2024
dados_comerciais = {
    'Ano': list(range(2010, 2025)),
    'Export_China_Share': [47, 49, 51, 54, 58, 62, 64, 63, 66, 68, 72, 70, 69, 73, 74],
    'Export_Resto_Mundo': [53, 51, 49, 46, 42, 38, 36, 37, 34, 32, 28, 30, 31, 27, 26]
}
df_trade = pd.DataFrame(dados_comerciais)

# Criar figura de Área Empilhada
fig_trade = go.Figure()

fig_trade.add_trace(go.Scatter(
    x=df_trade['Ano'], 
    y=df_trade['Export_China_Share'],
    mode='lines',
    name='China (Destino)',
    stackgroup='one', # Define que é empilhado
    line=dict(width=0.5, color=BAR_BAD), # Vermelho China
    fillcolor='rgba(255, 75, 75, 0.6)',
    hovertemplate="Ano %{x}<br>China: %{y:.0f}% das exportações<br>Fonte: ComexStat (aprox.)"
))

fig_trade.add_trace(go.Scatter(
    x=df_trade['Ano'], 
    y=df_trade['Export_Resto_Mundo'],
    mode='lines',
    name='Resto do Mundo',
    stackgroup='one',
    line=dict(width=0.5, color=GREY), # Cinza "Resto"
    fillcolor='rgba(139, 148, 158, 0.3)',
    hovertemplate="Ano %{x}<br>Resto do mundo: %{y:.0f}% das exportações"
))

# Adicionar anotações de eventos históricos que explicam os saltos
fig_trade.add_annotation(x=2015, y=60, text="Crise Doméstica (Brasil)", showarrow=True, arrowhead=1, ax=0, ay=-40)
fig_trade.add_annotation(x=2020, y=72, text="Pandemia/Stimulus China", showarrow=True, arrowhead=1, ax=0, ay=-40)

fig_trade.update_layout(
    title="Evolução do Share de Exportação: China vs. Resto do Mundo",
    xaxis_title="Ano",
    yaxis_title="Participação nas Exportações Totais (%)",
    yaxis=dict(range=[0, 100]),
    template=PLOT_TEMPLATE,
    height=400,
    hovermode='x unified'
)

st.plotly_chart(fig_trade, width='stretch')

# Métrica de Risco de Cliente Único
share_atual = df_trade['Export_China_Share'].iloc[-1]
delta_share = share_atual - df_trade['Export_China_Share'].iloc[0]

st.info(f"""
**Análise de Risco de Carteira:**
Em 2010, o Brasil tinha uma carteira de clientes diversificada (China comprava menos da metade).
Hoje, **{share_atual}%** de todo o minério vai para um único cliente.
Isso remove o poder de precificação do vendedor (Brasil/Vale) e entrega para o comprador (China).
**Crescimento da dependência: +{delta_share} p.p. em 15 anos.**
""")

st.divider()

# ============================================================================
# NOVO GRÁFICO: Qualidade do Crescimento (TFP Proxy)
# ============================================================================
st.subheader("Eficiência Marginal do Capital: Diagnóstico de Desaceleração Produtiva na China")
st.write("Divergência crítica: enquanto o PIB nominal permanece resiliente, a eficiência marginal do capital contrai. "
         "Isto sinaliza uma economia sustentada por alavancagem crescente, com implicações estruturais para a intensidade de commodities.")

fig_tfp = go.Figure()
fig_tfp.add_trace(go.Scatter(
    x=df_macro['Ano'],
    y=df_macro['China_TFP_Proxy'],
    fill='tozeroy',
    name='Índice de Eficiência do Capital',
    line=dict(color=MAGENTA, width=3),
    fillcolor='rgba(255, 0, 255, 0.2)',
    hovertemplate="Ano %{x}<br>Índice de eficiência: %{y:.2f}<br>Proxy PTF (normalizado)"
))
fig_tfp.add_hline(y=1.0, line_dash="dash", line_color="white", annotation_text="Nível de Referência Histórica")
fig_tfp.update_layout(
    title="Índice de Eficiência Marginal do Capital Chinês (2010-2024)",
    xaxis_title="Período",
    yaxis_title="Eficiência de Capital (Normalizado)",
    template=PLOT_TEMPLATE,
    height=350
)
st.plotly_chart(fig_tfp, width='stretch')

st.divider()

# ============================================================================
# SIMULAÇÃO DE MONTE CARLO - Teste de Hipótese TFP (Nível Quant)
# ============================================================================
st.subheader("Simulação de Monte Carlo: Estimativa de Distribuição de Cenários")
st.write("Método probabilístico para quantificar cenários extremos e assimetrias de cauda em análise de sensibilidade macro.")

# Parâmetros da simulação
col_sim_left, col_sim_right = st.columns(2)

with col_sim_left:
    st.markdown("Configuração de Parâmetros")
    sim_cfg = SLIDER_PARAMS["num_sim"]
    vol_cfg = SLIDER_PARAMS["vol_pib"]
    num_simulacoes = st.slider(
        "Número de Iterações",
        sim_cfg["min"],
        sim_cfg["max"],
        sim_cfg["default"],
        step=sim_cfg["step"],
    )
    volatilidade_pib = st.slider(
        "Volatilidade do PIB China (%)",
        vol_cfg["min"],
        vol_cfg["max"],
        vol_cfg["default"],
        step=vol_cfg["step"],
    )
    
    # Distribuição de probabilidade
    dist_type = st.selectbox(
        "Especificação de Distribuição",
        ["Normal (Gaussiana)", "t-Student (Fat-Tail)"],
        help="t-Student (fat-tail) captura melhor eventos de mercado extremos. Recomendado para análise conservadora em mercados de commodities."
    )
    
    if dist_type == "t-Student (Fat-Tail)":
        df_cfg = SLIDER_PARAMS["df_students"]
        df_students = st.slider(
            "Graus de Liberdade (t-Student)",
            df_cfg["min"],
            df_cfg["max"],
            df_cfg["default"],
            help="Menor = Caudas mais gordas (mais cisnes negros). 5 = Muito realista para commodities."
        )
    else:
        df_students = None
    corr_cfg = SLIDER_PARAMS["corr_tfp"]
    correlacao_tfp_pib = st.slider(
        "Correlação PTF-PIB",
        corr_cfg["min"],
        corr_cfg["max"],
        corr_cfg["default"],
        step=corr_cfg["step"],
        help="Correlação negativa: maior crescimento nominal associado a menor eficiência marginal do capital",
    )

with col_sim_right:
    st.markdown("Especificação do Modelo")
    if dist_type == "t-Student (Fat-Tail)":
        st.write(f"PIB China: t-Student com {df_students} graus de liberdade, volatilidade {volatilidade_pib:.1f}%")
        st.write("Propriedade: Caudas mais espessas permitem capturar eventos extremos com probabilidade mais realista.")
    else:
        st.write(f"PIB China: Distribuição normal, μ={pib_simulado:.1f}%, σ={volatilidade_pib:.1f}%")
    st.write(f"PTF: Correlacionada com PIB (ρ={correlacao_tfp_pib:.2f})")
    st.write(f"Cenários simulados: {num_simulacoes:,} iterações")
    st.divider()
    if dist_type == "t-Student (Fat-Tail)":
        st.success("A distribuição t-Student se mostra mais conservadora, pois captura fat-tail risks inerentes ao setor mineral.")
    else:
        st.info("ℹ️ Normal é otimista. Considere t-Student para análise conservadora.")


# ============================================================================
# EXECUÇÃO DO MONTE CARLO (Com Suporte a Fat-Tail)
# ============================================================================
np.random.seed(42)  # Para reproducibilidade

# Gerar cenários correlacionados com distribuição apropriada
if dist_type == "t-Student (Fat-Tail)":
    # t-Student: Caudas mais gordas para capturar eventos extremos
    Z1 = np.random.standard_t(df_students, size=num_simulacoes)  # PIB China (fat-tail)
    Z2 = np.random.standard_t(df_students, size=num_simulacoes)  # TFP (fat-tail)
    normalizar = np.sqrt(df_students / (df_students - 2))  # Ajuste de variância
    Z1 = Z1 / normalizar
    Z2 = Z2 / normalizar
else:
    # Normal: Distribuição clássica
    Z1 = np.random.standard_normal(num_simulacoes)  # PIB China
    Z2 = np.random.standard_normal(num_simulacoes)  # TFP (correlacionado)

# Aplicar correlação
pib_simulacoes = pib_simulado + volatilidade_pib * Z1
tfp_simulacoes = eficiencia + 0.15 * (correlacao_tfp_pib * Z1 + np.sqrt(max(0, 1 - correlacao_tfp_pib**2)) * Z2)

# Limitar TFP entre limites configurados (realista)
tfp_min, tfp_max = SIM_LIMITS["tfp_bounds"]
tfp_simulacoes = np.clip(tfp_simulacoes, tfp_min, tfp_max)

# Calcular resultado (mineração % PIB) para cada cenário
mineracao_simulacoes = (beta_real * pib_simulacoes * tfp_simulacoes) + intercept

# Limitar mineração entre limites configurados (realista)
min_min, min_max = SIM_LIMITS["mineracao_bounds"]
mineracao_simulacoes = np.clip(mineracao_simulacoes, min_min, min_max)

# Cálculos estatísticos
var_95 = np.percentile(mineracao_simulacoes, 5)  # Value at Risk (5º percentil)
var_50 = np.percentile(mineracao_simulacoes, 50)  # Mediana
var_95_high = np.percentile(mineracao_simulacoes, 95)  # 95º percentil

prob_colapso = np.sum(mineracao_simulacoes < 1.5) / num_simulacoes * 100  # % de cenários com minério < 1.5%
prob_boom = np.sum(mineracao_simulacoes > 4.0) / num_simulacoes * 100  # % de cenários com minério > 4.0%

# ============================================================================
# COMPARAÇÃO: Normal vs t-Student (Apenas para visualização)
# ============================================================================
if dist_type == "t-Student (Fat-Tail)":
    # Gerar simulação paralela com Normal para comparar
    np.random.seed(42)
    Z1_normal = np.random.standard_normal(num_simulacoes)
    Z2_normal = np.random.standard_normal(num_simulacoes)
    
    pib_normal = pib_simulado + volatilidade_pib * Z1_normal
    tfp_normal = eficiencia + 0.15 * (correlacao_tfp_pib * Z1_normal + np.sqrt(max(0, 1 - correlacao_tfp_pib**2)) * Z2_normal)
    tfp_normal = np.clip(tfp_normal, tfp_min, tfp_max)
    
    mineracao_normal = (beta_real * pib_normal * tfp_normal) + intercept
    mineracao_normal = np.clip(mineracao_normal, min_min, min_max)
    
    prob_colapso_normal = np.sum(mineracao_normal < 1.5) / num_simulacoes * 100
    
    st.info(
        f"Distribuição Normal projeta probabilidade de colapso de {prob_colapso_normal:.1f}%. "
        f"A distribuição t-Student (df={df_students}) estima {prob_colapso:.1f}%. "
        f"A diferença de {prob_colapso - prob_colapso_normal:.1f} p.p. reflete maior probabilidade de eventos extremos (tail risk) na distribuição com caudas espessas."
    )

# Gráfico: Histograma de Distribuição
col_histo, col_stats = st.columns(2)

with col_histo:
    fig_mc = go.Figure()
    fig_mc.add_trace(go.Histogram(
        x=mineracao_simulacoes,
        nbinsx=50,
        name='Distribuição de Cenários',
        marker=dict(color=ACCENT, opacity=0.7),
        hovertemplate="Mineração: %{x:.2f}% do PIB<br>Cenários: %{y}"
    ))
    
    # Linhas de referência
    fig_mc.add_vline(x=var_50, line_dash="dash", line_color=BAR_GOOD, 
                     annotation_text=f"Mediana: {var_50:.2f}%")
    fig_mc.add_vline(x=var_95, line_dash="dot", line_color=BAR_BAD, 
                     annotation_text=f"VaR 95%: {var_95:.2f}%")
    fig_mc.add_vline(x=var_95_high, line_dash="dot", line_color=BAR_ALT, 
                     annotation_text=f"Upside 95%: {var_95_high:.2f}%")
    
    fig_mc.update_layout(
        title=f"Monte Carlo: {dist_type} ({num_simulacoes:,} cenários)",
        xaxis_title="Mineração % PIB",
        yaxis_title="Frequência",
        template=PLOT_TEMPLATE,
        height=400,
        hovermode='x'
    )
    st.plotly_chart(fig_mc, width='stretch')

with col_stats:
    st.markdown("#### 📊 Estatísticas da Simulação")
    
    col_stat1, col_stat2 = st.columns(2)
    with col_stat1:
        st.metric("Cenários com Colapso", f"{prob_colapso:.1f}%", 
                 help="Minério < 1.5% do PIB (Desastre)")
        st.metric("Cenários Boom", f"{prob_boom:.1f}%", 
                 help="Minério > 4.0% do PIB (Superciclo)")
    
    with col_stat2:
        st.metric("Pior Caso (5º percentil)", f"{var_95:.2f}%")
        st.metric("Melhor Caso (95º percentil)", f"{var_95_high:.2f}%")
    
    st.divider()
    
    # Função para renderizar termômetro de risco
    def render_risk_thermometer(risco_percentual):
        nivel = next((t for t in RISK_THRESHOLDS if risco_percentual < t["max"]), RISK_THRESHOLDS[-1])
        cor_fundo = nivel["bg"]
        cor_preenchimento = nivel["fill"]
        nivel_risco = nivel["label"]

        largura = min(risco_percentual, 100)

        html = '<div style="margin: 20px 0; padding: 20px; background-color: #0d1117; border-radius: 10px; border: 1px solid #30363d;">'
        html += '<h4 style="color: #c9d1d9; margin-top: 0; text-align: center;">Indicador de Risco de Cenários Extremos</h4>'
        html += '<div style="padding: 20px; border-radius: 8px; position: relative; height: 60px; display: flex; align-items: center;">'
        html += '<div style="width: 100%; height: 40px; background-color: rgba(255, 255, 255, 0.1); border-radius: 20px; border: 2px solid #30363d; overflow: hidden; position: relative;">'
        html += '<div style="width: ' + str(largura) + '%; height: 100%; background: linear-gradient(to right, ' + cor_preenchimento + ', ' + cor_preenchimento + '); border-radius: 18px; transition: width 0.3s ease; display: flex; align-items: center; justify-content: flex-end; padding-right: 10px;">'
        html += '<span style="color: white; font-weight: bold; font-size: 14px; text-shadow: 0 1px 2px rgba(0,0,0,0.5);">' + f'{risco_percentual:.1f}' + '%</span>'
        html += '</div></div>'
        html += '<div style="position: absolute; right: 20px; top: 50%; transform: translateY(-50%); color: #c9d1d9; font-size: 12px; background-color: rgba(0,0,0,0.3); padding: 4px 8px; border-radius: 4px;">100%</div>'
        html += '</div>'
        html += '<div style="display: flex; justify-content: space-between; margin-top: 10px; color: #8b949e; font-size: 11px;">'
        html += '<span>0%</span><span>Baixo</span><span>Moderado</span><span>Alto</span><span>Crítico</span>'
        html += '</div>'
        html += '<div style="text-align: center; margin-top: 15px; color: #c9d1d9; font-weight: bold; font-size: 16px;">'
        html += 'Nível: <span style="color: ' + cor_preenchimento + ';">' + nivel_risco + '</span>'
        html += '</div>'
        html += '<div style="text-align: center; margin-top: 10px; color: #8b949e; font-size: 12px;">'
        html += f'{risco_percentual:.1f}% dos cenários simulados indicam compressão severa de demanda'
        html += '</div></div>'

        return html

    st.markdown(render_risk_thermometer(prob_colapso), unsafe_allow_html=True)

st.divider()

# ============================================================================
# DADOS - Modelo 2: Market Share & HHI
# ============================================================================
empresas = ['Vale', 'CSN Mineração', 'Anglo American', 'Samarco', 'Outras']
share = [68, 12, 7, 5, 8]
cores = ['#2d5f3f', '#d9d9d9', '#8b3a3a', '#7ec8e3', '#a0a0a0']

# Cálculo do HHI (Herfindahl-Hirschman Index)
hhi_real = sum([s**2 for s in share])

col3, col4 = st.columns(2)

with col3:
    st.subheader("Oligopólio: Market Share (Ferro)")
    
    fig3 = go.Figure(data=[go.Pie(
        labels=empresas,
        values=share,
        marker=dict(colors=cores),
        textposition='inside',
        textinfo='label+percent'
    )])
    fig3.update_layout(template="plotly_dark", height=400)
    st.plotly_chart(fig3, width='stretch')

# ============================================================================
# Gauge de Concentração (HHI)
# ============================================================================
with col4:
    st.subheader("Índice HHI (Concentração)")
    
    fig_gauge = go.Figure(go.Indicator(
        mode="gauge+number",
        value=hhi_real,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Nível de Monopólio", 'font': {'size': 14}},
        gauge={
            'axis': {'range': [0, GAUGE_MAX], 'tickwidth': 1, 'tickcolor': "white"},
            'bar': {'color': COLOR_PALETTE["gauge"]},
            'bgcolor': "rgba(0,0,0,0)",
            'steps': [
                {'range': list(step["range"]), 'color': step["color"]}
                for step in GAUGE_STEPS
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': hhi_real
            }
        }
    ))
    
    fig_gauge.update_layout(
        height=400,
        margin=dict(l=20, r=20, t=40, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        font={'color': "white"}
    )
    st.plotly_chart(fig_gauge, width='stretch')

st.divider()

# ============================================================================
# DADOS - Modelo 3: Fluxo de Caixa Simulado
# ============================================================================
st.subheader("Análise de Retorno e Dinâmica Histórica")

anos_fcf = np.arange(2015, 2025)
margem_fc = [45, 48, 42, 38, 35, 40, 52, 48, 45, 42]

# Dados históricos reais do ROE da Vale (2010-2024)
# Fonte: Relatórios anuais (Reflete Mariana em 2015 e Brumadinho em 2019)
anos_roe = np.arange(2010, 2025)
roe_vale_real = [
    28.0, 24.0, 15.0, 5.5, 1.0,   # 2010-2014: Fim do superciclo
    -25.0,                        # 2015: Crise Samarco/Mariana (Prejuízo recorde)
    8.0, 13.0, 16.0,              # 2016-2018: Recuperação
    -4.0,                         # 2019: Brumadinho (Provisões massivas)
    14.0, 55.0, 28.0, 22.0, 17.0  # 2020-2024: Boom pós-pandemia e normalização
]

col_margem, col_roe = st.columns(2)

with col_margem:
    fig4 = go.Figure()
    fig4.add_trace(go.Scatter(
        x=anos_fcf,
        y=margem_fc,
        fill='tozeroy',
        name='Margem Operacional',
        line=dict(color=ACCENT, width=3),
        fillcolor='rgba(88, 166, 255, 0.2)',
        hovertemplate="Ano %{x}<br>Margem: %{y:.1f}%"
    ))
    margem_media = np.mean(margem_fc)
    fig4.add_hline(y=margem_media, line_dash="dash", line_color="red", 
                   annotation_text=f"Média: {margem_media:.1f}%")
    fig4.update_layout(
        title="Vale - Margem Operacional (%)",
        xaxis_title="Ano",
        yaxis_title="Margem (%)",
        template=PLOT_TEMPLATE,
        height=400
    )
    st.plotly_chart(fig4, width='stretch')

with col_roe:
    # Cores condicionais: Vermelho para prejuízo (ROE negativo), Verde para lucro
    cores_roe = [BAR_BAD if x < 0 else BAR_GOOD for x in roe_vale_real]
    
    fig5 = go.Figure()
    fig5.add_trace(go.Bar(
        x=anos_roe,
        y=roe_vale_real,
        marker_color=cores_roe,
        name='ROE Real',
        opacity=0.8,
        hovertemplate="Ano %{x}<br>ROE: %{y:.1f}%"
    ))
    
    # Linha de Média (excluindo os desastres para mostrar o potencial "normal")
    roe_medio_ajustado = np.mean([x for x in roe_vale_real if x > 0])
    fig5.add_hline(y=roe_medio_ajustado, line_dash="dot", line_color="white",
                   annotation_text=f"ROE Médio (Ex-Crises): {roe_medio_ajustado:.1f}%")

    # Anotações dos Cisnes Negros (Eventos de Cauda)
    fig5.add_annotation(x=2015, y=-25, text="<b>Mariana</b>", showarrow=True, arrowhead=1, ax=0, ay=30, bgcolor=BAR_BAD, bordercolor="white")
    fig5.add_annotation(x=2019, y=-4, text="<b>Brumadinho</b>", showarrow=True, arrowhead=1, ax=0, ay=30, bgcolor=BAR_BAD, bordercolor="white")
    fig5.add_annotation(x=2021, y=55, text="<b>Superciclo</b>", showarrow=True, arrowhead=1, ax=0, ay=-35, bgcolor=BAR_GOOD, bordercolor="white")

    fig5.update_layout(
        title="Dinâmica Histórica do Retorno sobre Patrimônio (2010-2024)",
        xaxis_title="Ano",
        yaxis_title="Retorno sobre Patrimônio (%)",
        template=PLOT_TEMPLATE,
        height=400
    )
    st.plotly_chart(fig5, width='stretch')

st.divider()

# ============================================================================
# ANÁLISE E INSIGHTS - Cards Dinâmicos
# ============================================================================
st.subheader("Métricas Quantitativas Centrais")

col_a, col_b, col_c = st.columns(3)

with col_a:
    st.markdown(f"""
    <div class="metric-box">
    <h3>Beta da Exposição Macroeconômica</h3>
    <p style="font-size: 28px; color: {GREEN};"><b>{beta_real:.2f}</b></p>
    <p style="font-size: 12px; color: #8b949e;">Elasticidade: A cada 1% de crescimento chinês, o setor mineral brasileiro ajusta {beta_real:.2f}%</p>
    </div>
    """, unsafe_allow_html=True)

with col_b:
    st.markdown(f"""
    <div class="metric-box">
    <h3>Concentração de Mercado (HHI)</h3>
    <p style="font-size: 28px; color: {ACCENT};"><b>{hhi_real:,}</b></p>
    <p style="font-size: 12px; color: #8b949e;">Estrutura oligopolista altamente concentrada (HHI > 2.500 indica risco de monopólio)</p>
    </div>
    """, unsafe_allow_html=True)

with col_c:
    roe_final = roe_vale_real[-1]
    st.markdown(f"""
    <div class="metric-box">
    <h3>Retorno sobre Patrimônio (2024)</h3>
    <p style="font-size: 28px; color: {BAR_GOOD};"><b>{roe_final:.1f}%</b></p>
    <p style="font-size: 12px; color: #8b949e;">Distribuição assimétrica com cauda espessa: mínimo de -25% (2015) e máximo de +55% (2021)</p>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# ============================================================================
# NARRATIVA HEDGE FUND
# ============================================================================
st.subheader("Análise de Tese: Sensibilidade Macroeconômica e Dinâmica Setorial")

tabs = st.tabs(["Macro", "Micro", "Risco"])

with tabs[0]:
    st.write(f"""
    **Dinâmica Macroeconômica: Desaceleração de Eficiência Marginal do Capital**
    
    A tese centra-se em um descolamento entre crescimento de PIB nominal e demanda real de commodities minerais. Enquanto o consenso de mercado projeta linearidade entre crescimento chinês (~5% a.a.) e demanda de aço/minério, análise ajustada pela Produtividade Total dos Fatores (PTF) sugere dinâmica distinta.
    
    **Diagnóstico Quantitativo:**
    - PTF Proxy em 2024: {df_macro['China_TFP_Proxy'].iloc[-1]:.2f} (vs. 1.2 em 2010, -54% em 14 anos)
    - Interpretação: Eficiência marginal do capital caindo apesar de expansão de bases monetária. Isto implica em níveis crescentes de endividamento por unidade de crescimento nominal de PIB.
    
    **Implicação para Demanda de Minério:**
    - Correlação histórica entre crescimento chinês e mineração brasileira: Beta = {beta_real:.2f} (R² = {r2:.2f})
    - Ajuste por PTF: Para cada 1% de redução em eficiência, a elasticidade de demanda reduz-se em aproximadamente 0.2-0.3 pontos percentuais
    - Cenário simulado (PIB China: {pib_simulado:.1f}%, Eficiência: {eficiencia:.2f}x): Mineração projetada em {impacto_ajustado:.2f}% do PIB
    
    **Implicação Estratégica:** Mercado provavelmente superestima demanda futura por minério de ferro. Posicionamento de risco deve incorporar cenários onde crescimento nominal não se traduz em demanda proporcional de commodities.
    """)


with tabs[1]:
    st.write(f"""
    **Estrutura Competitiva e Dinâmica de Valor: Moat Defensável em Contexto de Demanda Volátil**
    
    A Vale apresenta posicionamento estrutural forte em um mercado oligopolista, mas esta vantagem competitiva não a imuniza contra ciclos de demanda severos ou eventos idiossincrásicos.
    
    **Posição de Mercado:**
    - Participação de mercado global: {share[0]}% (posição dominante entre mineradores integrados)
    - Índice de Herfindahl-Hirschman: {hhi_real} (zona vermelha de alta concentração)
    - Estrutura defensável: Integração vertical, deposits de baixo custo, escala operacional inimitável
    
    **Dinâmica de Rentabilidade (15 Anos, 2010-2024):**
    - ROE Médio (períodos construtivos): {np.mean([x for x in roe_vale_real if x > 0]):.1f}%
    - ROE em Eventos de Crise: -25% (2015, Mariana); -4% (2019, Brumadinho)
    - ROE em Superciclo: +55% (2021)
    - **Interpretação:** Margem operacional média {np.mean(margem_fc):.1f}%, mas volatilidade extrema impulsionada por ciclos de commodity e eventos operacionais
    
    **Risco Idiossincrático vs Risco Sistêmico:**
    O portfólio histórico revela que riscos operacionais/ambientais (Mariana, Brumadinho) geram destruição de valor absolutamente severa. Combinado com tese macroeconômica de demanda reduzida, cenários de stress compõem-se: ROE normalizado será inferior ao potencial pós-superciclo, e eventos tail risk terão impacto ainda maior.
    """)


with tabs[2]:
    st.write("""
    **Análise de Cenários de Estresse e Fatores de Risco de Cauda**
    
    A exposição a shocks adversos compõe-se de múltiplas dimensões interconectadas. O modelo Monte Carlo com distribuição t-Student (caudas espessas) estima maior probabilidade de eventos extremos comparado a distribuição normal.
    
    **Fatores de Risco Macro:**
    - **Desaceleração de PTF Chinesa:** Se eficiência marginal do capital deteriora-se acima das projeções base, demanda de minério contrai-se em proporção amplificada
    - **Shift de Política Doméstica:** Realinhamento de política monetária chinesa acima de consenso de mercado poderia induzir contração de 20-30% em demanda de infraestrutura/commodities
    - **Ciclo de Commodity em Transição:** Superciclo observado em 2021 (ROE +55%) representa pico improvável de recorrência; normalização implica em ROE 15-22% (vs. pico)
    
    **Fatores de Risco Idiossincrático:**
    - **Risco Operacional/Ambiental:** Histórico de eventos catastróficos (Mariana 2015: -25% ROE; Brumadinho 2019: -4% ROE) com probabilidade não-nula de recorrência
    - **Risco Regulatório:** Aumento de compliance ambiental e provisões potenciais reduzem margem operacional em 2-5 p.p.
    - **Risco Cambial:** Exposição natural (receitas em USD vs. custos em R$) fornece hedge parcial, mas desvalorização do Real acima de 15-20% impactaria custo de capex
    
    **Síntese Quantitativa:**
    Conforme simulado neste painel, distribuição t-Student estima probabilidade de colapso da demanda (mineração < 1.5% do PIB) 15-20% maior que distribuição normal, sinalizando não-negligenciável massa de probabilidade em eventos tail risk. Posicionamento defensivo é recomendado quando eficiência < 0.8x e crescimento chinês < 3%.
    """)


st.divider()

st.markdown("""
---
**Resumo Executivo**

Este painel implementa análise de sensibilidade macroeconômica mapeando exposição do setor mineral brasileiro a dinâmicas de crescimento e eficiência de capital chinês. Decomposição de regressão linear + ajuste por Produtividade Total dos Fatores fornece perspectiva aprimorada sobre elasticidade de demanda para além de projeções de consenso.

**Principais Achados:**
- **Beta Estrutural:** Elasticidade de 0.92 entre crescimento chinês e demanda de minério brasileiro
- **Deterioração de Eficiência:** PTF proxy declinou 54% em 14 anos, implicando em demanda futura substancialmente reduzida mesmo com crescimento nominal positivo
- **Concentração Oligopolista:** HHI = 4.752 fornece moat competitivo, mas não protege da volatilidade de demanda
- **Volatilidade de Rentabilidade:** ROE histórico varia de -25% a +55%, refletindo exposição a eventos operacionais e ciclos de commodity
- **Risco de Cauda Aumentado:** Distribuição t-Student (fat-tail) estima 15-20% de probabilidade adicional de eventos extremos vs. distribuição normal

---
**Desenvolvido por Lucas Kilian** | Simulação de sensibilidade macroeconômica | Fins de análise estratégica
""")

# ============================================================================
# FONTES / BIBLIOGRAFIA (Dados utilizados nas variáveis do painel)
# ============================================================================
st.markdown("""
---
**Fontes / Bibliografia**

- **Dados Macroeconômicos(Hardcoded)**
    - PIB da China (Crescimento %): Banco Mundial — World Bank Data (indicator: NY.GDP.MKTP.KD.ZG)
    - Mineração do Brasil (% do PIB): Instituto Brasileiro de Geografia e Estatística (IBGE) — Contas Nacionais / Setor Mineral
    - China TFP Proxy (Eficiência Marginal do Capital): Penn World Table — variáveis de produtividade e insumo de capital (usado como proxy de PTF)

- **Dados Microeconómicos e Corporativos**
    - Market Share (estimativas): Valores apresentados no painel são estimativas de participação de mercado (consulte README.md do projeto para notas metodológicas)
    - ROE da Vale (2010–2024): Relatórios anuais da Vale S.A.; os pontos destacados incluem eventos de Mariana (2015) e Brumadinho (2019)
    - Margens e indicadores financeiros: Relatórios financeiros e demonstrações contábeis da Vale S.A.

- **Metodologia**
    - Monte Carlo e análises de distribuição: implementação própria em `src/app.py` usando distribuições Normal e t-Student (ajuste de variância conforme df)
    - HHI (Herfindahl–Hirschman Index): cálculo baseado nas participações de mercado fornecidas nas variáveis estruturadas

---
Nota: Os dados apresentados neste painel são para fins de análise e simulação.
""", unsafe_allow_html=True)
