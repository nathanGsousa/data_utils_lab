from __future__ import annotations

import json
import shutil
import unittest
import uuid
from pathlib import Path

import pandas as pd

from utils.clean_tables import clean_table, drop_rows_after_marker
from utils.config_manager import ConfigManager
from utils.csv_to_excel import CSVToExcelConverter
from utils.merge_csv import merge_csv_files


class FerramentasLaboratorioTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base_path = Path.cwd() / ".test_tmp" / uuid.uuid4().hex
        self.input_folder = self.base_path / "entrada"
        self.output_folder = self.base_path / "saida"
        self.input_folder.mkdir(parents=True)
        self.output_folder.mkdir(parents=True)

        self.csv_path = self.input_folder / "dados.csv"
        self.csv_path.write_text(
            "Nome,Idade,Cidade,Estado\n"
            "Ana,30,Recife,PE\n"
            "Nathan,23,Campina Grande,PB\n"
            "Notas,,,\n"
            "Rodape,,,\n",
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        shutil.rmtree(self.base_path, ignore_errors=True)

    def test_converte_csv_para_excel(self) -> None:
        converter = CSVToExcelConverter(
            input_path=self.csv_path,
            output_base_path=self.output_folder,
        )

        excel_path = converter.run(input_type="file")

        self.assertTrue(excel_path.exists())
        self.assertEqual(excel_path.suffix, ".xlsx")

    def test_erro_para_csv_inexistente(self) -> None:
        converter = CSVToExcelConverter(output_base_path=self.output_folder)

        with self.assertRaises(FileNotFoundError):
            converter.run(input_path=self.base_path / "nao_existe.csv", input_type="file")

    def test_remove_linhas_apos_palavra_chave(self) -> None:
        df = pd.read_csv(self.csv_path)

        cleaned_df = drop_rows_after_marker(df, marker="Notas")

        self.assertEqual(len(cleaned_df), 2)
        self.assertNotIn("Notas", cleaned_df["Nome"].tolist())

    def test_reorganiza_colunas(self) -> None:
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

        self.assertEqual(list(cleaned_df.columns), ["Nome", "Idade", "Cidade", "Estado"])

    def test_conversao_com_config_externa(self) -> None:
        config_path = self.base_path / "config.json"
        config_path.write_text(
            json.dumps(
                {
                    "entrada": str(self.csv_path),
                    "saida": str(self.output_folder),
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

        self.assertEqual(len(result_df), 2)
        self.assertEqual(list(result_df.columns), ["Nome", "Idade", "Cidade", "Estado"])

    def test_limpeza_e_exportacao_para_excel(self) -> None:
        converter = CSVToExcelConverter(
            input_path=self.csv_path,
            output_base_path=self.output_folder,
            remove_after_marker="Notas",
        )

        excel_path = converter.run(input_type="file")
        result_df = pd.read_excel(excel_path)

        self.assertEqual(len(result_df), 2)

    def test_juncao_de_multiplos_csv(self) -> None:
        second_csv = self.input_folder / "dados_2.csv"
        second_csv.write_text(
            "Nome,Idade,Cidade,Estado\nBeatriz,28,Joao Pessoa,PB\n",
            encoding="utf-8",
        )

        output_path = merge_csv_files(
            input_folder=self.input_folder,
            output_folder=self.output_folder,
            output_name="unidos.xlsx",
            remove_after_marker="Notas",
        )
        result_df = pd.read_excel(output_path)

        self.assertTrue(output_path.exists())
        self.assertEqual(len(result_df), 3)
        self.assertIn("arquivo_origem", result_df.columns)


if __name__ == "__main__":
    unittest.main()
