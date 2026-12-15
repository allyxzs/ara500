"""Núcleo do ARA 500 Agro & Campo: talhões, insumos, clima registrado e alertas.

Tudo local e determinístico: nenhuma previsão externa é buscada. O clima é
apenas o que o usuário registra (pluviômetro, termômetro) ou importa.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import date, timedelta
from pathlib import Path


def _data(valor):
    if isinstance(valor, date):
        return valor
    return date.fromisoformat(str(valor))


@dataclass
class Talhao:
    nome: str
    cultura: str
    area_ha: float
    plantio: date
    colheita_prevista: date
    meta_custo_ha: float = 0.0  # R$/ha; 0 = sem meta

    def __post_init__(self):
        self.plantio = _data(self.plantio)
        self.colheita_prevista = _data(self.colheita_prevista)
        if not self.nome.strip() or not self.cultura.strip():
            raise ValueError("talhão precisa de nome e cultura")
        if self.area_ha <= 0:
            raise ValueError("área do talhão deve ser positiva")
        if self.colheita_prevista <= self.plantio:
            raise ValueError("colheita prevista deve ser depois do plantio")

    @property
    def ciclo_dias(self):
        return (self.colheita_prevista - self.plantio).days

    def dias_de_campo(self, referencia):
        return (referencia - self.plantio).days

    def dias_para_colheita(self, referencia):
        return (self.colheita_prevista - referencia).days

    def progresso(self, referencia):
        """Fração do ciclo já decorrida, limitada a [0, 1]."""
        fracao = self.dias_de_campo(referencia) / self.ciclo_dias
        return max(0.0, min(1.0, fracao))


@dataclass
class Insumo:
    data: date
    talhao: str
    item: str
    quantidade: float
    unidade: str
    custo_total: float  # R$

    def __post_init__(self):
        self.data = _data(self.data)
        if self.quantidade <= 0:
            raise ValueError("quantidade do insumo deve ser positiva")
        if self.custo_total < 0:
            raise ValueError("custo do insumo não pode ser negativo")

    @property
    def custo_unitario(self):
        return self.custo_total / self.quantidade


@dataclass
class RegistroClima:
    data: date
    chuva_mm: float = 0.0
    temp_min: float | None = None
    temp_max: float | None = None

    def __post_init__(self):
        self.data = _data(self.data)
        if self.chuva_mm < 0:
            raise ValueError("chuva registrada não pode ser negativa")
        if (self.temp_min is not None and self.temp_max is not None
                and self.temp_max < self.temp_min):
            raise ValueError("temperatura máxima menor que a mínima")


@dataclass
class Fazenda:
    nome: str = "Minha fazenda"
    talhoes: list = field(default_factory=list)
    insumos: list = field(default_factory=list)
    clima: list = field(default_factory=list)

    # --- cadastro -------------------------------------------------------
    def adicionar_talhao(self, talhao):
        if any(t.nome == talhao.nome for t in self.talhoes):
            raise ValueError(f"já existe talhão chamado {talhao.nome!r}")
        self.talhoes.append(talhao)
        return talhao

    def talhao(self, nome):
        for t in self.talhoes:
            if t.nome == nome:
                return t
        raise KeyError(f"talhão desconhecido: {nome!r}")

    def registrar_insumo(self, insumo):
        self.talhao(insumo.talhao)  # valida existência
        self.insumos.append(insumo)
        return insumo

    def registrar_clima(self, registro):
        # Um registro por dia: registrar de novo substitui o do dia.
        self.clima = [c for c in self.clima if c.data != registro.data]
        self.clima.append(registro)
        self.clima.sort(key=lambda c: c.data)
        return registro

    # --- contas ---------------------------------------------------------
    @property
    def area_total_ha(self):
        return sum(t.area_ha for t in self.talhoes)

    def custo_talhao(self, nome):
        return sum(i.custo_total for i in self.insumos if i.talhao == nome)

    def custo_por_ha(self, nome):
        return self.custo_talhao(nome) / self.talhao(nome).area_ha

    @property
    def custo_total(self):
        return sum(i.custo_total for i in self.insumos)

    def chuva_acumulada(self, inicio=None, fim=None):
        return sum(c.chuva_mm for c in self.clima
                   if (inicio is None or c.data >= inicio)
                   and (fim is None or c.data <= fim))

    def chuva_por_mes(self):
        meses = {}
        for c in self.clima:
            chave = f"{c.data.year:04d}-{c.data.month:02d}"
            meses[chave] = meses.get(chave, 0.0) + c.chuva_mm
        return dict(sorted(meses.items()))

    def dias_sem_chuva(self, referencia):
        """Dias desde a última chuva registrada (>0 mm) até a referência.

        Retorna None se nunca houve chuva registrada até a referência.
        """
        chuvosos = [c.data for c in self.clima
                    if c.chuva_mm > 0 and c.data <= referencia]
        if not chuvosos:
            return None
        return (referencia - max(chuvosos)).days

    # --- alertas por regra simples --------------------------------------
    def alertas(self, referencia, *, seca_dias=10, colheita_dias=7,
                calor_c=35.0):
        avisos = []
        seca = self.dias_sem_chuva(referencia)
        if seca is not None and seca >= seca_dias:
            avisos.append(
                f"Seca: {seca} dias sem chuva registrada "
                f"(limite de atenção: {seca_dias}).")
        for t in self.talhoes:
            faltam = t.dias_para_colheita(referencia)
            if 0 <= faltam <= colheita_dias:
                avisos.append(
                    f"Colheita perto: {t.nome} ({t.cultura}) em {faltam} "
                    f"dia(s), prevista para {t.colheita_prevista.isoformat()}.")
            elif faltam < 0:
                avisos.append(
                    f"Colheita vencida: {t.nome} ({t.cultura}) estava "
                    f"prevista para {t.colheita_prevista.isoformat()} "
                    f"({-faltam} dia(s) atrás).")
            if t.meta_custo_ha > 0:
                por_ha = self.custo_por_ha(t.nome)
                if por_ha > t.meta_custo_ha:
                    avisos.append(
                        f"Custo acima da meta: {t.nome} está em "
                        f"R$ {por_ha:,.2f}/ha (meta R$ {t.meta_custo_ha:,.2f}/ha)."
                        .replace(",", "X").replace(".", ",").replace("X", "."))
        quentes = [c for c in self.clima
                   if c.temp_max is not None and c.temp_max >= calor_c
                   and referencia - timedelta(days=14) <= c.data <= referencia]
        for c in quentes:
            avisos.append(
                f"Calor: máxima de {c.temp_max:.1f} °C registrada em "
                f"{c.data.isoformat()} (atenção a partir de {calor_c:.0f} °C).")
        return avisos

    # --- persistência ----------------------------------------------------
    def para_dict(self):
        def conv(obj):
            d = asdict(obj)
            for k, v in d.items():
                if isinstance(v, date):
                    d[k] = v.isoformat()
            return d
        return {
            "nome": self.nome,
            "talhoes": [conv(t) for t in self.talhoes],
            "insumos": [conv(i) for i in self.insumos],
            "clima": [conv(c) for c in self.clima],
        }

    @classmethod
    def de_dict(cls, dados):
        fazenda = cls(nome=dados.get("nome", "Minha fazenda"))
        for t in dados.get("talhoes", []):
            fazenda.adicionar_talhao(Talhao(**t))
        for i in dados.get("insumos", []):
            fazenda.registrar_insumo(Insumo(**i))
        for c in dados.get("clima", []):
            fazenda.registrar_clima(RegistroClima(**c))
        return fazenda

    def salvar(self, caminho):
        Path(caminho).write_text(
            json.dumps(self.para_dict(), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")

    @classmethod
    def carregar(cls, caminho):
        return cls.de_dict(json.loads(Path(caminho).read_text(encoding="utf-8")))


def fazenda_exemplo():
    """Fazenda fictícia da demo — datas fixas, resultado determinístico."""
    f = Fazenda(nome="Fazenda Boa Esperança (exemplo)")
    f.adicionar_talhao(Talhao("Talhão do Rio", "Soja", 42.0,
                              "2026-10-20", "2027-02-18", meta_custo_ha=3800))
    f.adicionar_talhao(Talhao("Talhão da Estrada", "Milho safrinha", 28.5,
                              "2026-10-28", "2027-03-05", meta_custo_ha=3200))
    f.adicionar_talhao(Talhao("Horta da Sede", "Hortaliças", 1.2,
                              "2026-11-10", "2026-12-20", meta_custo_ha=9000))
    for insumo in [
        Insumo("2026-10-18", "Talhão do Rio", "Semente de soja RR", 42, "saca", 31500),
        Insumo("2026-10-19", "Talhão do Rio", "Adubo 04-14-08", 12.6, "t", 44100),
        Insumo("2026-11-05", "Talhão do Rio", "Herbicida pós-emergente", 84, "L", 10080),
        Insumo("2026-10-26", "Talhão da Estrada", "Semente de milho híbrido", 28.5, "saca", 25650),
        Insumo("2026-10-27", "Talhão da Estrada", "Adubo 20-05-20", 8.55, "t", 25650),
        Insumo("2026-11-08", "Horta da Sede", "Mudas de alface e tomate", 6000, "muda", 4200),
        Insumo("2026-11-12", "Horta da Sede", "Esterco curtido", 3, "t", 1800),
    ]:
        f.registrar_insumo(insumo)
    for registro in [
        RegistroClima("2026-10-21", 18.0, 19, 31),
        RegistroClima("2026-10-29", 12.5, 18, 30),
        RegistroClima("2026-11-03", 25.0, 20, 29),
        RegistroClima("2026-11-11", 8.0, 21, 33),
        RegistroClima("2026-11-19", 0.0, 22, 36),
        RegistroClima("2026-11-27", 31.5, 19, 28),
        RegistroClima("2026-12-02", 0.0, 23, 35),
    ]:
        f.registrar_clima(registro)
    return f


DATA_REFERENCIA_DEMO = date(2026, 12, 15)
