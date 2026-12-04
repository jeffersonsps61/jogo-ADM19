import formulas
import re
from openpyxl.utils import column_index_from_string, get_column_letter

def _expandir_range(match, contexto):
    """Expande C4:F4 para lista de valores do contexto."""
    inicio, fim = match.group(1), match.group(2)
    m_ini = re.match(r'([A-Z]+)(\d+)', inicio)
    m_fim = re.match(r'([A-Z]+)(\d+)', fim)
    if not m_ini or not m_fim:
        return match.group(0)
    
    col_ini, lin_ini = m_ini.groups()
    col_fim, lin_fim = m_fim.groups()
    
    if lin_ini == lin_fim and col_ini != col_fim:
        c_ini = column_index_from_string(col_ini)
        c_fim = column_index_from_string(col_fim)
        vals = []
        for c in range(c_ini, c_fim + 1):
            ref = f"{get_column_letter(c)}{lin_ini}"
            vals.append(str(contexto.get(ref, 0)))
        return "(" + ";".join(vals) + ")"
    return match.group(0)

def _substituir_ref(match, contexto):
    ref = match.group(0)
    return str(contexto.get(ref, 0))

def avaliar_formula(resposta: str, contexto: dict,
                    resultado_esperado: float,
                    tolerancia: float = 0.01) -> dict:
    """
    Avalia a fórmula do aluno contra o resultado esperado.
    Retorna dict com acertou, valor, erro, formula_expandida.
    """
    resposta = resposta.strip()
    if not resposta.startswith("="):
        return {"acertou": False, "valor": None,
                "erro": "A fórmula deve começar com =", "formula_expandida": None}
    
    try:
        # 1) Expande ranges (C4:F4 → lista de valores)
        expandida = re.sub(r'([A-Z]+\d+):([A-Z]+\d+)',
                           lambda m: _expandir_range(m, contexto),
                           resposta)
        # 2) Substitui referências individuais restantes
        expandida = re.sub(r'[A-Z]+\d+',
                           lambda m: _substituir_ref(m, contexto),
                           expandida)
        
        # 3) Avalia com formulas
        func = formulas.Parser().ast(expandida)[1].compile()
        valor = func()
        
        if isinstance(valor, tuple):
            valor = valor[0]
        
        acertou = abs(float(valor) - resultado_esperado) <= tolerancia
        return {"acertou": acertou, "valor": valor,
                "erro": None, "formula_expandida": expandida}
    except Exception as e:
        return {"acertou": False, "valor": None,
                "erro": str(e), "formula_expandida": None}