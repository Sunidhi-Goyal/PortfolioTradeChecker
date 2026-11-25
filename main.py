
import argparse
import csv
from decimal import Decimal, InvalidOperation

from compliance_checker import check_trade
from portfolio import load_portfolios


def to_decimal(value):
    try:
        return Decimal(str(value).strip())
    except (InvalidOperation, ValueError, TypeError):
        return None


def process_file(input_path, portfolio_path, output_path):

    portfolios = load_portfolios(portfolio_path)

    with open(input_path, "r", newline="", encoding="utf-8-sig") as infile:

        reader = csv.DictReader(infile)

        required_columns = {
            "portfolio_id",
            "security_id",
            "action",
            "quantity",
            "price",
            "security_type"
        }

        missing = required_columns - set(reader.fieldnames or [])

        if missing:
            raise ValueError(
                "Missing columns: " + ", ".join(sorted(missing))
            )

        output_rows = []

        for row_number, row in enumerate(reader, start=2):

            portfolio_id = (row.get("portfolio_id") or "").strip()

            portfolio = portfolios.get(portfolio_id)

            trade = {
                "portfolio_id": portfolio_id,
                "security_id": (row.get("security_id") or "").strip(),
                "action": (row.get("action") or "").strip(),
                "quantity": to_decimal(row.get("quantity")),
                "price": to_decimal(row.get("price")),
                "security_type": (row.get("security_type") or "").strip()
            }

            if portfolio is None:

                result = {
                    "decision": "Rejected",
                    "reason": "Portfolio reference data not found."
                }

            else:

                result = check_trade(trade, portfolio)

            output_rows.append({
                "row_number": row_number,
                "portfolio_id": portfolio_id,
                "security_id": trade["security_id"],
                "action": trade["action"],
                "quantity": row.get("quantity", ""),
                "price": row.get("price", ""),
                "security_type": trade["security_type"],
                "decision": result["decision"],
                "reason": result["reason"]
            })

    fieldnames = [
        "row_number",
        "portfolio_id",
        "security_id",
        "action",
        "quantity",
        "price",
        "security_type",
        "decision",
        "reason"
    ]

    with open(output_path, "w", newline="", encoding="utf-8") as outfile:

        writer = csv.DictWriter(
            outfile,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(output_rows)

    print(f"Processed {len(output_rows)} trade(s).")
    print(f"Results saved to: {output_path}")
    print()

    for item in output_rows:

        print(
            f"Row {item['row_number']} | "
            f"{item['portfolio_id']} | "
            f"{item['security_id']} | "
            f"{item['decision']} | "
            f"{item['reason']}"
        )


def main():

    parser = argparse.ArgumentParser(
        description="Portfolio Trade Compliance Checker"
    )

    parser.add_argument(
        "--input",
        default="trades_test.csv"
    )

    parser.add_argument(
        "--portfolios",
        default="portfolios.json"
    )

    parser.add_argument(
        "--output",
        default="trade_results.csv"
    )

    args = parser.parse_args()

    process_file(
        args.input,
        args.portfolios,
        args.output
    )


if __name__ == "__main__":
    main()
