from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from utils.file_manager import FileManager


DEFAULT_CONFIG: dict[str, Any] = {
    "entrada": "exemplos",
    "saida": "saida",
    "separador": ",",
    "encoding": "utf-8",
    "nome_arquivo_saida": None,
    "modo_colunas": "strip",
    "renomear_colunas": {},
    "remover_apos_palavra": "Notas",
    "colunas_para_buscar_palavra": None,
    "incluir_linha_palavra": True,
    "ordem_colunas": None,
    "manter_colunas_extras": True,
    "remover_linhas_vazias": True,
    "remover_colunas_vazias": True,
    "remover_duplicadas": False,
}


class ConfigManager:
    """Carrega e valida o arquivo JSON de regras do sistema."""

    REQUIRED_KEYS = {"entrada", "saida"}

    def __init__(self, config_path: str | Path = "config/regras_exemplo.json") -> None:
        self.config_path = Path(config_path)

    def load(self) -> dict[str, Any]:
        config_path = FileManager.require_existing_file(self.config_path, ".json")

        try:
            with config_path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except json.JSONDecodeError as error:
            raise ValueError(f"Configuracao JSON invalida: {error}") from error

        if not isinstance(data, dict):
            raise ValueError("O arquivo de configuracao precisa conter um objeto JSON.")

        config = DEFAULT_CONFIG | data
        self.validate(config)
        return config

    def validate(self, config: dict[str, Any]) -> None:
        missing_keys = [key for key in self.REQUIRED_KEYS if not config.get(key)]

        if missing_keys:
            raise ValueError(f"Configuracao incompleta. Campos obrigatorios: {missing_keys}")

        list_or_none_keys = [
            "ordem_colunas",
            "colunas_para_buscar_palavra",
        ]

        for key in list_or_none_keys:
            value = config.get(key)
            if value is not None and not isinstance(value, list):
                raise ValueError(f"O campo '{key}' deve ser uma lista ou null.")

        if not isinstance(config.get("renomear_colunas"), dict):
            raise ValueError("O campo 'renomear_colunas' deve ser um objeto JSON.")
