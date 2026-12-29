"""Classificação determinística de chamados por palavras-chave.

É a versão de regras do MVP (substituível por LLM depois): identifica área,
prioridade e sinaliza revisão humana quando nenhuma regra casa. Stdlib only.
"""

from __future__ import annotations

from typing import Any

REGras_AREA: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("RH", ("demiss", "férias", "ferias", "benefício", "beneficio", "holerite", "ponto")),
    ("Financeiro", ("reembols", "pagamento", "nota fiscal", "nf", "boleto", "custo")),
    ("Comercial", ("cliente", "venda", "proposta", "contrato", "comercial")),
    ("TI", ("senha", "e-mail", "email", "computador", "sistema", "acesso", "rede")),
    ("Operacoes", ("entrega", "operação", "operacao", "estoque", "equipamento")),
)
_PRIORIDADE_ALTA = ("urgente", "atras", "parado", "fora do ar", "hoje", "imediat")


def classificar(texto: str) -> dict[str, Any]:
    """Classifica um chamado em área, prioridade e revisão humana.

    Args:
        texto: Descrição do chamado.

    Returns:
        Dicionário com ``area``, ``prioridade``, ``resumo``, ``confianca`` e
        ``revisao_humana``.

    Raises:
        ValueError: Se o texto for vazio.
    """
    limpo = texto.strip()
    if not limpo:
        raise ValueError("texto não pode ser vazio")
    minusculo = limpo.lower()

    area = "TI"
    confianca = 0.5
    revisao = True
    for nome, palavras in REGras_AREA:
        if any(p in minusculo for p in palavras):
            area = nome
            confianca = 0.8
            revisao = False
            break

    prioridade = "alta" if any(p in minusculo for p in _PRIORIDADE_ALTA) else "media"
    return {
        "area": area,
        "prioridade": prioridade,
        "resumo": limpo[:80],
        "confianca": confianca,
        "revisao_humana": revisao,
    }
