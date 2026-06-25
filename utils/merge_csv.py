from __future__ import annotations

from pathlib import Path

import pandas as pd

from utils.clean_tables import clean_table
from utils.csv_reader import read_csv_checked
from utils.file_manager import FileManager


def merge_csv_files(
    input_folder: str | Path = "exemplos",
    output_folder: str | Path = "saida",
    output_name: str = "csv_unidos.xlsx",
    sep: str = ",",
    encoding: str = "utf-8",
    recursive: bool = False,
    add_source_column: bool = True,
    **clean_options,
) -> Path:
    """Junta todos os CSVs de uma pasta em um unico arquivo de saida."""

    input_path = FileManager.require_existing_folder(input_folder)
    final_output_folder = FileManager.ensure_output_folder(output_folder)
    search_pattern = "**/*.csv" if recursive else "*.csv"
    csv_files = sorted(input_path.glob(search_pattern))

    if not csv_files:
        raise FileNotFoundError(f"Nenhum arquivo CSV foi encontrado em: {input_path}")

    dataframes = []

    for csv_file in csv_files:
        df = read_csv_checked(csv_file, sep=sep, encoding=encoding)
        df = clean_table(df, **clean_options)

        if add_source_column:
            df["arquivo_origem"] = csv_file.name

        dataframes.append(df)

    merged_df = pd.concat(dataframes, ignore_index=True, sort=False)
    output_path = final_output_folder / output_name

    if output_path.suffix.lower() == ".csv":
        merged_df.to_csv(output_path, index=False, sep=sep, encoding=encoding)
    elif output_path.suffix.lower() in [".xlsx", ".xls"]:
        merged_df.to_excel(output_path, index=False, engine="openpyxl")
    else:
        raise ValueError("O arquivo de saida deve terminar com .csv ou .xlsx.")

    return output_path
