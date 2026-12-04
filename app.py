import streamlit as st
import plotly.graph_objects as go
from streamlit_effects import confetti, fireworks
from streamlit_agraph import agraph, Node, Edge, Config

from utils.db import (
    get_jogador, criar_jogador, atualizar_jogador,
    registrar_decisao, salvar_snapshot, buscar_historico,
    buscar_ranking, buscar_maestria
)
from utils.engine import avaliar_formula
from utils.gamification import (
    calcular_novo_estado, calcular_dificuldade, calcular_proxima_revisao
)
from utils.narrative import feedback
from utils.styles import injetar_css

st.set_page_config(page_title="Hotel Smart — Sobrevivência", layout="wide")
injetar_css()

# ============ SITUAÇÕES ============
SITUACOES = [
    {
        "dia": 1, "funcao": "SOMA", "dificuldade": "normal",
        "situacao": "Some as hospedagens dos 4 meses (C4:F4) para fechar o relatório.",
        "contexto": {"C4": 150000, "D4": 165000, "E4": 172000, "F4": 210000},
        "resposta_correta": "=SOMA(C4:F4)", "resultado_esperado": 697000,
        "xp": 50, "dica": "Use =SOMA(C4:F4)"
    },
    {
        "dia": 2, "funcao": "SE", "dificuldade": "normal",
        "situacao": "Cliente PIX pediu 5% de desconto. Calcule o total sobre 1499.96.",
        "contexto": {"E3": 1499.96}, "resposta_correta": "=E3*0.95",
        "resultado_esperado": 1424.962, "xp": 60,
        "dica": "Multiplique por 0.95"
    },
    {
        "dia": 3, "funcao": "MÁXIMO", "dificuldade": "normal",
        "situacao": "Qual a MAIOR reserva do mês? O chefe precisa priorizar.",
        "contexto": {"E3": 1499.96, "E4": 1750.11, "E5": 2499.98, "E6": 2200.33, "E8": 7834.93},
        "resposta_correta": "=MÁXIMO(E3:E8)", "resultado_esperado": 7834.93, "xp": 55,
        "dica": "=MÁXIMO(E3:E8)"
    },
    {
        "dia": 4, "funcao": "MÉDIA", "dificuldade": "normal",
        "situacao": "Calcule a MÉDIA das reservas (E3:E8) para o ticket médio.",
        "contexto": {"E3": 1499.96, "E4": 1750.11, "E5": 2499.98, "E6": 2200.33, "E8": 7834.93},
        "resposta_correta": "=MÉDIA(E3:E8)", "resultado_esperado": 3156.862, "xp": 65,
        "dica": "=MÉDIA(E3:E8)"
    },
    {
        "dia": 5, "funcao": "PGTO", "dificuldade": "avancado",
        "situacao": "Simule a parcela do Home Theater 7.1 (R$5300, taxa 1.8% ao mês, 12x).",
        "contexto": {"B4": 5300, "C4": 0.018, "D4": 12},
        "resposta_correta": "=PGTO(C4;D4;-B4)", "resultado_esperado": 494.56, "xp": 80,
        "dica": "=PGTO(taxa; nper; -valor)"
    },
]

# ============ GRÁFICOS ============
def renderizar_graficos(historico):
    if not historico or len(historico) < 2:
        st.info("📊 Complete pelo menos 2 dias para ver a evolução.")
        return
    dias = [h["dia"] for h in historico]
    caixas = [h["caixa"] for h in historico]
    reps = [h["reputacao"] for h in historico]
    ests = [h["estresse"] for h in historico]

    c1, c2, c3 = st.columns(3)
    with c1:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=dias, y=caixas, mode="lines+markers",
                                 line=dict(color="#2ECC71", width=3),
                                 fill="tozeroy", fillcolor="rgba(46,204,113,0.1)"))
        fig.add_hline(y=0, line_dash="dash", line_color="red")
        fig.update_layout(title="💰 Caixa", height=260, margin=dict(l=10,r=10,t=40,b=10))
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = go.Figure(go.Indicator(
            mode="gauge+number", value=reps[-1], title={"text": "⭐ Reputação"},
            gauge={"axis": {"range": [0, 100]},
                   "bar": {"color": "#3498DB"},
                   "steps": [{"range": [0,30], "color": "#E74C3C"},
                             {"range": [30,60], "color": "#F39C12"},
                             {"range": [60,100], "color": "#2ECC71"}]}
        ))
        fig.update_layout(height=260, margin=dict(l=10,r=10,t=40,b=10))
        st.plotly_chart(fig, use_container_width=True)

    with c3:
        cores = ["#E74C3C" if e > 70 else "#F39C12" if e > 40 else "#2ECC71" for e in ests]
        fig = go.Figure(go.Bar(x=[f"D{d}" for d in dias], y=ests,
                               marker_color=cores, text=ests, textposition="outside"))
        fig.update_layout(title="😰 Estresse", height=260,
                          yaxis=dict(range=[0,100]), margin=dict(l=10,r=10,t=40,b=10))
        st.plotly_chart(fig, use_container_width=True)

# ============ ÁRVORE DE HABILIDADES ============
def renderizar_arvore(maestria: dict):
    st.subheader("🌳 Árvore de Habilidades (3 acertos consecutivos = maestria)")
    nodes, edges = [], []
    funcoes = [
        ("SOMA", "SOMA"), ("MÉDIA", "MÉDIA"), ("MÁXIMO", "MÁXIMO"),
        ("SE", "SE"), ("PGTO", "PGTO"),
    ]
    for fid, label in funcoes:
        nivel = maestria.get(fid, 0)
        if nivel >= 3:
            cor, icone = "#2ECC71", "✅"
        elif nivel > 0:
            cor, icone = "#F39C12", "🔄"
        else:
            cor, icone = "#95A5A6", "🔒"
        nodes.append(Node(id=fid, label=f"{icone} {label}", color=cor, size=30))
    
    edges = [Edge(source="SOMA", target="MÉDIA"),
             Edge(source="SOMA", target="MÁXIMO"),
             Edge(source="MÉDIA", target="SE"),
             Edge(source="MÁXIMO", target="PGTO")]
    
    config = Config(width=600, height=300, directed=True,
                    physics=True, hierarchical=False)
    agraph(nodes=nodes, edges=edges, config=config)

# ============ SIDEBAR / LOGIN ============
st.sidebar.title("🏨 Hotel Smart")
if "jogador_id" not in st.session_state:
    nome = st.sidebar.text_input("Seu nome")
    avatar = st.sidebar.selectbox("Avatar", ["👔", "🧑‍💼", "👩‍💼", "🧑‍💻", "👨‍🍳"])
    if st.sidebar.button("Começar jornada") and nome:
        j = criar_jogador(nome, avatar)
        if j:
            st.session_state.jogador_id = j["id"]
            st.rerun()
    st.stop()

jogador = get_jogador(st.session_state.jogador_id)
if not jogador:
    st.session_state.clear()
    st.rerun()

# ============ HEADER ============
st.title(f"{jogador['avatar']} {jogador['nome']} — Dia {jogador['dia_atual']}")
c1, c2, c3, c4 = st.columns(4)
c1.metric("XP", jogador["xp"])
c2.metric("Nível", jogador["nivel"])
c3.metric("Caixa", f"R$ {jogador['caixa']:,.0f}")
c4.metric("Reputação", f"{jogador['reputacao']:.0f}/100")

# ============ GRÁFICOS ============
historico = buscar_historico(st.session_state.jogador_id)
renderizar_graficos(historico)
st.divider()

# ============ ÁRVORE ============
maestria = buscar_maestria(st.session_state.jogador_id)
renderizar_arvore(maestria)
st.divider()

# ============ MISSÃO DO DIA (FRAGMENT) ============
@st.fragment
def missao_do_dia():
    jogador = get_jogador(st.session_state.jogador_id)
    dia = jogador["dia_atual"]
    sit = next((s for s in SITUACOES if s["dia"] == dia), None)
    
    if not sit:
        st.success("🎉 Todos os dias concluídos! O hotel está sob controle.")
        return
    
    dificuldade = calcular_dificuldade(st.session_state.jogador_id)
    st.subheader(f"📋 Missão do Dia {dia} — Dificuldade: {dificuldade.upper()}")
    st.markdown(f"> {sit['situacao']}")
    
    with st.expander("💡 Pedir dica (custa 10 XP)"):
        if st.button("Revelar dica", key="btn_dica"):
            atualizar_jogador(st.session_state.jogador_id,
                              {"xp": max(0, jogador["xp"] - 10)})
            st.info(sit["dica"])
            st.rerun()
    
    with st.form("form_missao"):
        resposta = st.text_input("Digite a fórmula:", placeholder="Ex: =SOMA(C4:F4)")
        col1, col2 = st.columns(2)
        with col1:
            enviar = st.form_submit_button("✅ Enviar", use_container_width=True)
        with col2:
            pular = st.form_submit_button("⏭️ Pular (-20 XP)", use_container_width=True)
    
    if enviar and resposta:
        res = avaliar_formula(resposta, sit["contexto"], sit["resultado_esperado"])
        acertou = res["acertou"]
        
        novo = calcular_novo_estado(jogador, acertou, sit["xp"], dificuldade)
        novo["dia_atual"] = dia + 1
        
        atualizar_jogador(st.session_state.jogador_id, novo)
        
        proxima = calcular_proxima_revisao(acertou)
        registrar_decisao(st.session_state.jogador_id, dia, sit["situacao"],
                          sit["funcao"], resposta, sit["resposta_correta"],
                          acertou, proxima)
        
        salvar_snapshot(st.session_state.jogador_id, dia + 1,
                        novo["caixa"], novo["reputacao"], novo["estresse"])
        
        if acertou:
            confetti(duration=2, key=f"acerto_{dia}")
            st.success(feedback(True, sit["xp"], 5000, 5))
            st.caption(f"Sua fórmula: `{resposta}` → {res['valor']:.2f}")
        else:
            # Screenshake via CSS
            st.markdown('<div class="shake">', unsafe_allow_html=True)
            st.error(feedback(False, 0, -3000, -8))
            st.markdown('</div>', unsafe_allow_html=True)
            if res["erro"]:
                st.caption(f"Erro: {res['erro']}")
            else:
                st.caption(f"Produziu {res['valor']:.2f} | Esperado: {sit['resultado_esperado']:.2f}")
            st.info(f"Correto: `{sit['resposta_correta']}`")
        
        st.rerun()
    
    if pular:
        atualizar_jogador(st.session_state.jogador_id, {
            "xp": max(0, jogador["xp"] - 20),
            "dia_atual": dia + 1,
            "caixa": jogador["caixa"] - 1000,
            "reputacao": max(0, jogador["reputacao"] - 3)
        })
        st.warning("Você pulou. -20 XP, -R$1.000, -3 reputação.")
        st.rerun()

missao_do_dia()

# ============ RANKING ============
with st.expander("🏆 Ranking da Turma"):
    ranking = buscar_ranking()
    for r in ranking:
        st.write(f"{r['avatar']} **{r['nome']}** — {r['xp']} XP (Nível {r['nivel']})")