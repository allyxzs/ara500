![Demonstração do ARA 500 Agro & Campo](assets/demo.gif)

# ARA 500 · Agro & Campo

<img src="assets/logo.svg" alt="Logo do ARA 500: caderno de campo com broto" width="96" align="right">

> **O caderno de campo da fazenda, sem sair da porteira.**

Gestão da fazenda, safras, clima e insumos num agente de domínio da família
ARA 5xx — 100% local e privado, rodando na sua máquina em
`127.0.0.1:5000`, sem mandar dado nenhum para a nuvem. Python só com a
biblioteca padrão, sem dependências.

![Caderno de campo do ARA 500](assets/print.png)

![Gráfico de chuva registrada e custo por hectare](assets/grafico.svg)

## O que ele faz

- **Talhões e safras** — nome, cultura, área (ha), plantio e colheita
  prevista; o caderno mostra o ciclo decorrido, os dias que faltam para a
  colheita e uma meta opcional de custo por hectare.
- **Insumos e custos** — cada compra/aplicação anotada por talhão
  (item, quantidade, unidade, custo total), com custo do talhão e
  custo por hectare calculados.
- **Clima registrado** — chuva (mm) do seu pluviômetro e temperaturas
  mínima/máxima que **você** registra ou importa. Nada de previsão
  externa fingida: o agente só sabe o que foi anotado no caderno.
- **Alertas por regra simples** — seca (dias sem chuva registrada),
  colheita perto ou vencida, custo acima da meta e calor registrado,
  com limites ajustáveis no código.
- **Relatório** — resumo em texto da fazenda inteira, pronto para
  conferir no terminal ou colar onde quiser.
- **Seus dados em JSON** — salve e carregue a fazenda num arquivo seu
  (`exemplo/fazenda.json` mostra o formato).

## Exemplo real (demo determinística)

`./bin/ara500 demo` usa a Fazenda Boa Esperança fictícia, com data de
referência fixa (2026-12-15), e imprime sempre o mesmo resultado:

```text
Caderno de campo — Fazenda Boa Esperança (exemplo)
Data de referência: 2026-12-15

Talhões: 3 · Área total: 71.7 ha · Custo de insumos: R$ 142.980,00

- Talhão do Rio · Soja · 42.0 ha · plantio 2026-10-20 · colheita prevista 2027-02-18 (65 dia(s)) · ciclo 46% · custo R$ 85.680,00 (R$ 2.040,00/ha)
- Talhão da Estrada · Milho safrinha · 28.5 ha · plantio 2026-10-28 · colheita prevista 2027-03-05 (80 dia(s)) · ciclo 38% · custo R$ 51.300,00 (R$ 1.800,00/ha)
- Horta da Sede · Hortaliças · 1.2 ha · plantio 2026-11-10 · colheita prevista 2026-12-20 (5 dia(s)) · ciclo 88% · custo R$ 6.000,00 (R$ 5.000,00/ha)

Chuva registrada (pluviômetro da fazenda):
- 2026-10: 30.5 mm
- 2026-11: 64.5 mm
- 2026-12: 0.0 mm
- Total registrado: 95.0 mm · 18 dia(s) desde a última chuva

Alertas por regra:
! Seca: 18 dias sem chuva registrada (limite de atenção: 10).
! Colheita perto: Horta da Sede (Hortaliças) em 5 dia(s), prevista para 2026-12-20.
! Calor: máxima de 35.0 °C registrada em 2026-12-02 (atenção a partir de 35 °C).
```

## Como rodar

Requer Python 3.10+ (só biblioteca padrão).

```sh
./bin/ara500 demo                    # relatório da fazenda de exemplo
./bin/ara500 serve                   # caderno em http://127.0.0.1:5000/
./bin/ara500 relatorio exemplo/fazenda.json
./bin/ara500 grafico                 # regenera assets/grafico.svg
make test                            # testes
make check                           # testes + demo + gráfico byte a byte
```

Passo a passo da sua fazenda:

1. Copie `exemplo/fazenda.json` e edite talhões, insumos e clima com os
   seus dados (datas em `AAAA-MM-DD`).
2. Rode `./bin/ara500 relatorio minha-fazenda.json` para o resumo.
3. Para anotar pelo navegador, suba `./bin/ara500 serve` e registre o
   clima do dia no formulário do caderno.

## Web e API

O servidor escuta só em `127.0.0.1:5000` (porta configurável:
`./bin/ara500 serve 5001`). A página é um caderno de campo com espiral e
papel pautado: fichas de talhão com o sulco do ciclo, chuva registrada,
alertas e formulário de registro de clima.

| Rota | Método | O que faz |
| --- | --- | --- |
| `/` | GET | caderno de campo (HTML) |
| `/api/resumo` | GET | resumo completo em JSON |
| `/api/talhoes` | POST | adiciona talhão (`nome`, `cultura`, `area_ha`, `plantio`, `colheita_prevista`, `meta_custo_ha` opcional) |
| `/api/insumos` | POST | registra insumo (`data`, `talhao`, `item`, `quantidade`, `unidade`, `custo_total`) |
| `/api/clima` | POST | registra clima do dia (`data`, `chuva_mm`, `temp_min`, `temp_max`) |

Respostas JSON com `200` em caso de sucesso, `400` para dado inválido,
`404` para caminho desconhecido e `405` para método não permitido.

## Testes

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Cobrem contas de área/custo/chuva, ciclo e alertas, validações,
persistência JSON, o exemplo do repositório, o gráfico byte a byte e o
servidor HTTP (página, resumo, POST e erros 400/404/405) em porta efêmera.

## Estrutura

```text
bin/ara500              lançador
src/agro/core.py        talhões, insumos, clima, alertas, persistência
src/agro/report.py      relatório em texto
src/agro/grafico.py     gráfico SVG determinístico
src/agro/web.py         página do caderno de campo
src/agro/server.py      servidor local e API JSON
src/agro/cli.py         comandos demo/serve/relatorio/grafico
exemplo/fazenda.json    fazenda fictícia da demo
tests/test_agro.py      testes
tools/make_assets.py    gera print.png e demo.gif (PIL)
assets/                 logo, demo.gif, print e gráfico
```

## Ressalvas honestas

- **Sem previsão do tempo**: o clima é apenas o que você registra ou
  importa; alertas são regras simples sobre esses registros, não
  recomendação agronômica.
- **Sem contas de venda/lucro** nesta versão: o foco é custo de insumos,
  ciclo da safra e clima registrado.
- Os dados vivem no arquivo JSON que você salvar; o servidor mantém o
  estado em memória enquanto roda e não grava sozinho.
- A fazenda de exemplo é fictícia; valores servem para demonstrar as
  contas, não como referência de mercado.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
