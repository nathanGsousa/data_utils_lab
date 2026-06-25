# Ferramentas de Tratamento de Tabelas para Laboratorio

Sistema em Python para automatizar tarefas comuns de laboratorio com arquivos
tabulares, especialmente CSV.

## Funcionalidades

- Converter arquivos CSV para Excel.
- Limpar tabelas removendo linhas vazias, colunas vazias, duplicadas e linhas
  apos uma palavra-chave, como `Notas`.
- Reorganizar colunas conforme ordem definida pelo usuario ou por JSON.
- Juntar multiplos arquivos CSV em um unico arquivo CSV ou Excel.
- Ler regras de funcionamento em `config/regras_exemplo.json`.

## Estrutura

```text
.
├── app.py
├── config/
│   └── regras_exemplo.json
├── utils/
│   ├── config_manager.py
│   ├── csv_to_excel.py
│   ├── clean_tables.py
│   ├── file_manager.py
│   └── merge_csv.py
├── exemplos/
├── saida/
├── requirements.txt
├── pytest.ini
└── test_utils.py
```

## Como executar

Instale as dependencias:

```bash
pip install -r requirements.txt
```

Abra o menu principal:

```bash
python app.py
```

Execute os testes:

```bash
python -m pytest
```

## Configuracao

As regras principais ficam em `config/regras_exemplo.json`.

Campos mais usados:

- `entrada`: arquivo CSV ou pasta com CSVs.
- `saida`: pasta onde os resultados serao salvos.
- `separador`: separador do CSV.
- `encoding`: codificacao do CSV.
- `remover_apos_palavra`: palavra que marca o inicio de notas ou rodapes.
- `ordem_colunas`: lista com a ordem desejada das colunas.
- `nome_arquivo_saida`: nome do arquivo gerado em limpeza ou juncao.

Ao processar uma pasta, todos os CSVs devem usar o separador configurado. Se o
sistema encontrar um arquivo com outro separador, ele informa o nome do arquivo,
o separador configurado e o separador detectado.
