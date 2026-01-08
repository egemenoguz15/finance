# format: dd-mm-yyyy
def gun_farkı_bul(baslangic, bitis):
    y1 = int(baslangic[6:10])
    m1 = int(baslangic[3:5])
    d1 = int(baslangic[0:2])
    
    # Bitiş tarihini parçala
    y2 = int(bitis[6:10])
    m2 = int(bitis[3:5])
    d2 = int(bitis[0:2])

    toplam_gun = d2-d1 + (m2-m1)*30 + (y2-y1)*360
    return toplam_gun

def present_value(nakit_akislari,yillik_faiz):
    toplam_fiyat = 0 
    t0_tarihi = "01-01-2024"
    for cash in nakit_akislari:
        t = gun_farkı_bul(t0_tarihi,cash[0])/365
        cash_flow = cash[1]
        pv = cash_flow / (1+yillik_faiz)**t
        toplam_fiyat += pv

    return toplam_fiyat

nakit_akislari = [
    ["01-02-2024", 10000],
    ["01-06-2024", 50000],
    ["01-01-2025", 100000]
]
t0_tarihi = "01-01-2024"
yillik_faiz = 0.30 # %25


print(f"bugünkü değer : {present_value(nakit_akislari,yillik_faiz)}tl dir")




# pv = cash / (1+rate)**time