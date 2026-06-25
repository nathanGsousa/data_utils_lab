from __future__ import annotations

import json
import shutil
import uuid
from pathlib import Path

import pandas as pd
import pytest

from utils.clean_tables import clean_table, drop_rows_after_marker
from utils.config_manager import ConfigManager
from utils.csv_reader import CSVSeparatorError
from utils.csv_to_excel import CSVToExcelConverter
from utils.merge_csv import merge_csv_files


@pytest.fixture
def project_files() -> dict[str, Path]:
    base_path = Path.cwd() / ".test_tmp" / uuid.uuid4().hex
    input_folder = base_path / "entrada"
    output_folder = base_path / "saida"
    input_folder.mkdir(parents=True)
    output_folder.mkdir(parents=True)

    csv_path = input_folder / "dados.csv"
    csv_path.write_text(
        "Nome,Idade,Cidade,Estado\n"
        "Ana,30,Recife,PE\n"
        "Nathan,23,Campina Grande,PB\n"
        "Notas,,,\n"
        "Rodape,,,\n",
        encoding="utf-8",
    )

    yield {
        "base_path": base_path,
        "input_folder": input_folder,
        "output_folder": output_folder,
        "csv_path": csv_path,
    }

    shutil.rmtree(base_path, ignore_errors=True)


def test_converte_csv_para_excel(project_files: dict[str, Path]) -> None:
    converter = CSVToExcelConverter(
        input_path=project_files["csv_path"],
        output_base_path=project_files["output_folder"],
    )
    excel_path = converter.run(input_type="file")

    assert excel_path.exists()
    assert excel_path.suffix == ".xlsx"


def test_erro_para_csv_inexistente(project_files: dict[str, Path]) -> None:
    converter = CSVToExcelConverter(
        output_base_path=project_files["output_folder"],
    )

    with pytest.raises(FileNotFoundError):
        converter.run(
            input_path=project_files["base_path"] / "nao_existe.csv",
            input_type="file",
        )


def test_remove_linhas_apos_palavra_chave(project_files: dict[str, Path]) -> None:
    df = pd.read_csv(project_files["csv_path"])
    cleaned_df = drop_rows_after_marker(df, marker="Notas")

    assert len(cleaned_df) == 2
    assert "Notas" not in cleaned_df["Nome"].tolist()


def test_reorganiza_colunas() -> None:
    df = pd.DataFrame(
        {
            "Estado": ["PB"],
            "Cidade": ["Campina Grande"],
            "Nome": ["Nathan"],
            "Idade": [23],
        }
    )
    cleaned_df = clean_table(
        df,
        column_order=["Nome", "Idade", "Cidade", "Estado"],
    )

    assert list(cleaned_df.columns) == ["Nome", "Idade", "Cidade", "Estado"]


def test_conversao_com_config_externa(project_files: dict[str, Path]) -> None:
    config_path = project_files["base_path"] / "config.json"
    config_path.write_text(
        json.dumps(
            {
                "entrada": str(project_files["csv_path"]),
                "saida": str(project_files["output_folder"]),
                "remover_apos_palavra": "Notas",
                "ordem_colunas": ["Nome", "Idade", "Cidade", "Estado"],
            }
        ),
        encoding="utf-8",
    )

    config = ConfigManager(config_path).load()
    converter = CSVToExcelConverter(
        input_path=config["entrada"],
        output_base_path=config["saida"],
        remove_after_marker=config["remover_apos_palavra"],
        column_order=config["ordem_colunas"],
    )
    excel_path = converter.run(input_type="file")
    result_df = pd.read_excel(excel_path)

    assert len(result_df) == 2
    assert list(result_df.columns) == ["Nome", "Idade", "Cidade", "Estado"]


def test_limpeza_e_exportacao_para_excel(project_files: dict[str, Path]) -> None:
    converter = CSVToExcelConverter(
        input_path=project_files["csv_path"],
        output_base_path=project_files["output_folder"],
        remove_after_marker="Notas",
    )
    excel_path = converter.run(input_type="file")
    result_df = pd.read_excel(excel_path)

    assert len(result_df) == 2


def test_juncao_de_multiplos_csv(project_files: dict[str, Path]) -> None:
    second_csv = project_files["input_folder"] / "dados_2.csv"
    second_csv.write_text(
        "Nome,Idade,Cidade,Estado\nBeatriz,28,Joao Pessoa,PB\n",
        encoding="utf-8",
    )

    output_path = merge_csv_files(
        input_folder=project_files["input_folder"],
        output_folder=project_files["output_folder"],
        output_name="unidos.xlsx",
        remove_after_marker="Notas",
    )
    result_df = pd.read_excel(output_path)

    assert output_path.exists()
    assert len(result_df) == 3
    assert "arquivo_origem" in result_df.columns


def test_avisa_quando_pasta_tem_separadores_diferentes(
    project_files: dict[str, Path],
) -> None:
    semicolon_csv = project_files["input_folder"] / "dados_ponto_virgula.csv"
    semicolon_csv.write_text(
        "Nome;Idade;Cidade\nBeatriz;28;Joao Pessoa\n",
        encoding="utf-8",
    )
    converter = CSVToExcelConverter(
        input_path=project_files["input_folder"],
        output_base_path=project_files["output_folder"],
        sep=",",
    )

    with pytest.raises(
        CSVSeparatorError,
        match=r"dados_ponto_virgula\.csv.*separadores diferentes",
    ):
        converter.run(input_type="folder")


# testes de integração:
# 1. Receber um CSV externo;


@pytest.mark.integration
def test_integracao_recebe_csv_externo_e_exporta_excel(
    project_files: dict[str, Path],
) -> None:
    """
    Simula o recebimento de um arquivo CSV externo.

    O teste verifica se o sistema consegue:
    1. Receber um CSV externo;
    2. Ler o arquivo;
    3. Remover linhas após a palavra-chave 'Notas';
    4. Exportar o resultado final para Excel.
    """

    csv_externo = project_files["input_folder"] / "arquivo_externo_recebido.csv"

    csv_externo.write_text(
        "Nome,Idade,Cidade,Estado\n"
        "Ana,30,Recife,PE\n"
        "Nathan,23,Campina Grande,PB\n"
        "Notas,,,\n"
        "Rodape,,,\n",
        encoding="utf-8",
    )

    print()
    print("Cenário de integração 1: CSV externo único")
    print(f"Arquivo recebido: {csv_externo}")

    converter = CSVToExcelConverter(
        input_path=csv_externo,
        output_base_path=project_files["output_folder"],
        remove_after_marker="Notas",
    )

    excel_path = converter.run(input_type="file")
    result_df = pd.read_excel(excel_path)

    print(f"Arquivo Excel gerado: {excel_path}")
    print(f"Quantidade de linhas no resultado: {len(result_df)}")
    print(f"Colunas finais: {list(result_df.columns)}")

    assert excel_path.exists(), "O arquivo Excel final não foi criado."
    assert excel_path.suffix == ".xlsx", (
        "O arquivo final deveria estar no formato .xlsx."
    )

    assert len(result_df) == 2, (
        "O resultado deveria conter apenas as duas linhas válidas antes de 'Notas'."
    )

    assert "Notas" not in result_df["Nome"].tolist(), (
        "A linha com a palavra-chave 'Notas' deveria ter sido removida."
    )

    assert "Rodape" not in result_df["Nome"].tolist(), (
        "As linhas após a palavra-chave 'Notas' deveriam ter sido removidas."
    )

    assert "Ana" in result_df["Nome"].tolist()
    assert "Nathan" in result_df["Nome"].tolist()


# Teste 2. pasta externa com CSVs + config.json → leitura da configuração → junção → limpeza → Excel final


@pytest.mark.integration
def test_integracao_recebe_pasta_externa_com_csvs_e_config_json(
    project_files: dict[str, Path],
) -> None:
    """
    Simula o recebimento de uma pasta externa contendo múltiplos CSVs
    e um arquivo JSON de configuração.

    O teste verifica se o sistema consegue:
    1. Receber uma pasta externa com arquivos CSV;
    2. Ler as regras de um config.json;
    3. Juntar os CSVs;
    4. Remover linhas após a palavra-chave 'Notas';
    5. Exportar o resultado final para Excel.
    """

    pasta_externa = project_files["base_path"] / "pasta_externa_recebida"
    pasta_externa.mkdir(parents=True)

    csv_1 = pasta_externa / "turma_1.csv"
    csv_1.write_text(
        "Nome,Idade,Cidade,Estado\n"
        "Ana,30,Recife,PE\n"
        "Nathan,23,Campina Grande,PB\n"
        "Notas,,,\n"
        "Rodape,,,\n",
        encoding="utf-8",
    )

    csv_2 = pasta_externa / "turma_2.csv"
    csv_2.write_text(
        "Nome,Idade,Cidade,Estado\n"
        "Beatriz,28,Joao Pessoa,PB\n"
        "Carlos,35,Natal,RN\n"
        "Notas,,,\n"
        "Texto final,,,\n",
        encoding="utf-8",
    )

    config_path = project_files["base_path"] / "config_integracao.json"
    config_path.write_text(
        json.dumps(
            {
                "entrada": str(pasta_externa),
                "saida": str(project_files["output_folder"]),
                "nome_saida": "resultado_integracao.xlsx",
                "remover_apos_palavra": "Notas",
            },
            ensure_ascii=False,
            indent=4,
        ),
        encoding="utf-8",
    )

    print()
    print("Cenário de integração 2: pasta externa com CSVs e config.json")
    print(f"Pasta externa recebida: {pasta_externa}")
    print(f"Arquivo de configuração recebido: {config_path}")

    config = ConfigManager(config_path).load()

    output_path = merge_csv_files(
        input_folder=Path(config["entrada"]),
        output_folder=Path(config["saida"]),
        output_name=config["nome_saida"],
        remove_after_marker=config["remover_apos_palavra"],
    )

    result_df = pd.read_excel(output_path)

    print(f"Arquivo Excel gerado: {output_path}")
    print(f"Quantidade de arquivos CSV recebidos: 2")
    print(f"Quantidade de linhas no resultado: {len(result_df)}")
    print(f"Colunas finais: {list(result_df.columns)}")

    assert output_path.exists(), "O arquivo Excel consolidado não foi criado."
    assert output_path.name == "resultado_integracao.xlsx"

    assert len(result_df) == 4, (
        "O resultado deveria conter quatro linhas válidas: "
        "duas do primeiro CSV e duas do segundo CSV."
    )

    assert "arquivo_origem" in result_df.columns, (
        "A coluna 'arquivo_origem' deveria existir para indicar de qual CSV veio cada linha."
    )

    nomes = result_df["Nome"].tolist()

    assert "Ana" in nomes
    assert "Nathan" in nomes
    assert "Beatriz" in nomes
    assert "Carlos" in nomes

    assert "Notas" not in nomes, (
        "A linha com a palavra-chave 'Notas' deveria ter sido removida."
    )

    assert "Rodape" not in nomes, (
        "As linhas posteriores à palavra-chave 'Notas' deveriam ter sido removidas."
    )

    assert "Texto final" not in nomes, (
        "As linhas posteriores à palavra-chave 'Notas' deveriam ter sido removidas."
    )
