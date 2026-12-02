
# =============================================================================
# Eric's Wonderland - Pricing Rules (Backend)
# =============================================================================
# app.py sends one order dictionary to this file, for example:
#
#     order = {
#         "date": datetime.date(2026, 11, 20),
#         "ticket_type": "Standard",
#         "tickets": {"adult": 2, "child": 1, "elderly": 0},
#     }
#
# Price of one ticket =
#     base price x day multiplier x ticket type multiplier
#
# Example: 2 adult Standard tickets on a Friday
#     one ticket = 50 x 1.5 x 1 = SGD 75
#     total      = 75 x 2       = SGD 150
# =============================================================================


# =============================================================================
# PRICING SETTINGS
# Change a price or multiplier here and the whole app updates.
# =============================================================================

# Base price (SGD) for each age group. Keys must match AGE_GROUPS in app.py.
BASE_PRICES = {
    "child": 35,
    "adult": 50,
    "elderly": 40,
}

# Days of the week: 1 = Monday ... 7 = Sunday
WEEKDAY_DAYS = [1, 2, 3, 4]   # Monday to Thursday
WEEKEND_DAYS = [5, 6, 7]      # Friday to Sunday

DAY_MULTIPLIERS = {
    "weekday": 1,
    "weekend": 1.5,
}

# Keys must match TICKET_TYPES in app.py
TICKET_TYPE_MULTIPLIERS = {
    "Standard": 1,
    "Multi-Day Pass": 0.8,
    "Special Experience": 1.1,
}


# =============================================================================
# FUNCTIONS
# =============================================================================

def get_day_of_week(date):
    """Return the day as a number: 1 = Monday ... 7 = Sunday."""
    return date.isoweekday()


def get_day_type(date):
    """Return "weekday" (Monday to Thursday) or "weekend" (Friday to Sunday)."""
    day_of_week = get_day_of_week(date)

    if day_of_week in WEEKDAY_DAYS:
        return "weekday"
    else:
        return "weekend"


def get_ticket_price(age_group, date, ticket_type):
    """Return the price of ONE ticket."""
    base_price = BASE_PRICES[age_group]
    day_multiplier = DAY_MULTIPLIERS[get_day_type(date)]
    type_multiplier = TICKET_TYPE_MULTIPLIERS[ticket_type]

    return base_price * day_multiplier * type_multiplier


def calculate_total(order):
    """Return the total price of an order, rounded to 2 decimal places."""
    date = order["date"]
    ticket_type = order["ticket_type"]

    # For each age group, add: price of one ticket x number of tickets
    total = 0
    for age_group, quantity in order["tickets"].items():
        total += get_ticket_price(age_group, date, ticket_type) * quantity

    return round(total, 2)


# =============================================================================
# QUICK TEST
# Run "python mylibrary.py" to check the prices without opening the web app.
# This part does not run when app.py imports this file.
# =============================================================================

if __name__ == "__main__":
    import datetime

    test_order = {
        "date": datetime.date(2026, 11, 20),   # a Friday
        "ticket_type": "Standard",
        "tickets": {"adult": 2, "child": 0, "elderly": 0},
    }

    print("Day of week:", get_day_of_week(test_order["date"]))   # 5
    print("Day type:", get_day_type(test_order["date"]))         # weekend
    print("Total: SGD", calculate_total(test_order))             # 150.0
