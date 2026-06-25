from __future__ import annotations

import csv
from pathlib import Path

import pandas as pd
from pandas.errors import ParserError


class CSVSeparatorError(ValueError):
    """Indica que o separador configurado nao corresponde ao arquivo CSV."""


def detect_separator(csv_path: str | Path, encoding: str = "utf-8") -> str | None:
    """Tenta identificar o separador usando uma amostra do arquivo."""

    path = Path(csv_path)

    try:
        with path.open("r", encoding=encoding, newline="") as csv_file:
            sample = csv_file.read(8192)

        if not sample.strip():
            return None

        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
        return dialect.delimiter
    except (csv.Error, UnicodeDecodeError):
        return None


def _separator_name(separator: str) -> str:
    if separator == "\t":
        return "TAB"
    return separator


def read_csv_checked(
    csv_path: str | Path,
    sep: str = ",",
    encoding: str = "utf-8",
    **kwargs,
) -> pd.DataFrame:
    """Le um CSV e apresenta um aviso claro quando o separador esta incorreto."""

    path = Path(csv_path)
    detected_separator = detect_separator(path, encoding)

    if detected_separator is not None and detected_separator != sep:
        raise CSVSeparatorError(
            f"Separador diferente encontrado no arquivo '{path.name}'. "
            f"Configurado: '{_separator_name(sep)}'; "
            f"detectado: '{_separator_name(detected_separator)}'. "
            "A pasta pode conter CSVs com separadores diferentes. "
            "Processe os arquivos separadamente usando o separador correto."
        )

    try:
        return pd.read_csv(path, sep=sep, encoding=encoding, **kwargs)
    except ParserError as error:
        raise CSVSeparatorError(
            f"Nao foi possivel interpretar o arquivo '{path.name}' com o "
            f"separador '{_separator_name(sep)}'. A pasta pode conter CSVs "
            "com separadores diferentes. Processe os arquivos separadamente "
            "usando o separador correto."
        ) from error
