#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820×460) a partir dos dados da demo.

Desenho com PIL imitando o caderno de campo: capa de madeira, papel pautado,
espiral e fichas de talhão. Sem rede, determinístico.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from PIL import Image, ImageDraw, ImageFont

from agro.core import DATA_REFERENCIA_DEMO, fazenda_exemplo

RAIZ = Path(__file__).resolve().parent.parent
L, A = 820, 460


def fonte(tamanho, negrito=False):
    candidatos = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if negrito
        else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if negrito
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for c in candidatos:
        if Path(c).exists():
            return ImageFont.truetype(c, tamanho)
    return ImageFont.load_default()


def quadro(etapa):
    """etapa 0..5 revela o caderno linha a linha."""
    f = fazenda_exemplo()
    ref = DATA_REFERENCIA_DEMO
    img = Image.new("RGB", (L, A), (74, 53, 32))
    d = ImageDraw.Draw(img)
    # papel pautado
    d.rounded_rectangle([70, 24, 786, 436], 12, fill=(247, 240, 220))
    for y in range(70, 430, 31):
        d.line([120, y, 770, y], fill=(228, 215, 184))
    # espiral
    for y in range(48, 430, 58):
        d.rounded_rectangle([88, y, 122, y + 14], 7, outline=(138, 143, 148), width=4)
    d.line([128, 24, 128, 436], fill=(201, 185, 138), width=3)
    d.text((150, 42), "Agro & Campo", font=fonte(34, True), fill=(61, 44, 20))
    d.text((150, 84), "O caderno de campo da fazenda, sem sair da porteira.",
           font=fonte(16), fill=(107, 83, 32))
    if etapa >= 1:
        d.text((150, 116),
               f"{f.nome} · {len(f.talhoes)} talhões · {f.area_total_ha:.1f} ha",
               font=fonte(16), fill=(61, 44, 20))
    y = 150
    for i, t in enumerate(f.talhoes):
        if etapa < 2 + i:
            break
        d.rounded_rectangle([150, y, 762, y + 62], 6, fill=(255, 252, 240),
                            outline=(201, 185, 138))
        d.rectangle([150, y, 158, y + 62], fill=(93, 138, 60))
        d.text((172, y + 8), f"{t.nome} — {t.cultura} · {t.area_ha:.1f} ha",
               font=fonte(17, True), fill=(61, 44, 20))
        pct = t.progresso(ref)
        d.rounded_rectangle([172, y + 38, 560, y + 50], 6, fill=(217, 198, 154))
        d.rounded_rectangle([172, y + 38, 172 + int(388 * pct), y + 50], 6,
                            fill=(93, 138, 60))
        d.text((575, y + 34), f"colheita em {t.dias_para_colheita(ref)} d",
               font=fonte(15), fill=(122, 59, 30))
        y += 74
    if etapa >= 5:
        d.text((150, y + 2),
               f"Chuva registrada: {f.chuva_acumulada():.1f} mm · "
               f"{f.dias_sem_chuva(ref)} dias sem chuva · alerta de seca!",
               font=fonte(16, True), fill=(122, 59, 30))
    return img


def main():
    assets = RAIZ / "assets"
    assets.mkdir(exist_ok=True)
    quadro(5).save(assets / "print.png")
    quadros = [quadro(e) for e in range(6)]
    # segura o quadro final um pouco mais
    quadros += [quadro(5)] * 4
    quadros[0].save(assets / "demo.gif", save_all=True,
                    append_images=quadros[1:], duration=1500, loop=0)
    print("assets/print.png e assets/demo.gif gerados (820×460)")


if __name__ == "__main__":
    main()
