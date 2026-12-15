"""Relatório em texto do caderno de campo (usado pela demo e pela CLI)."""
from __future__ import annotations


def brl(valor):
    texto = f"{valor:,.2f}"
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")


def relatorio(fazenda, referencia):
    linhas = [
        f"Caderno de campo — {fazenda.nome}",
        f"Data de referência: {referencia.isoformat()}",
        "",
        f"Talhões: {len(fazenda.talhoes)} · Área total: "
        f"{fazenda.area_total_ha:.1f} ha · Custo de insumos: "
        f"{brl(fazenda.custo_total)}",
        "",
    ]
    for t in fazenda.talhoes:
        linhas.append(
            f"- {t.nome} · {t.cultura} · {t.area_ha:.1f} ha · "
            f"plantio {t.plantio.isoformat()} · colheita prevista "
            f"{t.colheita_prevista.isoformat()} "
            f"({t.dias_para_colheita(referencia)} dia(s)) · "
            f"ciclo {t.progresso(referencia) * 100:.0f}% · "
            f"custo {brl(fazenda.custo_talhao(t.nome))} "
            f"({brl(fazenda.custo_por_ha(t.nome))}/ha)")
    meses = fazenda.chuva_por_mes()
    linhas += ["", "Chuva registrada (pluviômetro da fazenda):"]
    for mes, mm in meses.items():
        linhas.append(f"- {mes}: {mm:.1f} mm")
    seca = fazenda.dias_sem_chuva(referencia)
    linhas.append(
        f"- Total registrado: {fazenda.chuva_acumulada():.1f} mm · "
        + (f"{seca} dia(s) desde a última chuva" if seca is not None
           else "nenhuma chuva registrada até a referência"))
    avisos = fazenda.alertas(referencia)
    linhas += ["", "Alertas por regra:"]
    if avisos:
        linhas += [f"! {a}" for a in avisos]
    else:
        linhas.append("- nenhum alerta na data de referência")
    return "\n".join(linhas) + "\n"
