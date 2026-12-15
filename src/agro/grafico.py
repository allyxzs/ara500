"""Gráfico SVG determinístico: chuva registrada por mês e custo por talhão.

Gerado só com aritmética e formatação — mesmos dados, mesmos bytes.
"""
from __future__ import annotations

from xml.sax.saxutils import escape

from .core import DATA_REFERENCIA_DEMO, fazenda_exemplo


def grafico_svg(fazenda=None):
    fazenda = fazenda or fazenda_exemplo()
    meses = list(fazenda.chuva_por_mes().items())
    custos = [(t.nome, fazenda.custo_por_ha(t.nome)) for t in fazenda.talhoes]
    largura, altura = 820, 460
    max_chuva = max([mm for _, mm in meses] + [1.0])
    max_custo = max([c for _, c in custos] + [1.0])
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
        f'height="{altura}" viewBox="0 0 {largura} {altura}">',
        '<rect width="820" height="460" fill="#f7f0dc"/>',
        '<text x="40" y="48" font-family="Georgia, serif" font-size="26" '
        'fill="#3d2c14">ARA 500 · Agro &amp; Campo</text>',
        '<text x="40" y="76" font-family="Georgia, serif" font-size="15" '
        'fill="#6b5320">Chuva registrada por mês (mm) e custo de insumos '
        'por hectare (R$/ha) — fazenda de exemplo</text>',
    ]
    # Chuva: barras azuis à esquerda
    base, topo = 360, 130
    if meses:
        passo = 360 / len(meses)
        for i, (mes, mm) in enumerate(meses):
            h = (base - topo) * mm / max_chuva
            x = 50 + i * passo
            partes.append(
                f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{passo - 18:.1f}" '
                f'height="{h:.1f}" fill="#4a7fa5"/>')
            partes.append(
                f'<text x="{x + (passo - 18) / 2:.1f}" y="{base - h - 8:.1f}" '
                f'font-family="Georgia, serif" font-size="14" fill="#2c4a63" '
                f'text-anchor="middle">{mm:.1f}</text>')
            partes.append(
                f'<text x="{x + (passo - 18) / 2:.1f}" y="{base + 22}" '
                f'font-family="Georgia, serif" font-size="13" fill="#3d2c14" '
                f'text-anchor="middle">{escape(mes)}</text>')
    partes.append(f'<line x1="40" y1="{base}" x2="420" y2="{base}" '
                  'stroke="#3d2c14" stroke-width="2"/>')
    # Custo/ha: barras verdes à direita
    if custos:
        passo = 330 / len(custos)
        for i, (nome, custo) in enumerate(custos):
            h = (base - topo) * custo / max_custo
            x = 460 + i * passo
            partes.append(
                f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{passo - 18:.1f}" '
                f'height="{h:.1f}" fill="#5d8a3c"/>')
            partes.append(
                f'<text x="{x + (passo - 18) / 2:.1f}" y="{base - h - 8:.1f}" '
                f'font-family="Georgia, serif" font-size="13" fill="#38551f" '
                f'text-anchor="middle">{custo:.0f}</text>')
            rotulo = nome.replace("Talhão ", "").replace("Horta da ", "Horta ")
            partes.append(
                f'<text x="{x + (passo - 18) / 2:.1f}" y="{base + 22}" '
                f'font-family="Georgia, serif" font-size="12" fill="#3d2c14" '
                f'text-anchor="middle">{escape(rotulo)}</text>')
    partes.append(f'<line x1="450" y1="{base}" x2="800" y2="{base}" '
                  'stroke="#3d2c14" stroke-width="2"/>')
    partes.append(
        '<text x="40" y="430" font-family="Georgia, serif" font-size="13" '
        f'fill="#6b5320">Referência da demo: {DATA_REFERENCIA_DEMO.isoformat()}'
        ' · clima apenas registrado pelo usuário, sem previsão externa</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
