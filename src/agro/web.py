"""Página do caderno de campo: almanaque rural com espiral e papel pautado."""
from __future__ import annotations

import html

from .report import brl


def _esc(valor):
    return html.escape(str(valor), quote=True)


def pagina(fazenda, referencia):
    fichas = []
    for t in fazenda.talhoes:
        pct = round(t.progresso(referencia) * 100)
        fichas.append(f"""
        <article class="ficha">
          <h3>{_esc(t.nome)} <span class="carimbo">{_esc(t.cultura)}</span></h3>
          <p>{t.area_ha:.1f} ha · plantio {t.plantio.isoformat()} ·
             colheita prevista {t.colheita_prevista.isoformat()}
             ({t.dias_para_colheita(referencia)} dia(s))</p>
          <div class="sulco" role="img" aria-label="ciclo {pct}% decorrido">
            <div class="broto" style="width:{pct}%"></div>
          </div>
          <p class="conta">Insumos: {brl(fazenda.custo_talhao(t.nome))}
             ({brl(fazenda.custo_por_ha(t.nome))}/ha)</p>
        </article>""")
    meses = "".join(
        f"<li>{_esc(mes)} — {mm:.1f} mm</li>"
        for mes, mm in fazenda.chuva_por_mes().items())
    avisos = fazenda.alertas(referencia)
    lista_alertas = "".join(f"<li>{_esc(a)}</li>" for a in avisos) \
        or "<li>Nenhum alerta na data de referência.</li>"
    seca = fazenda.dias_sem_chuva(referencia)
    seca_txt = (f"{seca} dia(s) desde a última chuva registrada"
                if seca is not None else "sem chuva registrada ainda")
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 500 · Agro &amp; Campo — caderno de campo</title>
<style>
  body {{ margin:0; background:#4a3520; font-family:Georgia,'Times New Roman',serif;
         color:#3d2c14; }}
  .caderno {{ max-width:880px; margin:28px auto; position:relative;
    background:repeating-linear-gradient(#f7f0dc,#f7f0dc 30px,#e4d7b8 31px);
    border-radius:6px 14px 14px 6px; padding:34px 44px 40px 84px;
    box-shadow:0 18px 50px rgba(0,0,0,.55); }}
  .espiral {{ position:absolute; left:18px; top:0; bottom:0; width:34px;
    background:repeating-linear-gradient(transparent 0 26px,#8a8f94 26px 32px,
      transparent 32px 58px); border-right:3px solid #c9b98a; }}
  h1 {{ margin:0; font-size:34px; letter-spacing:.5px; }}
  .slogan {{ font-style:italic; color:#6b5320; margin:6px 0 4px; }}
  .data {{ color:#6b5320; font-size:14px; }}
  h2 {{ border-bottom:2px solid #a98d4f; padding-bottom:4px; margin-top:30px;
        font-size:21px; }}
  .ficha {{ background:rgba(255,252,240,.75); border:1px solid #c9b98a;
    border-left:6px solid #5d8a3c; border-radius:4px; padding:12px 16px;
    margin:12px 0; }}
  .ficha h3 {{ margin:0 0 4px; font-size:18px; }}
  .carimbo {{ display:inline-block; transform:rotate(-3deg); color:#7a3b1e;
    border:2px solid #7a3b1e; border-radius:4px; padding:0 7px; font-size:13px;
    text-transform:uppercase; letter-spacing:1px; margin-left:8px; }}
  .sulco {{ height:12px; background:#d9c69a; border-radius:6px; overflow:hidden;
    box-shadow:inset 0 2px 3px rgba(61,44,20,.4); }}
  .broto {{ height:100%; background:repeating-linear-gradient(90deg,
    #5d8a3c 0 10px,#6fa04a 10px 20px); }}
  .conta {{ margin:6px 0 0; font-variant-numeric:tabular-nums; }}
  ul {{ line-height:1.55; }}
  .alertas li {{ color:#7a3b1e; }}
  form {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr));
    gap:10px; background:rgba(255,252,240,.75); border:1px dashed #a98d4f;
    padding:14px; border-radius:4px; }}
  label {{ font-size:13px; display:block; }}
  input,select {{ width:100%; box-sizing:border-box; padding:7px; margin-top:3px;
    font:inherit; background:#fffdf4; border:1px solid #a98d4f; border-radius:3px; }}
  button {{ font:inherit; background:#5d8a3c; color:#fff; border:0; padding:9px 14px;
    border-radius:4px; cursor:pointer; align-self:end; }}
  button:focus-visible, input:focus-visible, select:focus-visible {{
    outline:3px solid #2c4a63; outline-offset:2px; }}
  footer {{ margin-top:34px; font-size:13px; color:#6b5320; font-style:italic; }}
</style>
</head>
<body>
<main class="caderno">
  <div class="espiral" aria-hidden="true"></div>
  <h1>Agro &amp; Campo</h1>
  <p class="slogan">O caderno de campo da fazenda, sem sair da porteira.</p>
  <p class="data">{_esc(fazenda.nome)} · referência {referencia.isoformat()} ·
     {len(fazenda.talhoes)} talhão(ões) · {fazenda.area_total_ha:.1f} ha ·
     insumos {brl(fazenda.custo_total)}</p>

  <h2>Talhões e safras</h2>
  {''.join(fichas) or '<p>Nenhum talhão anotado ainda.</p>'}

  <h2>Chuva registrada no pluviômetro</h2>
  <ul>{meses or '<li>nenhum registro</li>'}</ul>
  <p>Total: {fazenda.chuva_acumulada():.1f} mm · {_esc(seca_txt)}.
     Clima aqui é só o que você registra — nenhuma previsão externa é buscada.</p>

  <h2>Alertas por regra</h2>
  <ul class="alertas">{lista_alertas}</ul>

  <h2>Anotar no caderno</h2>
  <form id="form-clima">
    <label>Data do registro <input name="data" type="date" required></label>
    <label>Chuva (mm) <input name="chuva_mm" type="number" step="0.1" min="0" value="0"></label>
    <label>Mínima (°C) <input name="temp_min" type="number" step="0.1"></label>
    <label>Máxima (°C) <input name="temp_max" type="number" step="0.1"></label>
    <button type="submit">Registrar clima</button>
  </form>
  <p id="recado" role="status" aria-live="polite"></p>
  <footer>ARA 500 · Agro &amp; Campo — roda só em 127.0.0.1:5000, dados no seu computador.</footer>
</main>
<script>
document.getElementById('form-clima').addEventListener('submit', async (ev) => {{
  ev.preventDefault();
  const dados = Object.fromEntries(new FormData(ev.target).entries());
  for (const k of ['chuva_mm','temp_min','temp_max'])
    dados[k] = dados[k] === '' ? null : Number(dados[k]);
  const r = await fetch('/api/clima', {{method:'POST',
    headers:{{'Content-Type':'application/json'}}, body: JSON.stringify(dados)}});
  document.getElementById('recado').textContent = r.ok
    ? 'Anotado no caderno. Recarregue para ver o resumo.' : 'Não consegui anotar: confira os valores.';
}});
</script>
</body>
</html>
"""
