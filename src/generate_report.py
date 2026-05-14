"""
Gera relatorios consolidados a partir de arquivos CSV de vendas.

O script usa apenas a biblioteca padrao para manter a automacao simples,
portavel e facil de executar em ambientes corporativos.
"""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path


REQUIRED_COLUMNS = {"data", "vendedor", "produto", "categoria", "valor", "quantidade"}


def parse_arguments() -> argparse.Namespace:
    """Le os diretorios de entrada e saida informados pelo usuario."""

    parser = argparse.ArgumentParser(description="Gera relatorios de vendas.")
    parser.add_argument("--input-dir", required=True, help="Diretorio com CSVs de entrada.")
    parser.add_argument("--output-dir", required=True, help="Diretorio para salvar os relatorios.")
    return parser.parse_args()


def parse_decimal(value: str, field_name: str, file_path: Path) -> Decimal:
    """
    Converte valores numericos de forma explicita.

    Raises:
        ValueError: Caso o valor nao possa ser convertido para Decimal.
    """

    try:
        return Decimal(value.replace(",", "."))
    except (InvalidOperation, AttributeError) as error:
        raise ValueError(
            f"Valor invalido no campo {field_name} do arquivo {file_path}: {value}"
        ) from error


def validate_columns(headers: list[str], file_path: Path) -> None:
    """Garante que o arquivo possui todas as colunas esperadas."""

    missing_columns = REQUIRED_COLUMNS.difference(headers)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Arquivo {file_path} sem colunas obrigatorias: {missing}")


def read_sales_files(input_dir: Path) -> list[dict]:
    """
    Le todos os CSVs do diretorio de entrada e normaliza os registros.

    Returns:
        Lista de vendas com valores monetarios e quantidades convertidos.
    """

    csv_files = sorted(input_dir.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"Nenhum CSV encontrado em: {input_dir}")

    sales = []

    for file_path in csv_files:
        with file_path.open("r", encoding="utf-8", newline="") as csv_file:
            reader = csv.DictReader(csv_file)
            validate_columns(reader.fieldnames or [], file_path)

            for row in reader:
                value = parse_decimal(row["valor"], "valor", file_path)
                quantity = parse_decimal(row["quantidade"], "quantidade", file_path)

                sales.append(
                    {
                        "data": row["data"].strip(),
                        "vendedor": row["vendedor"].strip(),
                        "produto": row["produto"].strip(),
                        "categoria": row["categoria"].strip(),
                        "valor_total": value * quantity,
                        "quantidade": quantity,
                    }
                )

    return sales


def summarize_sales(sales: list[dict], group_field: str) -> list[dict]:
    """Agrupa as vendas por campo e calcula total vendido e quantidade."""

    summary = defaultdict(lambda: {"valor_total": Decimal("0"), "quantidade": Decimal("0")})

    for sale in sales:
        group_key = sale[group_field]
        summary[group_key]["valor_total"] += sale["valor_total"]
        summary[group_key]["quantidade"] += sale["quantidade"]

    return [
        {
            group_field: group_key,
            "quantidade": str(values["quantidade"]),
            "valor_total": f"{values['valor_total']:.2f}",
        }
        for group_key, values in sorted(summary.items())
    ]


def write_csv(output_path: Path, rows: list[dict]) -> None:
    """Salva o relatorio em CSV mantendo cabecalhos estaveis."""

    if not rows:
        raise ValueError(f"Nao ha linhas para salvar em: {output_path}")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8", newline="") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    """Executa a consolidacao e grava os relatorios finais."""

    args = parse_arguments()
    input_dir = Path(args.input_dir)
    output_dir = Path(args.output_dir)

    sales = read_sales_files(input_dir)
    category_summary = summarize_sales(sales, "categoria")
    seller_summary = summarize_sales(sales, "vendedor")

    write_csv(output_dir / "resumo_por_categoria.csv", category_summary)
    write_csv(output_dir / "resumo_por_vendedor.csv", seller_summary)

    print(f"Relatorios gerados em: {output_dir}")


if __name__ == "__main__":
    main()

