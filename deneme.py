from datetime import datetime

# Case 2: Tarihleri Parse Etme ve Gün Farkı Bulma

t0_tarihi = "2024-01-01"
# Veri seti: Tarih (Yıl-Ay-Gün) ve Tutar
varlik_havuzu = [
    ("2024-01-15", 5000),
    ("2024-02-15", 5000),
    ("2024-03-15", 5000),
    ("2024-04-15", 105000) 
]

yillik_faiz = 0.25 # %25

# String tarihi datetime objesine çeviren yardımcı fonksiyon
def str_to_date(date_str):
    # YYYY-MM-DD formatı için manuel parse veya strptime
    # Format: Yıl-Ay-Gün
    yil, ay, gun = map(int, date_str.split('-'))
    return datetime(yil, ay, gun)

current_date = str_to_date(t0_tarihi)
toplam_pv = 0

print(f"T0 Tarihi: {t0_tarihi}\n")

for tarih_str, tutar in varlik_havuzu:
    odeme_tarihi = str_to_date(tarih_str)
    
    # Gün farkını hesapla
    fark = odeme_tarihi - current_date
    gun_sayisi = fark.days
    
    if gun_sayisi < 0:
        continue # Geçmiş tarihli ödemeleri dikkate alma (veya realize olmuş say)
        
    # Yıla çevir (365 gün kabulü)
    t = gun_sayisi / 365.0
    
    pv = tutar / ((1 + yillik_faiz) ** t)
    toplam_pv += pv
    
    print(f"Tarih: {tarih_str} | Gün Farkı: {gun_sayisi} | Tutar: {tutar} | PV: {pv:.2f}")

print(f"\nHavuzun Toplam Fiyatı: {toplam_pv:.2f} TL")