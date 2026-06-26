import streamlit as st
import pandas as pd
import requests
import random

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(page_title="Simulador Copa 2026", layout="wide", page_icon="⚽")

# --- TOGGLE DE TEMA (CLARO / ESCURO) ---
col_vazia, col_toggle = st.columns([8, 1])
with col_toggle:
    tema_escuro = st.toggle("🌙 Modo Escuro", value=False)

# --- CSS DINÂMICO BASEADO NO TEMA ---
if tema_escuro:
    bg_color = "#1e1e1e"
    text_color = "#f0f0f0"
    box_bg = "#2b2b2b"
    box_text = "#ffffff"
    border_soft = "#3d3d3d"
    border_hard = "#777777"
    verde_destaque = "#00FF7F"
    row_verde_bg = "#0f3d1f"
    input_bg = "#2b2b2b"
else:
    bg_color = "#f8f9fa"
    text_color = "#333333"
    box_bg = "#e9ecef"
    box_text = "#000000"
    border_soft = "#dcdcdc"
    border_hard = "#888888"
    verde_destaque = "#06AA48"
    row_verde_bg = "#e6f9ec"
    input_bg = "#ffffff"

st.markdown(f"""
    <style>
    .stApp {{ background-color: {bg_color}; }}
    h1, h2, h3, h4, p, span, div {{ color: {text_color} !important; font-family: 'Open Sans', sans-serif; }}
    hr {{ border-top: 2px solid {verde_destaque}; }}
    
    /* Caixa do Placar Fechado (Jogos Finalizados) */
    .placar-box {{
        font-size: 1.35rem;
        font-weight: 800;
        background-color: {box_bg};
        height: 42px !important;
        border-radius: 4px;
        display: flex;
        align-items: center;
        justify-content: center;
        width: 100%;
        color: {box_text} !important;
        border: 1px solid {border_soft};
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }}
    
    .divisor-x {{
        font-size: 1.1rem;
        font-weight: 700;
        color: #888888 !important;
        text-align: center;
        height: 42px;
        line-height: 42px;
        margin: 0;
    }}
    
    .time-nome-esq {{ font-size: 1.05rem; font-weight: 600; text-align: right; height: 42px; line-height: 42px; }}
    .time-nome-dir {{ font-size: 1.05rem; font-weight: 600; text-align: left; height: 42px; line-height: 42px; }}
    .sigla {{ font-size: 0.78rem; font-weight: 400; color: #888; margin: 0 5px; }}

    /* --- SOLUÇÃO DEFINITIVA PARA O TAMANHO DO INPUT --- */
    /* Alvo: contêiner baseweb externo do Streamlit */
    div[data-testid="stNumberInput"] > div {{
        height: 42px !important;
        min-height: 42px !important;
        max-height: 42px !important;
        border-radius: 4px;
        border: 1.5px solid {border_hard} !important;
        background-color: {input_bg} !important;
        box-sizing: border-box !important;
    }}
    div[data-testid="stNumberInput"] > div:focus-within {{
        border: 1.5px solid {verde_destaque} !important;
    }}
    /* Alvo: input interno real */
    div[data-testid="stNumberInput"] input {{
        text-align: center;
        font-size: 1.35rem;
        font-weight: bold;
        color: {box_text} !important;
        height: 38px !important; /* Ligeiramente menor para caber perfeito dentro da borda externa */
        padding: 0 !important;
        margin: 0 !important;
    }}
    div[data-testid="stNumberInput"] input::-webkit-inner-spin-button, 
    div[data-testid="stNumberInput"] input::-webkit-outer-spin-button {{ 
        -webkit-appearance: none; margin: 0; 
    }}
    
    thead tr th:first-child {{display:none}}
    tbody th {{display:none}}
    </style>
""", unsafe_allow_html=True)

st.markdown(f"<h1>⚽ Simulador da Copa do Mundo 2026</h1>", unsafe_allow_html=True)
st.markdown("<p>Os jogos oficiais são preenchidos automaticamente. Simule os placares em branco e veja o ranking atualizar em tempo real.</p>", unsafe_allow_html=True)

# --- BANDEIRAS E SIGLAS (Padrão FIFA / Panini) ---
bandeiras = {
    "México": ("🇲🇽", "MEX"), "África do Sul": ("🇿🇦", "RSA"), "Coreia do Sul": ("🇰🇷", "KOR"), "República Tcheca": ("🇨🇿", "CZE"),
    "Canadá": ("🇨🇦", "CAN"), "Bósnia e Herze.": ("🇧🇦", "BIH"), "Catar": ("🇶🇦", "QAT"), "Suíça": ("🇨🇭", "SUI"),
    "Brasil": ("🇧🇷", "BRA"), "Marrocos": ("🇲🇦", "MAR"), "Haiti": ("🇭🇹", "HAI"), "Escócia": ("🏴󠁧󠁢󠁳󠁣󠁴󠁿", "SCO"),
    "Estados Unidos": ("🇺🇸", "USA"), "Paraguai": ("🇵🇾", "PAR"), "Austrália": ("🇦🇺", "AUS"), "Turquia": ("🇹🇷", "TUR"),
    "Alemanha": ("🇩🇪", "GER"), "Curaçao": ("🇨🇼", "CUW"), "Costa do Marfim": ("🇨🇮", "CIV"), "Equador": ("🇪🇨", "ECU"),
    "Holanda": ("🇳🇱", "NED"), "Japão": ("🇯🇵", "JPN"), "Suécia": ("🇸🇪", "SWE"), "Tunísia": ("🇹🇳", "TUN"),
    "Bélgica": ("🇧🇪", "BEL"), "Egito": ("🇪🇬", "EGY"), "Irã": ("🇮🇷", "IRN"), "Nova Zelândia": ("🇳🇿", "NZL"),
    "Espanha": ("🇪🇸", "ESP"), "Cabo Verde": ("🇨🇻", "CPV"), "Arábia Saudita": ("🇸🇦", "KSA"), "Uruguai": ("🇺🇾", "URU"),
    "França": ("🇫🇷", "FRA"), "Senegal": ("🇸🇳", "SEN"), "Iraque": ("🇮🇶", "IRQ"), "Noruega": ("🇳🇴", "NOR"),
    "Argentina": ("🇦🇷", "ARG"), "Argélia": ("🇩🇿", "ALG"), "Áustria": ("🇦🇹", "AUT"), "Jordânia": ("🇯🇴", "JOR"),
    "Portugal": ("🇵🇹", "POR"), "RD Congo": ("🇨🇩", "COD"), "Uzbequistão": ("🇺🇿", "UZB"), "Colômbia": ("🇨🇴", "COL"),
    "Inglaterra": ("🏴󠁧󠁢󠁥󠁮󠁧󠁿", "ENG"), "Gana": ("🇬🇭", "GHA"), "Panamá": ("🇵🇦", "PAN"), "Croácia": ("🇭🇷", "CRO")
}

grupos_config = {
    "Grupo A": ["México", "África do Sul", "Coreia do Sul", "República Tcheca"],
    "Grupo B": ["Canadá", "Bósnia e Herze.", "Catar", "Suíça"],
    "Grupo C": ["Brasil", "Marrocos", "Haiti", "Escócia"],
    "Grupo D": ["Estados Unidos", "Paraguai", "Austrália", "Turquia"],
    "Grupo E": ["Alemanha", "Curaçao", "Costa do Marfim", "Equador"],
    "Grupo F": ["Holanda", "Japão", "Suécia", "Tunísia"],
    "Grupo G": ["Bélgica", "Egito", "Irã", "Nova Zelândia"],
    "Grupo H": ["Espanha", "Cabo Verde", "Arábia Saudita", "Uruguai"],
    "Grupo I": ["França", "Senegal", "Iraque", "Noruega"],
    "Grupo J": ["Argentina", "Argélia", "Áustria", "Jordânia"],
    "Grupo K": ["Portugal", "RD Congo", "Uzbequistão", "Colômbia"],
    "Grupo L": ["Inglaterra", "Gana", "Panamá", "Croácia"]
}

tradutor_times = {
    "Czechia": "República Tcheca", "Czech Republic": "República Tcheca",
    "Bosnia and Herzegovina": "Bósnia e Herze.", "Bosnia-Herzegovina": "Bósnia e Herze.", "Bosnia & Herzegovina": "Bósnia e Herze.",
    "Cape Verde": "Cabo Verde", "Cape Verde Islands": "Cabo Verde", "Cabo Verde": "Cabo Verde",
    "DR Congo": "RD Congo", "Congo DR": "RD Congo", "Democratic Republic of the Congo": "RD Congo", "Congo": "RD Congo",
    "Mexico": "México", "South Africa": "África do Sul", "South Korea": "Coreia do Sul", 
    "Canada": "Canadá", "Qatar": "Catar", "Switzerland": "Suíça",
    "Brazil": "Brasil", "Morocco": "Marrocos", "Haiti": "Haiti", "Scotland": "Escócia",
    "United States": "Estados Unidos", "Paraguay": "Paraguai", "Australia": "Austrália", "Turkey": "Turquia",
    "Germany": "Alemanha", "Curacao": "Curaçao", "Ivory Coast": "Costa do Marfim", "Côte d'Ivoire": "Costa do Marfim", "Ecuador": "Equador",
    "Netherlands": "Holanda", "Japan": "Japão", "Sweden": "Suécia", "Tunisia": "Tunísia",
    "Belgium": "Bélgica", "Egypt": "Egito", "Iran": "Irã", "New Zealand": "Nova Zelândia",
    "Spain": "Espanha", "Saudi Arabia": "Arábia Saudita", "Uruguay": "Uruguai",
    "France": "França", "Senegal": "Senegal", "Iraq": "Iraque", "Norway": "Noruega",
    "Argentina": "Argentina", "Algeria": "Argélia", "Austria": "Áustria", "Jordan": "Jordânia",
    "Portugal": "Portugal", "Uzbekistan": "Uzbequistão", "Colombia": "Colômbia",
    "England": "Inglaterra", "Ghana": "Gana", "Panama": "Panamá", "Croatia": "Croácia"
}

@st.cache_data(ttl=300) 
def buscar_dados_oficiais():
    API_KEY = "6080c765e46e4cb4aff786dbeb7ded3d"
    url = "https://api.football-data.org/v4/competitions/WC/matches"
    headers = {"X-Auth-Token": API_KEY}
    
    dados_processados = {}
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            partidas = response.json().get("matches", [])
            for partida in partidas:
                if not partida.get("homeTeam") or not partida.get("awayTeam"):
                    continue
                    
                time_casa_en = partida["homeTeam"].get("name", "")
                time_fora_en = partida["awayTeam"].get("name", "")
                
                time_casa = tradutor_times.get(time_casa_en, time_casa_en)
                time_fora = tradutor_times.get(time_fora_en, time_fora_en)
                status = partida["status"]
                
                chave = f"{time_casa}_{time_fora}"
                chave_inversa = f"{time_fora}_{time_casa}" 
                
                if status == "FINISHED":
                    gols_casa = partida["score"]["fullTime"]["home"]
                    gols_fora = partida["score"]["fullTime"]["away"]
                    dados_processados[chave] = {"status": "FINISHED", "golsA": gols_casa, "golsB": gols_fora}
                    dados_processados[chave_inversa] = {"status": "FINISHED", "golsA": gols_fora, "golsB": gols_casa}
                else:
                    dados_processados[chave] = {"status": "SCHEDULED"}
                    dados_processados[chave_inversa] = {"status": "SCHEDULED"}
    except Exception:
        pass

    return dados_processados

dados_oficiais = buscar_dados_oficiais()

random.seed(42)
sorteio_ids = {t: random.randint(1, 1000) for g in grupos_config.values() for t in g}

if "inputs_carregados" not in st.session_state:
    for grupo, times in grupos_config.items():
        confrontos = [(times[0], times[1]), (times[2], times[3]), (times[0], times[2]), 
                      (times[1], times[3]), (times[3], times[0]), (times[1], times[2])]
        for tA, tB in confrontos:
            chave = f"{tA}_{tB}"
            jogo_oficial = dados_oficiais.get(chave, {"status": "SCHEDULED"})
            
            if jogo_oficial["status"] == "FINISHED":
                st.session_state[f"gA_{tA}_{tB}"] = jogo_oficial["golsA"]
                st.session_state[f"gB_{tA}_{tB}"] = jogo_oficial["golsB"]
            else:
                st.session_state[f"gA_{tA}_{tB}"] = None
                st.session_state[f"gB_{tA}_{tB}"] = None
                
    st.session_state["inputs_carregados"] = True

terceiros_colocados = []

for grupo, times in grupos_config.items():
    st.markdown(f"<h3 style='margin-top: 30px; margin-bottom: 5px; color: {verde_destaque} !important;'>{grupo.upper()}</h3>", unsafe_allow_html=True)
    st.markdown("<hr>", unsafe_allow_html=True)
    
    times_stats = {t: {"Classificação": f"{bandeiras[t][0]} {t}", "P": 0, "J": 0, "V": 0, "E": 0, "D": 0, "GP": 0, "GC": 0, "SG": 0, "Sorteio": sorteio_ids[t], "Nome": t} for t in times}
    
    confrontos = [
        (times[0], times[1]), (times[2], times[3]),
        (times[0], times[2]), (times[1], times[3]),
        (times[3], times[0]), (times[1], times[2])
    ]
    
    for tA, tB in confrontos:
        gA = st.session_state.get(f"gA_{tA}_{tB}")
        gB = st.session_state.get(f"gB_{tA}_{tB}")
        
        if gA is not None and gB is not None:
            times_stats[tA]["J"] += 1; times_stats[tB]["J"] += 1
            times_stats[tA]["GP"] += int(gA); times_stats[tB]["GP"] += int(gB)
            times_stats[tA]["GC"] += int(gB); times_stats[tB]["GC"] += int(gA)
            
            if gA > gB:
                times_stats[tA]["P"] += 3; times_stats[tA]["V"] += 1; times_stats[tB]["D"] += 1
            elif gB > gA:
                times_stats[tB]["P"] += 3; times_stats[tB]["V"] += 1; times_stats[tA]["D"] += 1
            else:
                times_stats[tA]["P"] += 1; times_stats[tB]["P"] += 1; times_stats[tA]["E"] += 1; times_stats[tB]["E"] += 1

    for t in times_stats.values():
        t["SG"] = t["GP"] - t["GC"]

    times_ordenados = sorted(
        times_stats.values(),
        key=lambda x: (x["P"], x["SG"], x["GP"], x["V"], x["Sorteio"]),
        reverse=True
    )
    
    df_tabela = pd.DataFrame(times_ordenados).drop(columns=["Sorteio", "Nome"])
    df_tabela.index = range(1, 5)
    
    terceiro = dict(times_ordenados[2])
    terceiro["Grupo"] = grupo.split()[1]
    terceiros_colocados.append(terceiro)

    col_tab, space, col_jog = st.columns([1.6, 0.1, 1.3])
    
    with col_tab:
        st.dataframe(df_tabela, use_container_width=True)
        
    with col_jog:
        st.markdown("<p style='text-align: center; font-size: 0.9rem; font-weight: bold;'>JOGOS DO GRUPO</p>", unsafe_allow_html=True)
        
        for tA, tB in confrontos:
            chave = f"{tA}_{tB}"
            jogo_oficial = dados_oficiais.get(chave, {"status": "SCHEDULED"})
            
            c_tA, c_gA, c_X, c_gB, c_tB = st.columns([3, 1.2, 0.5, 1.2, 3], vertical_alignment="center")
            
            c_tA.markdown(f"<div class='time-nome-esq'>{tA} <span class='sigla'>{bandeiras[tA][1]}</span> {bandeiras[tA][0]}</div>", unsafe_allow_html=True)
            c_X.markdown("<div class='divisor-x'>X</div>", unsafe_allow_html=True)
            c_tB.markdown(f"<div class='time-nome-dir'>{bandeiras[tB][0]} <span class='sigla'>{bandeiras[tB][1]}</span> {tB}</div>", unsafe_allow_html=True)
            
            if jogo_oficial["status"] == "FINISHED":
                c_gA.markdown(f"<div class='placar-box'>{jogo_oficial['golsA']}</div>", unsafe_allow_html=True)
                c_gB.markdown(f"<div class='placar-box'>{jogo_oficial['golsB']}</div>", unsafe_allow_html=True)
            else:
                c_gA.number_input("", min_value=0, max_value=99, step=1, key=f"gA_{tA}_{tB}", label_visibility="collapsed")
                c_gB.number_input("", min_value=0, max_value=99, step=1, key=f"gB_{tA}_{tB}", label_visibility="collapsed")

# --- RANKING DOS TERCEIROS COLOCADOS ---
df_terceiros = pd.DataFrame(terceiros_colocados)
df_ranking = df_terceiros.sort_values(by=["P", "SG", "GP", "V"], ascending=[False, False, False, False]).reset_index(drop=True)
df_ranking = df_ranking[["Grupo", "Classificação", "P", "J", "V", "E", "D", "GP", "GC", "SG"]]
df_ranking.index = range(1, 13)

st.markdown("<br><hr>", unsafe_allow_html=True)
st.markdown(f"<h2 style='text-align: center; color: {verde_destaque} !important;'>🏆 Ranking dos Terceiros Colocados</h2>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center;'>As <strong>8 primeiras seleções</strong> na zona verde avançam para os <strong>16-avos de final</strong>.</p>", unsafe_allow_html=True)

def destacar_classificados(row):
    if row.name <= 8: 
        return [f'background-color: {row_verde_bg}; color: {verde_destaque}; font-weight: bold; border-left: 4px solid {verde_destaque}'] * len(row)
    return [f'color: {text_color}'] * len(row)

st.dataframe(df_ranking.style.apply(destacar_classificados, axis=1), use_container_width=True, height=450)