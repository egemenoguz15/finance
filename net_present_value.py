def case_price():
    rate = 0.05
    pv = 0

    for day in range(30):
        if day % 7 == 6:
            cashflow = 500
        else:
            cashflow = 100

        df = discount_factor(rate, day)
        pv = pv + cashflow * df

    return pv

case_price()
