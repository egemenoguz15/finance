def gun_farki_bul(baslangic,bitis):
    #format=dd-mm-yyyy
    d1=int(baslangic[0:2])
    m1=int(baslangic[3:5])
    y1=int(baslangic[6:10])
    
    d2=int(bitis[0:2])
    m2=int(bitis[3:5])
    y2=int(bitis[6:10])

    toplamgun = (y2-y1)*365+(m2-m1)*30 +(d2-d1)
    return toplamgun

def net_present_value(cash_flow,annual_rate):
    total_value=0
    for cash in cash_flow:
        time = cash[0]
        cash = cash[1]
        
        day = gun_farki_bul(t0_time,time)

        if day <= 0:
            total_value += cash
        else:
            t=day/365
            pv=cash/(1+annual_rate)**t
            total_value += pv
    return total_value
t0_time="01-01-2024"
annual_rate = 0.30
cash_flow = [
    ["01-01-2024",-20000],
    ["01-02-2024", 10000],
    ["01-06-2024", 50000],
    ["01-01-2025", 100000]
]

print(f"toplam npv: {net_present_value(cash_flow,annual_rate)}")