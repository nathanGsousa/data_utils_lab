from __future__ import annotations

import re
import unicodedata
from pathlib import Path
from tkinter import Tk, filedialog, simpledialog

import pandas as pd

from utils.clean_tables import clean_table
from utils.csv_reader import read_csv_checked


class CSVToExcelConverter:
    """
    Converte arquivos CSV para Excel.

    A classe permite converter um único arquivo CSV ou todos os arquivos CSV
    de uma pasta. Também permite usar caminhos relativos ou selecionar arquivos
    e pastas pelo gerenciador de arquivos.
    """

    def __init__(
        self,
        input_path: str | Path = "exemplos",
        output_base_path: str | Path = "saida",
        sep: str = ",",
        encoding: str = "utf-8",
        column_name_mode: str = "strip",
        rename_columns: dict[str, str] | None = None,
        remove_after_marker: str | None = None,
        marker_columns: list[str] | None = None,
        include_marker_row: bool = True,
        marker_case_sensitive: bool = False,
        column_order: list[str] | None = None,
        row_order_columns: str | list[str] | None = None,
        row_order_ascending: bool | list[bool] = True,
        row_custom_order: dict[str, list] | None = None,
        keep_extra_columns: bool = True,
        error_if_missing_column: bool = False,
        drop_blank_rows: bool = True,
        drop_blank_columns: bool = True,
        drop_duplicates: bool = False,
        duplicate_subset: list[str] | None = None,
    ) -> None:
        """
        Inicializa o conversor de CSV para Excel.

        Parâmetros
        ----------
        input_path:
            Caminho padrão de entrada. Pode ser arquivo CSV ou pasta.

        output_base_path:
            Pasta base de saída.

        sep:
            Separador usado nos arquivos CSV.

        encoding:
            Codificação dos arquivos CSV.

        column_name_mode:
            Modo de padronização dos nomes das colunas.

        rename_columns:
            Dicionário opcional para renomear colunas.

        column_order:
            Ordem desejada das colunas.

        keep_extra_columns:
            Se True, mantém colunas extras no final.

        error_if_missing_column:
            Se True, gera erro caso alguma coluna da ordem definida não exista.

        drop_blank_rows:
            Remove linhas totalmente vazias.

        drop_blank_columns:
            Remove colunas totalmente vazias.

        drop_duplicates:
            Remove linhas duplicadas.

        duplicate_subset:
            Colunas usadas para verificar duplicidade.
        """

        self.input_path = Path(input_path)
        self.output_base_path = Path(output_base_path)
        self.sep = sep
        self.encoding = encoding
        self.column_name_mode = column_name_mode
        self.rename_columns = rename_columns
        self.remove_after_marker = remove_after_marker
        self.marker_columns = marker_columns
        self.include_marker_row = include_marker_row
        self.marker_case_sensitive = marker_case_sensitive
        self.column_order = column_order
        self.keep_extra_columns = keep_extra_columns
        self.error_if_missing_column = error_if_missing_column
        self.drop_blank_rows = drop_blank_rows
        self.drop_blank_columns = drop_blank_columns
        self.drop_duplicates = drop_duplicates
        self.duplicate_subset = duplicate_subset
        self.column_order = column_order
        self.row_order_columns = row_order_columns
        self.row_order_ascending = row_order_ascending
        self.row_custom_order = row_custom_order
        self.keep_extra_columns = keep_extra_columns

    def _resolve_path(self, path: str | Path) -> Path:
        """
        Resolve um caminho relativo ou absoluto.
        """

        return Path(path).expanduser().resolve()

    def _create_hidden_window(self) -> Tk:
        """
        Cria uma janela oculta do tkinter para abrir seletores visuais.
        """

        window = Tk()
        window.withdraw()
        window.attributes("-topmost", True)
        return window

    def _select_csv_file(self) -> Path:
        """
        Abre o gerenciador de arquivos para selecionar um arquivo CSV.
        """

        window = self._create_hidden_window()

        selected_path = filedialog.askopenfilename(
            title="Selecione um arquivo CSV",
            filetypes=[
                ("Arquivos CSV", "*.csv"),
                ("Todos os arquivos", "*.*"),
            ],
        )

        window.destroy()

        if not selected_path:
            raise ValueError("Nenhum arquivo CSV foi selecionado.")

        return Path(selected_path)

    def _select_folder(self, title: str) -> Path:
        """
        Abre o gerenciador de arquivos para selecionar uma pasta.
        """

        window = self._create_hidden_window()

        selected_path = filedialog.askdirectory(title=title)

        window.destroy()

        if not selected_path:
            raise ValueError("Nenhuma pasta foi selecionada.")

        return Path(selected_path)

    def _ask_output_title(self) -> str:
        """
        Pede um título para criar a pasta de saída.
        """

        window = self._create_hidden_window()

        title = simpledialog.askstring(
            title="Título da pasta de saída",
            prompt="Digite um título para a pasta de saída:",
        )

        window.destroy()

        if not title:
            raise ValueError("Nenhum título foi informado para a pasta de saída.")

        return title

    def _normalize_folder_name(self, text: str) -> str:
        """
        Normaliza um texto para ser usado como nome de pasta.

        Exemplo
        -------
        'PIB Municipal 2022' -> 'pib_municipal_2022'
        """

        name = text.strip().lower()

        name = unicodedata.normalize("NFKD", name)
        name = name.encode("ascii", "ignore").decode("ascii")

        name = re.sub(r"[^a-z0-9]+", "_", name)
        name = name.strip("_")

        if not name:
            name = "resultado"

        return name

    def _create_excel_output_folder(self, output_title: str) -> Path:
        """
        Cria uma pasta de saída no formato excel_titulo.
        """

        output_base_path = self._resolve_path(self.output_base_path)

        folder_name = f"excel_{self._normalize_folder_name(output_title)}"

        output_folder = output_base_path / folder_name
        output_folder.mkdir(parents=True, exist_ok=True)

        return output_folder

    def _read_csv(self, csv_path: Path) -> pd.DataFrame:
        """
        Lê um arquivo CSV.
        """

        return read_csv_checked(
            csv_path,
            sep=self.sep,
            encoding=self.encoding,
        )

    def _clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Aplica a limpeza definida no clean_tables.py.
        """

        return clean_table(
            df=df,
            column_name_mode=self.column_name_mode,
            rename_columns=self.rename_columns,
            remove_after_marker=self.remove_after_marker,
            marker_columns=self.marker_columns,
            include_marker_row=self.include_marker_row,
            marker_case_sensitive=self.marker_case_sensitive,
            column_order=self.column_order,
            row_order_columns=self.row_order_columns,
            row_order_ascending=self.row_order_ascending,
            row_custom_order=self.row_custom_order,
            drop_blank_rows=self.drop_blank_rows,
            drop_blank_columns=self.drop_blank_columns,
            drop_duplicates=self.drop_duplicates,
            duplicate_subset=self.duplicate_subset,
            keep_extra_columns=self.keep_extra_columns,
            error_if_missing_column=self.error_if_missing_column,
        )

    def convert_file(
        self,
        csv_path: str | Path | None = None,
        output_folder: str | Path | None = None,
        select_file: bool = False,
        select_output_folder: bool = False,
    ) -> Path:
        """
        Converte um único arquivo CSV para Excel.

        Parâmetros
        ----------
        csv_path:
            Caminho do arquivo CSV.

        output_folder:
            Pasta onde o arquivo Excel será salvo.

        select_file:
            Se True, abre o gerenciador para selecionar o arquivo CSV.

        select_output_folder:
            Se True, abre o gerenciador para selecionar a pasta de saída.

        Retorno
        -------
        Path
            Caminho do arquivo Excel gerado.
        """

        if select_file or csv_path is None:
            csv_path = self._select_csv_file()

        csv_path = self._resolve_path(csv_path)

        if not csv_path.exists():
            raise FileNotFoundError(f"O arquivo CSV não foi encontrado: {csv_path}")

        if csv_path.suffix.lower() != ".csv":
            raise ValueError(f"O arquivo informado não é um CSV: {csv_path}")

        if select_output_folder:
            output_folder = self._select_folder("Selecione a pasta de saída")

        if output_folder is None:
            output_folder = self.output_base_path

        output_folder = self._resolve_path(output_folder)
        output_folder.mkdir(parents=True, exist_ok=True)

        excel_path = output_folder / f"{csv_path.stem}.xlsx"

        df = self._read_csv(csv_path)
        df = self._clean_dataframe(df)

        df.to_excel(
            excel_path,
            index=False,
            engine="openpyxl",
        )

        return excel_path

    def convert_folder(
        self,
        folder_path: str | Path | None = None,
        output_folder: str | Path | None = None,
        select_folder: bool = False,
        select_output_folder: bool = False,
        create_excel_subfolder: bool | None = None,
        output_title: str | None = None,
        recursive: bool = False,
    ) -> list[Path]:
        """
        Converte todos os arquivos CSV de uma pasta para Excel.

        Parâmetros
        ----------
        folder_path:
            Pasta onde estão os arquivos CSV.

        output_folder:
            Pasta onde os arquivos Excel serão salvos.

        select_folder:
            Se True, abre o gerenciador para selecionar a pasta de entrada.

        select_output_folder:
            Se True, abre o gerenciador para selecionar a pasta base de saída.

        create_excel_subfolder:
            Se True, cria uma pasta no formato excel_titulo.
            Se None, cria automaticamente quando a entrada for selecionada
            pelo gerenciador de arquivos.

        output_title:
            Título usado para criar a pasta excel_titulo.

        recursive:
            Se True, procura arquivos CSV também dentro de subpastas.

        Retorno
        -------
        list[Path]
            Lista com os caminhos dos arquivos Excel gerados.
        """

        input_was_selected = False

        if select_folder or folder_path is None:
            folder_path = self._select_folder("Selecione a pasta com os arquivos CSV")
            input_was_selected = True

        folder_path = self._resolve_path(folder_path)

        if not folder_path.exists():
            raise FileNotFoundError(
                f"A pasta de entrada não foi encontrada: {folder_path}"
            )

        if not folder_path.is_dir():
            raise NotADirectoryError(
                f"O caminho informado não é uma pasta: {folder_path}"
            )

        if select_output_folder:
            self.output_base_path = self._select_folder(
                "Selecione a pasta base de saída"
            )

        if create_excel_subfolder is None:
            create_excel_subfolder = input_was_selected

        if create_excel_subfolder:
            if output_title is None:
                output_title = self._ask_output_title()

            final_output_folder = self._create_excel_output_folder(output_title)
        else:
            if output_folder is None:
                output_folder = self.output_base_path

            final_output_folder = self._resolve_path(output_folder)
            final_output_folder.mkdir(parents=True, exist_ok=True)

        search_pattern = "**/*.csv" if recursive else "*.csv"
        csv_files = sorted(folder_path.glob(search_pattern))

        if not csv_files:
            raise FileNotFoundError(
                f"Nenhum arquivo CSV foi encontrado em: {folder_path}"
            )

        generated_files = []

        for csv_file in csv_files:
            excel_path = self.convert_file(
                csv_path=csv_file,
                output_folder=final_output_folder,
            )

            generated_files.append(excel_path)

        return generated_files

    def run(
        self,
        input_path: str | Path | None = None,
        select_input: bool = False,
        input_type: str = "auto",
        **kwargs,
    ) -> Path | list[Path]:
        """
        Executa a conversão automaticamente.

        Parâmetros
        ----------
        input_path:
            Caminho de entrada. Pode ser arquivo CSV ou pasta.

        select_input:
            Se True, abre o gerenciador para selecionar a entrada.

        input_type:
            Tipo de entrada.

            Opções:
            - "auto": detecta se é arquivo ou pasta;
            - "file": força entrada como arquivo;
            - "folder": força entrada como pasta.

        **kwargs:
            Argumentos adicionais enviados para convert_file ou convert_folder.

        Retorno
        -------
        Path | list[Path]
            Caminho do Excel gerado ou lista de arquivos gerados.
        """

        if input_path is None:
            input_path = self.input_path

        if select_input:
            if input_type == "file":
                return self.convert_file(
                    select_file=True,
                    **kwargs,
                )

            return self.convert_folder(
                select_folder=True,
                **kwargs,
            )

        input_path = self._resolve_path(input_path)

        if input_type == "file":
            return self.convert_file(
                csv_path=input_path,
                **kwargs,
            )

        if input_type == "folder":
            return self.convert_folder(
                folder_path=input_path,
                **kwargs,
            )

        if input_type != "auto":
            raise ValueError("input_type deve ser 'auto', 'file' ou 'folder'.")

        if input_path.is_file():
            return self.convert_file(
                csv_path=input_path,
                **kwargs,
            )

        if input_path.is_dir():
            return self.convert_folder(
                folder_path=input_path,
                **kwargs,
            )

        raise FileNotFoundError(f"Caminho de entrada não encontrado: {input_path}")
