from utils.db import buscar_ultimas_decisoes

def calcular_novo_estado(jogador: dict, acertou: bool, xp_recompensa: int,
                          dificuldade: str = "normal") -> dict:
    """Calcula novo estado do jogador após uma decisão."""
    if acertou:
        novo_xp = jogador["xp"] + xp_recompensa
        nova_caixa = jogador["caixa"] + 5000
        nova_rep = min(100, jogador["reputacao"] + 5)
        novo_est = max(0, jogador["estresse"] - 5)
    else:
        # Erro dói no caixa e na reputação
        mult_caixa = -5000 if dificuldade == "avancado" else -3000
        mult_rep = -12 if dificuldade == "avancado" else -8
        novo_xp = jogador["xp"]
        nova_caixa = jogador["caixa"] + mult_caixa
        nova_rep = max(0, jogador["reputacao"] + mult_rep)
        novo_est = min(100, jogador["estresse"] + 10)
    
    novo_nivel = 1 + novo_xp // 100
    return {
        "xp": novo_xp, "nivel": novo_nivel,
        "caixa": nova_caixa, "reputacao": nova_rep,
        "estresse": novo_est
    }

def calcular_dificuldade(jogador_id: str) -> str:
    """Ajusta dificuldade com base na taxa de acerto recente."""
    decisoes = buscar_ultimas_decisoes(jogador_id, n=10)
    if len(decisoes) < 3:
        return "normal"
    taxa = sum(1 for d in decisoes if d["acertou"]) / len(decisoes)
    if taxa > 0.80:
        return "avancado"
    elif taxa < 0.55:
        return "assistido"
    return "normal"

def calcular_proxima_revisao(acertou: bool, intervalo_atual: int = 1) -> int:
    """Repetição espaçada: acerto dobra intervalo; erro reseta para 1 dia."""
    if acertou:
        return min(intervalo_atual * 2, 30)
    return 1