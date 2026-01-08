# Case 5: Varlık Havuzundan Gelen Para ile Yükümlülük Ödeme (Waterfall Mantığı)

# Havuzdan gelecek tahsilatlar (Giriş)
varlik_tahsilatlari = [1200, 1200, 1200, 11200] # Tutar
tarihler_gun = [30, 60, 90, 120]

# Ödememiz gereken borç (Çıkış) - Senior Bond
borc_anapara = 10000
borc_faiz_orani = 0.10 # %10 basit faiz diyelim her dönem için

kalan_nakit_equity = 0

print(f"{'Dönem(Gün)':<12} {'Gelen Para':<12} {'Borç Ödemesi':<15} {'Kalan (Equity)'}")

for i in range(len(varlik_tahsilatlari)):
    gelen = varlik_tahsilatlari[i]
    
    # Basit bir borç taksidi hesaplayalım (Örn: Sadece faiz öde, sonda anapara)
    if i == len(varlik_tahsilatlari) - 1:
        # Son taksit: Faiz + Anapara
        borc_odemesi = (borc_anapara * borc_faiz_orani / 4) + borc_anapara
    else:
        # Ara taksit: Sadece faiz
        borc_odemesi = (borc_anapara * borc_faiz_orani / 4)
    
    kalan = gelen - borc_odemesi
    kalan_nakit_equity += kalan
    
    print(f"{tarihler_gun[i]:<12} {gelen:<12} {borc_odemesi:<15.2f} {kalan:.2f}")

print("-" * 50)
print(f"Yatırımcıya (Equity) Kalan Toplam Para: {kalan_nakit_equity:.2f}")