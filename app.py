from __future__ import annotations

from pathlib import Path

from utils.clean_tables import clean_table
from utils.config_manager import ConfigManager
from utils.csv_reader import read_csv_checked
from utils.csv_to_excel import CSVToExcelConverter
from utils.merge_csv import merge_csv_files


def print_header() -> None:
    print()
    print("=" * 60)
    print("Ferramentas de Tratamento de Tabelas para Laboratorio")
    print("=" * 60)


def ask_option(prompt: str, valid_options: list[str]) -> str:
    while True:
        option = input(prompt).strip()

        if option in valid_options:
            return option

        print(f"Opcao invalida. Escolha: {', '.join(valid_options)}")


def ask_text(prompt: str, default: str | None = None, required: bool = False) -> str | None:
    while True:
        answer = input(prompt).strip()

        if answer:
            return answer

        if default is not None:
            return default

        if not required:
            return None

        print("Esse campo e obrigatorio.")


def ask_yes_no(prompt: str, default: str = "n") -> bool:
    while True:
        answer = input(prompt).strip().lower() or default

        if answer in ["s", "sim"]:
            return True

        if answer in ["n", "nao"]:
            return False

        print("Digite s para sim ou n para nao.")


def parse_list(text: str | None) -> list[str] | None:
    if not text:
        return None

    values = [value.strip() for value in text.split(",") if value.strip()]
    return values or None


def converter_from_config(config: dict) -> CSVToExcelConverter:
    return CSVToExcelConverter(
        input_path=config["entrada"],
        output_base_path=config["saida"],
        sep=config["separador"],
        encoding=config["encoding"],
        column_name_mode=config["modo_colunas"],
        rename_columns=config["renomear_colunas"],
        remove_after_marker=config["remover_apos_palavra"],
        marker_columns=config["colunas_para_buscar_palavra"],
        include_marker_row=config["incluir_linha_palavra"],
        column_order=config["ordem_colunas"],
        keep_extra_columns=config["manter_colunas_extras"],
        drop_blank_rows=config["remover_linhas_vazias"],
        drop_blank_columns=config["remover_colunas_vazias"],
        drop_duplicates=config["remover_duplicadas"],
    )


def load_config_interactively() -> dict:
    config_path = ask_text(
        "Caminho do config JSON [padrao: config/regras_exemplo.json]: ",
        default="config/regras_exemplo.json",
    )
    return ConfigManager(config_path).load()


def print_result(result: Path | list[Path]) -> None:
    print()
    print("Processamento concluido.")

    if isinstance(result, list):
        for file_path in result:
            print(f"- {file_path}")
    else:
        print(f"Arquivo gerado: {result}")


def run_conversion_with_config() -> None:
    config = load_config_interactively()
    converter = converter_from_config(config)
    input_path = Path(config["entrada"])
    input_type = "folder" if input_path.is_dir() else "file"
    result = converter.run(input_path=input_path, input_type=input_type)
    print_result(result)


def run_manual_conversion() -> None:
    print()
    print("Entrada:")
    print("1 - Digitar caminho de arquivo CSV")
    print("2 - Digitar caminho de pasta com CSVs")
    print("3 - Selecionar arquivo CSV pelo gerenciador")
    print("4 - Selecionar pasta com CSVs pelo gerenciador")

    input_option = ask_option("Escolha uma opcao: ", ["1", "2", "3", "4"])

    print()
    print("Saida:")
    print("1 - Usar pasta padrao saida")
    print("2 - Digitar caminho da pasta de saida")
    print("3 - Selecionar pasta de saida pelo gerenciador")

    output_option = ask_option("Escolha uma opcao: ", ["1", "2", "3"])
    output_folder = "saida"
    select_output_folder = False

    if output_option == "2":
        output_folder = ask_text("Pasta de saida: ", required=True)
    elif output_option == "3":
        select_output_folder = True

    sep = ask_text("Separador do CSV [padrao: ,]: ", default=",")
    encoding = ask_text("Encoding [padrao: utf-8]: ", default="utf-8")
    marker = ask_text("Remover linhas apos qual palavra? [Enter para nao usar]: ")
    column_order = parse_list(
        ask_text("Ordem das colunas separada por virgula [Enter para ignorar]: ")
    )

    converter = CSVToExcelConverter(
        input_path="exemplos",
        output_base_path=output_folder,
        sep=sep,
        encoding=encoding,
        remove_after_marker=marker,
        column_order=column_order,
    )

    if input_option == "1":
        input_path = ask_text("Arquivo CSV de entrada: ", required=True)
        result = converter.run(
            input_path=Path(input_path),
            input_type="file",
            select_output_folder=select_output_folder,
        )
    elif input_option == "2":
        input_path = ask_text("Pasta com CSVs: ", required=True)
        result = converter.run(
            input_path=Path(input_path),
            input_type="folder",
            select_output_folder=select_output_folder,
        )
    elif input_option == "3":
        result = converter.run(
            select_input=True,
            input_type="file",
            select_output_folder=select_output_folder,
        )
    else:
        result = converter.run(
            select_input=True,
            input_type="folder",
            select_output_folder=select_output_folder,
        )

    print_result(result)


def run_clean_table_with_config() -> None:
    config = load_config_interactively()
    input_path = Path(config["entrada"]).expanduser().resolve()

    if input_path.is_dir():
        raise ValueError("Para limpeza direta, informe um arquivo CSV no campo 'entrada'.")

    df = read_csv_checked(
        input_path,
        sep=config["separador"],
        encoding=config["encoding"],
    )
    cleaned_df = clean_table(
        df=df,
        column_name_mode=config["modo_colunas"],
        rename_columns=config["renomear_colunas"],
        remove_after_marker=config["remover_apos_palavra"],
        marker_columns=config["colunas_para_buscar_palavra"],
        include_marker_row=config["incluir_linha_palavra"],
        column_order=config["ordem_colunas"],
        keep_extra_columns=config["manter_colunas_extras"],
        drop_blank_rows=config["remover_linhas_vazias"],
        drop_blank_columns=config["remover_colunas_vazias"],
        drop_duplicates=config["remover_duplicadas"],
    )

    output_folder = Path(config["saida"]).expanduser().resolve()
    output_folder.mkdir(parents=True, exist_ok=True)
    output_name = config["nome_arquivo_saida"] or f"{input_path.stem}_limpo.xlsx"
    output_path = output_folder / output_name

    if output_path.suffix.lower() == ".csv":
        cleaned_df.to_csv(output_path, index=False, sep=config["separador"])
    else:
        cleaned_df.to_excel(output_path, index=False, engine="openpyxl")

    print_result(output_path)


def run_merge_csv() -> None:
    use_config = ask_yes_no("Usar config JSON? [S/n]: ", default="s")

    if use_config:
        config = load_config_interactively()
        output_name = config["nome_arquivo_saida"] or "csv_unidos.xlsx"
        result = merge_csv_files(
            input_folder=config["entrada"],
            output_folder=config["saida"],
            output_name=output_name,
            sep=config["separador"],
            encoding=config["encoding"],
            column_name_mode=config["modo_colunas"],
            rename_columns=config["renomear_colunas"],
            remove_after_marker=config["remover_apos_palavra"],
            marker_columns=config["colunas_para_buscar_palavra"],
            include_marker_row=config["incluir_linha_palavra"],
            column_order=config["ordem_colunas"],
            keep_extra_columns=config["manter_colunas_extras"],
            drop_blank_rows=config["remover_linhas_vazias"],
            drop_blank_columns=config["remover_colunas_vazias"],
            drop_duplicates=config["remover_duplicadas"],
        )
    else:
        input_folder = ask_text("Pasta com CSVs: ", required=True)
        output_folder = ask_text("Pasta de saida [padrao: saida]: ", default="saida")
        output_name = ask_text("Nome do arquivo final [csv_unidos.xlsx]: ", default="csv_unidos.xlsx")
        result = merge_csv_files(input_folder, output_folder, output_name)

    print_result(result)


def main() -> None:
    while True:
        print_header()
        print("1 - Converter CSV para Excel usando config")
        print("2 - Converter CSV para Excel manualmente")
        print("3 - Limpar tabela usando config")
        print("4 - Juntar multiplos CSVs")
        print("0 - Sair")
        print()

        option = ask_option("Escolha uma opcao: ", ["1", "2", "3", "4", "0"])

        try:
            if option == "1":
                run_conversion_with_config()
            elif option == "2":
                run_manual_conversion()
            elif option == "3":
                run_clean_table_with_config()
            elif option == "4":
                run_merge_csv()
            elif option == "0":
                print("Programa encerrado.")
                break
        except KeyboardInterrupt:
            print("\nOperacao cancelada pelo usuario.")
        except Exception as error:
            print()
            print("Ocorreu um erro durante a execucao:")
            print(f"{type(error).__name__}: {error}")


if __name__ == "__main__":
    main()
