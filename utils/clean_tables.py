from __future__ import annotations

import re
import unicodedata
from typing import Any, Literal

import pandas as pd


ColumnNameMode = Literal["keep", "strip", "lower", "snake_case"]
DuplicateKeepMode = Literal["first", "last", False]


def normalize_column_name(column_name: str) -> str:
    """Converte um nome de coluna para snake_case sem acentos."""

    name = str(column_name).strip().lower()
    name = unicodedata.normalize("NFKD", name)
    name = name.encode("ascii", "ignore").decode("ascii")
    name = re.sub(r"[^a-z0-9]+", "_", name)
    return name.strip("_")


def standardize_column_names(
    df: pd.DataFrame,
    mode: ColumnNameMode = "strip",
    rename_columns: dict[str, str] | None = None,
) -> pd.DataFrame:
    """Padroniza os nomes das colunas de uma tabela."""

    df = df.copy()

    if mode == "keep":
        new_columns = list(df.columns)
    elif mode == "strip":
        new_columns = [str(column).strip() for column in df.columns]
    elif mode == "lower":
        new_columns = [str(column).strip().lower() for column in df.columns]
    elif mode == "snake_case":
        new_columns = [normalize_column_name(column) for column in df.columns]
    else:
        raise ValueError("Modo invalido. Use: keep, strip, lower ou snake_case.")

    df.columns = new_columns

    if rename_columns:
        df = df.rename(columns=rename_columns)

    return df


def drop_empty_rows(df: pd.DataFrame) -> pd.DataFrame:
    """Remove linhas completamente vazias."""

    return df.dropna(axis=0, how="all").copy()


def drop_empty_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Remove colunas completamente vazias."""

    return df.dropna(axis=1, how="all").copy()


def drop_rows_after_marker(
    df: pd.DataFrame,
    marker: str = "Notas",
    columns: list[str] | None = None,
    include_marker_row: bool = True,
    case_sensitive: bool = False,
) -> pd.DataFrame:
    """Remove todas as linhas depois da primeira ocorrencia de um marcador."""

    df_copy = df.copy()
    search_df = df_copy if columns is None else df_copy.loc[:, columns]
    search_df = search_df.astype("string")
    marker_to_find = marker if case_sensitive else marker.lower()

    if not case_sensitive:
        search_df = search_df.apply(lambda column: column.str.lower())

    marker_mask = search_df.apply(
        lambda column: column.str.contains(marker_to_find, na=False, regex=False)
    ).any(axis=1)

    marker_positions = [
        position for position, found_marker in enumerate(marker_mask) if found_marker
    ]

    if not marker_positions:
        return df_copy

    first_marker_position = marker_positions[0]

    if include_marker_row:
        return df_copy.iloc[:first_marker_position].copy()

    return df_copy.iloc[: first_marker_position + 1].copy()


def drop_duplicate_rows(
    df: pd.DataFrame,
    subset: list[str] | None = None,
    keep: DuplicateKeepMode = "first",
) -> pd.DataFrame:
    """Remove linhas duplicadas."""

    return df.drop_duplicates(subset=subset, keep=keep).copy()


def order_columns(
    df: pd.DataFrame,
    column_order: list[str],
    keep_extra_columns: bool = True,
    error_if_missing_column: bool = False,
) -> pd.DataFrame:
    """Reorganiza colunas seguindo a ordem definida pelo usuario ou config."""

    existing_columns = list(df.columns)
    missing_columns = [column for column in column_order if column not in existing_columns]

    if error_if_missing_column and missing_columns:
        raise ValueError(f"Colunas nao encontradas na tabela: {missing_columns}")

    ordered_columns = [column for column in column_order if column in existing_columns]
    extra_columns = [column for column in existing_columns if column not in column_order]
    final_order = ordered_columns + extra_columns if keep_extra_columns else ordered_columns

    return df.loc[:, final_order].copy()


def sort_rows_by_columns(
    df: pd.DataFrame,
    by: str | list[str],
    ascending: bool | list[bool] = True,
    custom_order: dict[str, list[Any]] | None = None,
    na_position: Literal["first", "last"] = "last",
    reset_index: bool = True,
) -> pd.DataFrame:
    """Ordena linhas com base em uma ou mais colunas."""

    sorted_df = df.copy()
    sort_columns = [by] if isinstance(by, str) else by
    missing_columns = [column for column in sort_columns if column not in sorted_df.columns]

    if missing_columns:
        raise ValueError(f"Colunas nao encontradas no DataFrame: {missing_columns}")

    if custom_order:
        for column, order in custom_order.items():
            if column not in sorted_df.columns:
                raise ValueError(f"Coluna de ordem personalizada nao encontrada: {column}")

            sorted_df[column] = pd.Categorical(
                sorted_df[column],
                categories=order,
                ordered=True,
            )

    sorted_df = sorted_df.sort_values(
        by=sort_columns,
        ascending=ascending,
        na_position=na_position,
    )

    if reset_index:
        sorted_df = sorted_df.reset_index(drop=True)

    return sorted_df


def clean_table(
    df: pd.DataFrame,
    column_name_mode: ColumnNameMode = "strip",
    rename_columns: dict[str, str] | None = None,
    remove_after_marker: str | None = None,
    marker_columns: list[str] | None = None,
    include_marker_row: bool = True,
    marker_case_sensitive: bool = False,
    column_order: list[str] | None = None,
    row_order_columns: str | list[str] | None = None,
    row_order_ascending: bool | list[bool] = True,
    row_custom_order: dict[str, list[Any]] | None = None,
    drop_blank_rows: bool = True,
    drop_blank_columns: bool = True,
    drop_duplicates: bool = False,
    duplicate_subset: list[str] | None = None,
    keep_extra_columns: bool = True,
    error_if_missing_column: bool = False,
) -> pd.DataFrame:
    """Aplica limpezas basicas sem alterar o arquivo original."""

    cleaned_df = standardize_column_names(
        df=df,
        mode=column_name_mode,
        rename_columns=rename_columns,
    )

    if remove_after_marker:
        cleaned_df = drop_rows_after_marker(
            df=cleaned_df,
            marker=remove_after_marker,
            columns=marker_columns,
            include_marker_row=include_marker_row,
            case_sensitive=marker_case_sensitive,
        )

    if drop_blank_rows:
        cleaned_df = drop_empty_rows(cleaned_df)

    if drop_blank_columns:
        cleaned_df = drop_empty_columns(cleaned_df)

    if drop_duplicates:
        cleaned_df = drop_duplicate_rows(df=cleaned_df, subset=duplicate_subset)

    if column_order is not None:
        cleaned_df = order_columns(
            df=cleaned_df,
            column_order=column_order,
            keep_extra_columns=keep_extra_columns,
            error_if_missing_column=error_if_missing_column,
        )

    if row_order_columns is not None:
        cleaned_df = sort_rows_by_columns(
            df=cleaned_df,
            by=row_order_columns,
            ascending=row_order_ascending,
            custom_order=row_custom_order,
        )

    return cleaned_df
