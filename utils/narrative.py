import random

CHEFE = "👔 Sr. Diretor"
RH = "👩‍💼 RH"
TI = "🧑‍💻 TI"

ACERTOS = [
    "{chefe}: Excelente trabalho! O fechamento saiu limpo e o hotel economizou tempo.",
    "{chefe}: É por isso que te contratei. Continue assim e você chega a gerente.",
    "{rh}: O RH notou seu desempenho. Continue batendo as metas.",
]

ERROS = [
    "{chefe}: Isso vai custar caro. O caixa sentiu o impacto.",
    "{chefe}: Revise essa fórmula. O relatório não pode sair errado.",
    "{ti}: O sistema registrou um erro no fechamento. Corrija e tente novamente.",
]

def feedback(acertou: bool, xp: int = 0, caixa_delta: int = 0,
             reputacao_delta: int = 0) -> str:
    base = random.choice(ACERTOS if acertou else ERROS)
    msg = base.format(chefe=CHEFE, rh=RH, ti=TI)
    if acertou:
        msg += f" (+{xp} XP | Caixa +R${caixa_delta:,.0f} | Reputação +{reputacao_delta})"
    else:
        msg += f" (Caixa R${caixa_delta:,.0f} | Reputação {reputacao_delta})"
    return msg