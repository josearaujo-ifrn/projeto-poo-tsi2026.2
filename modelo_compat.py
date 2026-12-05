"""Compatibilidade para os imports absolutos existentes na pasta modelo/.

O código recebido usa `from eventos import ...` e tem imports circulares usados
somente em anotações (`Setor`/`Ingresso`). Este adaptador permite integrá-lo sem
editar os arquivos do colega. Em uma refatoração futura, prefira imports relativos
(`from .eventos import ...`) e `TYPE_CHECKING` para as referências circulares.
"""
from __future__ import annotations

import importlib
import sys
import types
from pathlib import Path


def preparar_imports_modelo() -> None:
    raiz = Path(__file__).resolve().parent
    candidatos = [raiz / "modelo", Path.cwd() / "modelo"]
    candidatos.extend(Path(item) / "modelo" for item in sys.path if item)
    pasta_modelo = next((item.resolve() for item in candidatos if item.is_dir()), None)
    if pasta_modelo is None:
        raise ImportError(
            "A pasta 'modelo/' não foi encontrada. Coloque este projeto na raiz "
            "do repositório que contém os scripts do colega."
        )
    caminho = str(pasta_modelo)
    if caminho not in sys.path:
        sys.path.insert(0, caminho)

    importlib.import_module("modelo")
    excecoes = importlib.import_module("modelo.excecoes")
    compradores = importlib.import_module("modelo.compradores")
    sys.modules["excecoes"] = excecoes
    sys.modules["compradores"] = compradores

    # As duas referências são usadas apenas como anotações nos módulos recebidos.
    # Tipos provisórios evitam a importação circular durante a definição das classes.
    setores_provisorio = types.ModuleType("setores")
    setores_provisorio.Setor = type("Setor", (), {})
    ingressos_provisorio = types.ModuleType("ingressos")
    ingressos_provisorio.Ingresso = type("Ingresso", (), {})
    sys.modules["setores"] = setores_provisorio
    sys.modules["ingressos"] = ingressos_provisorio

    eventos = importlib.import_module("modelo.eventos")
    ingressos = importlib.import_module("modelo.ingressos")
    setores = importlib.import_module("modelo.setores")
    sys.modules.update({
        "eventos": eventos,
        "ingressos": ingressos,
        "setores": setores,
    })
    compras = importlib.import_module("modelo.compras")
    sys.modules["compras"] = compras
    bilheteria = importlib.import_module("modelo.bilheteria")
    sys.modules["bilheteria"] = bilheteria
