# Python Automacao de Relatorios

Automacao simples para consolidar arquivos CSV de vendas e gerar relatorios por
categoria e vendedor.

## Objetivo

Demonstrar um fluxo de automacao em Python com:

- leitura de multiplos arquivos CSV;
- validacao de colunas obrigatorias;
- normalizacao de valores numericos;
- consolidacao dos dados;
- geracao de arquivos de saida em CSV.

## Como executar

```bash
python src/generate_report.py --input-dir input --output-dir output
```

## Estrutura

```text
python-automacao-relatorios/
  input/
    vendas_janeiro.csv
  output/
    .gitkeep
  src/
    generate_report.py
  README.md
```

## Saidas geradas

- `resumo_por_categoria.csv`
- `resumo_por_vendedor.csv`

