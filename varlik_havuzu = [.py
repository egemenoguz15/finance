varlik_havuzu = [
    [0, -100000],
    [30, 50000],
    [60, 20000],
    [180, 100000],
    [365, 250000]
]

def npv_hesapla(veri, yillik_oran):
    npv = 0
    for gun, nakit in veri:
        # Formül: Nakit / (1 + oran)^(gün/365)
        pv = nakit / ((1 + yillik_oran) ** (gun / 365.0))
        npv += pv
    return npv

# ÖRNEK: Yıllık %20 iskonto oranı ile (Enflasyon veya beklenen getiri)
oran = 0.20 
sonuc = npv_hesapla(varlik_havuzu, oran)

print(f"Yıllık %{oran*100} iskonto oranı ile NPV: {sonuc:,.2f}")