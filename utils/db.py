import streamlit as st
from supabase import create_client, Client
from datetime import datetime, timedelta

@st.cache_resource
def init_supabase() -> Client:
    """Inicializa cliente Supabase via secrets do Streamlit."""
    url = st.secrets["connections"]["supabase"]["SUPABASE_URL"]
    key = st.secrets["connections"]["supabase"]["SUPABASE_KEY"]
    return create_client(url, key)

def get_jogador(jogador_id: str):
    supabase = init_supabase()
    res = supabase.table("jogadores").select("*").eq("id", jogador_id).execute()
    return res.data[0] if res.data else None

def criar_jogador(nome: str, avatar: str = "👔"):
    supabase = init_supabase()
    res = supabase.table("jogadores").insert({
        "nome": nome, "avatar": avatar,
        "caixa": 50000, "reputacao": 70, "estresse": 20,
        "dia_atual": 1, "xp": 0, "nivel": 1
    }).execute()
    return res.data[0] if res.data else None

def atualizar_jogador(jogador_id: str, dados: dict):
    supabase = init_supabase()
    supabase.table("jogadores").update(dados).eq("id", jogador_id).execute()

def registrar_decisao(jogador_id: str, dia: int, situacao: str,
                      funcao: str, resposta: str, correta: str,
                      acertou: bool, proxima_revisao_dias: int = 1):
    supabase = init_supabase()
    supabase.table("decisoes").insert({
        "jogador_id": jogador_id, "dia": dia, "situacao": situacao,
        "funcao_exigida": funcao, "resposta_aluno": resposta,
        "resposta_correta": correta, "acertou": acertou,
        "proxima_revisao": (datetime.utcnow() + timedelta(days=proxima_revisao_dias)).isoformat()
    }).execute()

def salvar_snapshot(jogador_id: str, dia: int, caixa: float,
                    reputacao: float, estresse: int):
    supabase = init_supabase()
    supabase.table("historico_graficos").insert({
        "jogador_id": jogador_id, "dia": dia,
        "caixa": caixa, "reputacao": reputacao, "estresse": estresse
    }).execute()

def buscar_historico(jogador_id: str):
    supabase = init_supabase()
    res = supabase.table("historico_graficos")\
        .select("*").eq("jogador_id", jogador_id)\
        .order("dia", desc=False).execute()
    return res.data

def buscar_ranking(limite: int = 10):
    supabase = init_supabase()
    res = supabase.table("jogadores")\
        .select("nome,avatar,xp,nivel,reputacao")\
        .order("xp", desc=True).limit(limite).execute()
    return res.data

def buscar_ultimas_decisoes(jogador_id: str, n: int = 10):
    supabase = init_supabase()
    res = supabase.table("decisoes")\
        .select("*").eq("jogador_id", jogador_id)\
        .order("criado_em", desc=True).limit(n).execute()
    return res.data

def buscar_maestria(jogador_id: str):
    """Retorna dict {funcao: acertos_consecutivos} para a árvore de habilidades."""
    supabase = init_supabase()
    res = supabase.table("decisoes")\
        .select("funcao_exigida,acertou")\
        .eq("jogador_id", jogador_id)\
        .order("criado_em", desc=True).execute()
    
    maestria = {}
    for d in res.data:
        f = d.get("funcao_exigida", "")
        if f not in maestria:
            maestria[f] = 0
        if d["acertou"]:
            maestria[f] += 1
        else:
            break  # sequência quebrou
    return maestria