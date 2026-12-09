"""Gera dados 100% fictícios para exercitar a triagem de exames.

Produz dois arquivos coerentes entre si (a chave é o número da solicitação):

* ``data/exames_aghu_mock.csv``: simulação do AGHU (o que foi solicitado);
* ``frontend/public/modelo_planilha_forms.csv``: planilha do Forms (o que o
  paciente preencheu), com duplicidades, divergências e erros de propósito.

As linhas originais (solicitação < 900000) são preservadas; as geradas usam
solicitações a partir de 900001 e são recriadas a cada execução. A semente é
fixa, então a saída é reproduzível.

Uso: ``python scripts/gerar_dados_teste.py``
"""

from __future__ import annotations

import csv
import io
import random
import unicodedata
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Dict, List, Tuple

RAIZ = Path(__file__).resolve().parent.parent
ARQ_AGHU = RAIZ / "data" / "exames_aghu_mock.csv"
ARQ_FORMS = RAIZ / "frontend" / "public" / "modelo_planilha_forms.csv"

SEMENTE = 20261209
HOJE = date(2026, 12, 9)
PRIMEIRA_SOLICITACAO = 900001
LIMITE_ORIGINAIS = 900000
PRONTUARIO_INICIAL = 2000001
TOTAL_SOLICITACOES = 300

CAB_AGHU = [
    "prontuario", "nome", "telefone", "cidade", "estado", "codigo_solicitacao",
    "data_solicitao", "unidade_solicitante", "codigo_exame", "nome_exame",
    "id_funcionario", "nome_funcionario",
]
CAB_FORMS = [
    "Carimbo de data/hora", "Exame desejado",
    "Data do retorno com o profissional que solicitou", "Nome do paciente",
    "Número do prontuário", "Idade", "Município", "Número da solicitação",
    "Telefone/WhatsApp",
]

# codigo -> [(nome no AGHU, como o paciente escreve no Forms)]
EXAMES: Dict[str, List[Tuple[str, str]]] = {
    "USAX": [
        ("ULTRASSONOGRAFIA DE ABDOME TOTAL", "Ultrassonografia de abdome total"),
        ("ULTRASSONOGRAFIA DE VIAS URINARIAS", "USG vias urinárias"),
        ("ULTRASSONOGRAFIA DE TIREOIDE COM DOPPLER", "Ultrassom de tireoide"),
        ("ULTRASSONOGRAFIA OBSTETRICA COM DOPPLER", "Ultrassom obstétrico"),
    ],
    "ESPIRO": [
        ("ESPIROMETRIA SIMPLES", "Espirometria"),
        ("ESPIROMETRIA COMPLETA COM PROVA BRONCODILATADORA", "Espirometria com broncodilatador"),
    ],
    "INR": [("TEMPO DE PROTROMBINA (INR)", "INR")],
    "RXMM1": [("MAMOGRAFIA BILATERAL DIGITAL", "Mamografia")],
    "COLONO": [("COLONOSCOPIA COM BIOPSIA, SE NECESSARIO", "Colonoscopia")],
    "HEMO": [("HEMOGRAMA COMPLETO", "Hemograma completo")],
    "RMCRAN": [("RESSONANCIA MAGNETICA DE CRANIO COM CONTRASTE", "Ressonância de crânio")],
    "OFTALM": [("MAPEAMENTO DE RETINA BILATERAL", "Mapeamento de retina")],
    "TCABD": [("TOMOGRAFIA COMPUTADORIZADA DE ABDOME E PELVE", "Tomografia de abdome")],
    "CMDIP": [("CINTILOGRAFIA MIOCARDICA (ESTRESSE FARMACOLOGICO, DIPIRIDAMOL)", "Cintilografia miocárdica")],
    "ECOTT": [("ECOCARDIOGRAMA TRANSTORACICO, MODO M E BIDIMENSIONAL", "Ecocardiograma")],
    "RXDOS": [("DENSITOMETRIA OSSEA DUPLA ENERGIA", "Densitometria óssea")],
    "BERA": [("POTENCIAL EVOCADO AUDITIVO DE TRONCO ENCEFALICO (BERA)", "BERA")],
}

# unidade solicitante -> peso de sorteio
UNIDADES: Dict[str, int] = {
    "CLINICA MEDICA": 26, "ONCOLOGIA CLINICA": 14, "TRANSPLANTE RENAL": 8,
    "NEFROLOGIA / HEMODIALISE": 10, "OBSTETRICIA / PRE-NATAL": 7, "PEDIATRIA": 7,
    "CARDIOLOGIA": 6, "GASTROENTEROLOGIA": 5, "NEUROLOGIA": 4, "OFTALMOLOGIA": 3,
    "PNEUMOLOGIA": 4, "GINECOLOGIA": 4, "GERIATRIA": 4,
}
# afinidade unidade -> exames mais prováveis (o resto é sorteio geral)
AFINIDADE: Dict[str, List[str]] = {
    "ONCOLOGIA CLINICA": ["RXMM1", "TCABD", "COLONO", "HEMO"],
    "TRANSPLANTE RENAL": ["CMDIP", "USAX", "HEMO", "INR"],
    "NEFROLOGIA / HEMODIALISE": ["USAX", "INR", "HEMO"],
    "OBSTETRICIA / PRE-NATAL": ["USAX", "HEMO"],
    "PEDIATRIA": ["USAX", "BERA", "HEMO"],
    "CARDIOLOGIA": ["ECOTT", "CMDIP", "INR"],
    "GASTROENTEROLOGIA": ["COLONO", "HEMO", "USAX"],
    "NEUROLOGIA": ["RMCRAN", "BERA"],
    "OFTALMOLOGIA": ["OFTALM"],
    "PNEUMOLOGIA": ["ESPIRO", "TCABD"],
    "GINECOLOGIA": ["RXMM1", "USAX"],
    "GERIATRIA": ["RXDOS", "HEMO", "ECOTT"],
}

# (município no AGHU, UF, município como o paciente digita, DDD)
MUNICIPIOS: List[Tuple[str, str, str, str, int]] = [
    ("RECIFE", "PE", "Recife", "81", 30),
    ("OLINDA", "PE", "Olinda", "81", 6), ("PAULISTA", "PE", "Paulista", "81", 5),
    ("JABOATAO DOS GUARARAPES", "PE", "Jaboatão dos Guararapes", "81", 6),
    ("CAMARAGIBE", "PE", "Camaragibe", "81", 4),
    ("CABO DE SANTO AGOSTINHO", "PE", "Cabo de Santo Agostinho", "81", 3),
    ("IGARASSU", "PE", "Igarassu", "81", 2), ("ABREU E LIMA", "PE", "Abreu e Lima", "81", 2),
    ("CARUARU", "PE", "Caruaru", "81", 6), ("GRAVATA", "PE", "Gravatá", "81", 3),
    ("VITORIA DE SANTO ANTAO", "PE", "Vitória de Santo Antão", "81", 3),
    ("GARANHUNS", "PE", "Garanhuns", "87", 4), ("PETROLINA", "PE", "Petrolina", "87", 5),
    ("SERRA TALHADA", "PE", "Serra Talhada", "87", 3), ("ARCOVERDE", "PE", "Arcoverde", "87", 3),
    ("SALGUEIRO", "PE", "Salgueiro", "87", 2),
    ("JOAO PESSOA", "PB", "João Pessoa", "83", 2), ("MACEIO", "AL", "Maceió", "82", 1),
]

MEDICOS: List[Tuple[int, str]] = [
    (10421, "DR. CARLOS EDUARDO MENDES"), (10512, "DRA. FERNANDA ALBUQUERQUE"),
    (10890, "DR. ROBERTO VASCONCELOS"), (11204, "DRA. PATRICIA CAVALCANTI"),
    (11560, "DR. MARCOS ANTONIO LIRA"), (11902, "DRA. JULIANA FREITAS"),
    (12110, "DR. ANDRE LUIZ BARROS"), (12780, "DRA. BEATRIZ MONTEIRO"),
    (13015, "DRA. LARISSA TAVARES"), (13880, "DR. GUSTAVO HENRIQUE DIAS"),
]

# pares que o seed marca como incompatíveis (mesmo paciente, mesmo período)
PARES_CONFLITO = [("COLONO", "HEMO"), ("COLONO", "INR"), ("RMCRAN", "OFTALM")]


def _sem_acento(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c))


def _escolher(rng: random.Random, pesos: Dict[str, int]) -> str:
    return rng.choices(list(pesos), weights=list(pesos.values()), k=1)[0]


def _telefone(rng: random.Random, ddd: str) -> str:
    return f"({ddd}) 9{rng.randint(1000, 9999)}-{rng.randint(1000, 9999)}"


def _idade(rng: random.Random, unidade: str) -> int:
    if unidade == "PEDIATRIA":
        return rng.randint(0, 14)
    if unidade == "GERIATRIA":
        return rng.randint(66, 92)
    if unidade == "OBSTETRICIA / PRE-NATAL":
        return rng.randint(16, 42)
    return rng.choice([rng.randint(18, 64)] * 3 + [rng.randint(65, 90)])


def _ler_originais(caminho: Path, indice_solicitacao: int) -> Tuple[List[str], List[str]]:
    """Devolve (cabeçalho bruto, linhas brutas com solicitação < 900000)."""
    texto = caminho.read_text(encoding="utf-8-sig")
    linhas = texto.splitlines()
    mantidas: List[str] = []
    for linha in linhas[1:]:
        if not linha.strip():
            continue
        campos = next(csv.reader([linha]))
        digitos = "".join(c for c in campos[indice_solicitacao] if c.isdigit())
        if digitos and int(digitos) >= LIMITE_ORIGINAIS and int(digitos) != 899999:
            continue
        mantidas.append(linha)
    return linhas[:1], mantidas


def _linha_csv(campos: List[str], quote_all: bool) -> str:
    buffer = io.StringIO()
    csv.writer(buffer, quoting=csv.QUOTE_ALL if quote_all else csv.QUOTE_MINIMAL, lineterminator="").writerow(campos)
    return buffer.getvalue()


def gerar() -> Tuple[List[List[str]], List[Tuple[datetime, List[str]]], Dict[str, int]]:
    rng = random.Random(SEMENTE)
    aghu: List[List[str]] = []
    forms: List[Tuple[datetime, List[str]]] = []
    resumo: Dict[str, int] = {}

    def conta(chave: str) -> None:
        resumo[chave] = resumo.get(chave, 0) + 1

    proxima = PRIMEIRA_SOLICITACAO
    proximo_prontuario = PRONTUARIO_INICIAL
    pacientes: List[dict] = []

    def novo_paciente() -> dict:
        nonlocal proximo_prontuario
        mun = rng.choices(MUNICIPIOS, weights=[m[4] for m in MUNICIPIOS], k=1)[0]
        unidade = _escolher(rng, UNIDADES)
        paciente = {
            "prontuario": str(proximo_prontuario),
            "nome": f"PACIENTE TESTE {proximo_prontuario - PRONTUARIO_INICIAL + 1:04d}",
            "mun": mun, "telefone": _telefone(rng, mun[3]),
            "unidade": unidade, "idade": _idade(rng, unidade),
            "medico": rng.choice(MEDICOS),
        }
        proximo_prontuario += 1
        pacientes.append(paciente)
        return paciente

    def registrar_aghu(p: dict, codigo: str, indice_nome: int, solicitacao: int, quando: datetime, unidade: str) -> None:
        nome_aghu = EXAMES[codigo][indice_nome][0]
        aghu.append([
            p["prontuario"], p["nome"], p["telefone"], p["mun"][0], p["mun"][1], str(solicitacao),
            quando.strftime("%Y-%m-%d %H:%M:%S"), unidade, codigo, nome_aghu,
            str(p["medico"][0]), p["medico"][1],
        ])

    def retorno() -> str:
        sorteio = rng.random()
        if sorteio < 0.30:
            dias = rng.randint(0, 10)       # entra no bônus de retorno próximo
        elif sorteio < 0.72:
            dias = rng.randint(11, 70)
        elif sorteio < 0.80:
            dias = -rng.randint(1, 15)      # retorno já passado
        else:
            return ""                        # sem retorno informado
        return (HOJE + timedelta(days=dias)).strftime("%d/%m/%Y")

    def linha_forms(p: dict, codigo: str, indice_nome: int, solicitacao: str, carimbo: datetime,
                    exame_texto: str = "", prontuario: str = "", idade: str = "", telefone: str = "") -> List[str]:
        return [
            carimbo.strftime("%d/%m/%Y %H:%M:%S"),
            exame_texto or EXAMES[codigo][indice_nome][1],
            retorno(), p["nome"].title(),
            prontuario if prontuario != "" else p["prontuario"],
            idade if idade != "" else str(p["idade"]),
            p["mun"][2], solicitacao,
            telefone if telefone != "" else p["telefone"],
        ]

    def carimbo_aleatorio() -> datetime:
        return datetime.combine(HOJE - timedelta(days=rng.randint(0, 13)), datetime.min.time()) + timedelta(
            hours=rng.randint(7, 17), minutes=rng.randint(0, 59), seconds=rng.randint(0, 59)
        )

    def data_aghu(carimbo: datetime) -> datetime:
        return carimbo - timedelta(days=rng.randint(1, 20), hours=rng.randint(0, 5))

    todos_codigos = list(EXAMES)
    gerados = 0
    while gerados < TOTAL_SOLICITACOES:
        sorteio = rng.random()
        p = novo_paciente()
        carimbo = carimbo_aleatorio()

        if sorteio < 0.07:                                   # conflito: dois exames do mesmo paciente
            a, b = rng.choice(PARES_CONFLITO)
            for codigo in (a, b):
                sol = proxima; proxima += 1; gerados += 1
                registrar_aghu(p, codigo, 0, sol, data_aghu(carimbo), p["unidade"])
                forms.append((carimbo, linha_forms(p, codigo, 0, str(sol), carimbo)))
            conta("conflito (2 exames do mesmo paciente)")
            continue

        codigo = rng.choice(AFINIDADE.get(p["unidade"], todos_codigos) if rng.random() < 0.75 else todos_codigos)
        indice = rng.randrange(len(EXAMES[codigo]))
        sol = proxima; proxima += 1; gerados += 1
        registrar_aghu(p, codigo, indice, sol, data_aghu(carimbo), p["unidade"])

        if sorteio < 0.12:                                   # várias unidades numa só solicitação
            outro = rng.choice([c for c in todos_codigos if c != codigo])
            registrar_aghu(p, outro, 0, sol, data_aghu(carimbo), p["unidade"])
            forms.append((carimbo, linha_forms(p, codigo, indice, str(sol), carimbo)))
            conta("solicitação com 2 exames")
        elif sorteio < 0.20:                                 # envio repetido
            for _ in range(rng.randint(1, 2)):
                repetido = carimbo + timedelta(hours=rng.randint(1, 30))
                forms.append((repetido, linha_forms(p, codigo, indice, str(sol), repetido)))
            forms.append((carimbo, linha_forms(p, codigo, indice, str(sol), carimbo)))
            conta("envio repetido")
        elif sorteio < 0.24:                                 # mesmo exame, outra solicitação
            sol2 = proxima; proxima += 1; gerados += 1
            registrar_aghu(p, codigo, indice, sol2, data_aghu(carimbo), p["unidade"])
            forms.append((carimbo, linha_forms(p, codigo, indice, str(sol), carimbo)))
            forms.append((carimbo + timedelta(hours=3), linha_forms(p, codigo, indice, str(sol2), carimbo + timedelta(hours=3))))
            conta("mesmo exame em duas solicitações")
        elif sorteio < 0.30:                                 # exame errado no Forms
            errado = rng.choice([c for c in todos_codigos if c != codigo])
            forms.append((carimbo, linha_forms(p, codigo, indice, str(sol), carimbo, exame_texto=EXAMES[errado][0][1])))
            conta("divergência de exame")
        elif sorteio < 0.34:                                 # número de solicitação inexistente
            forms.append((carimbo, linha_forms(p, codigo, indice, str(rng.randint(990000, 999000)), carimbo)))
            conta("solicitação inexistente")
        elif sorteio < 0.37:                                 # prontuário digitado errado
            forms.append((carimbo, linha_forms(p, codigo, indice, str(sol), carimbo, prontuario=str(int(p["prontuario"]) + 7))))
            conta("prontuário divergente")
        elif sorteio < 0.40:                                 # número da solicitação em branco
            forms.append((carimbo, linha_forms(p, codigo, indice, "", carimbo)))
            conta("sem número de solicitação")
        elif sorteio < 0.44:                                 # dados de contato/idade ruins
            ruim = rng.choice(["idade", "telefone", "prontuario"])
            if ruim == "idade":
                forms.append((carimbo, linha_forms(p, codigo, indice, str(sol), carimbo, idade="150")))
            elif ruim == "telefone":
                forms.append((carimbo, linha_forms(p, codigo, indice, str(sol), carimbo, telefone="sem telefone")))
            else:
                forms.append((carimbo, linha_forms(p, codigo, indice, str(sol), carimbo, prontuario="  ")))
            conta(f"dado ruim ({ruim})")
        elif sorteio < 0.50:                                 # no AGHU, sem resposta no Forms
            conta("só no AGHU (paciente não preencheu o Forms)")
        else:
            forms.append((carimbo, linha_forms(p, codigo, indice, str(sol), carimbo)))
            conta("caso normal")

    return aghu, forms, resumo


def main() -> None:
    aghu, forms, resumo = gerar()

    cab, originais = _ler_originais(ARQ_AGHU, CAB_AGHU.index("codigo_solicitacao"))
    saida = cab + originais + [_linha_csv(l, True) for l in sorted(aghu, key=lambda r: int(r[5]))]
    ARQ_AGHU.write_text("\n".join(saida) + "\n", encoding="utf-8")

    cab_f, originais_f = _ler_originais(ARQ_FORMS, CAB_FORMS.index("Número da solicitação"))
    forms.sort(key=lambda t: t[0])
    saida_f = cab_f + originais_f + [_linha_csv(l, False) for _, l in forms]
    ARQ_FORMS.write_text("\n".join(saida_f) + "\n", encoding="utf-8")

    print(f"AGHU simulado: {len(originais)} originais + {len(aghu)} geradas -> {ARQ_AGHU.relative_to(RAIZ)}")
    print(f"Planilha Forms: {len(originais_f)} originais + {len(forms)} geradas -> {ARQ_FORMS.relative_to(RAIZ)}")
    for chave, total in sorted(resumo.items(), key=lambda kv: -kv[1]):
        print(f"  {total:4d}  {chave}")


if __name__ == "__main__":
    main()
