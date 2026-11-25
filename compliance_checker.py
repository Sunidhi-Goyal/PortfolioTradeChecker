
from decimal import Decimal


def rejected(reason):

    return {
        "decision": "Rejected",
        "reason": reason
    }


def check_trade(trade, portfolio):

    quantity = trade.get("quantity")
    price = trade.get("price")
    action = trade.get("action")

    # Step 1: Validate trade data

    if (
        quantity is None
        or price is None
        or not isinstance(quantity, Decimal)
        or not isinstance(price, Decimal)
        or not quantity.is_finite()
        or not price.is_finite()
        or quantity <= 0
        or price <= 0
        or action not in ("Buy", "Sell")
    ):

        return rejected("Invalid trade data.")

    security_id = trade.get("security_id")

    # Step 2: Restricted security check

    if security_id in portfolio["restricted_securities"]:

        return rejected(
            "Security is restricted for this portfolio."
        )

    # Find existing quantity

    existing_quantity = Decimal("0")

    for holding in portfolio["current_holdings"]:

        if holding["security_id"] == security_id:

            existing_quantity += holding["quantity"]

    # Step 3: Sell check

    if action == "Sell":

        if existing_quantity < quantity:

            return rejected(
                "Insufficient holdings to sell."
            )

    # Step 4: Buy affordability check

    if action == "Buy":

        cost = quantity * price

        if cost > portfolio["cash_balance"]:

            return rejected(
                "Insufficient cash for this buy order."
            )

        # Step 5: Position concentration check

        post_trade_cash = (
            portfolio["cash_balance"] - cost
        )

        post_trade_quantity = (
            existing_quantity + quantity
        )

        post_trade_value_of_this_security = (
            post_trade_quantity * price
        )

        value_of_other_holdings = Decimal("0")

        for holding in portfolio["current_holdings"]:

            if holding["security_id"] != security_id:

                value_of_other_holdings += (
                    holding["quantity"]
                    * holding["market_price"]
                )

        total_portfolio_value_after = (
            post_trade_cash
            + post_trade_value_of_this_security
            + value_of_other_holdings
        )

        if total_portfolio_value_after <= 0:

            return rejected(
                "Invalid portfolio reference data."
            )

        position_pct = (
            post_trade_value_of_this_security
            / total_portfolio_value_after
        )

        if position_pct > portfolio["max_position_pct"]:

            return {
                "decision": "Needs Manual Sign-off",
                "reason": (
                    "Exceeds maximum position concentration "
                    "— requires approval."
                )
            }

    # Step 6: Approved

    return {
        "decision": "Approved",
        "reason": "All compliance checks passed."
    }
