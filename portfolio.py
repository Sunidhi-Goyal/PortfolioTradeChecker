
import json
from decimal import Decimal


def load_portfolios(file_path):

    with open(file_path, "r", encoding="utf-8") as file:
        raw_data = json.load(file)

    portfolios = {}

    for portfolio_id, data in raw_data.items():

        portfolios[portfolio_id] = {
            "cash_balance": Decimal(str(data["cash_balance"])),

            "restricted_securities": data["restricted_securities"],

            "max_position_pct": Decimal(str(data["max_position_pct"])),

            "current_holdings": [
                {
                    "security_id": holding["security_id"],
                    "quantity": Decimal(str(holding["quantity"])),
                    "market_price": Decimal(str(holding["market_price"]))
                }
                for holding in data["current_holdings"]
            ]
        }

    return portfolios
