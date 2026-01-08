def kredi_odeme_hesaplayici(cash, time, rate):
    bankaya_odenecek_faiz = cash * time * rate
    toplam_ödeme = cash + bankaya_odenecek_faiz
    aylik_odeme = toplam_ödeme / time
    return aylik_odeme



input_cash = float(input("Lütfen kredi tutarını giriniz: "))
input_time = float(input("Lütfen kredi süresini giriniz: "))
input_rate = float(input("Lütfen kredi faiz oranını giriniz: "))

output = kredi_odeme_hesaplayici(input_cash, input_time, input_rate)
print(f"Aylik ödemesi: {output}")