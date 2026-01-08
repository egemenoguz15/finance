def collect_values(kind):
    items = []
    while True:
        entry = input(f"{kind} girin (etiket miktar şeklinde veya sadece miktar; boş = bitir): ").strip()
        if entry == "":
            break
        parts = entry.split()
        try:
            if len(parts) == 1:
                val = float(parts[0])
            else:
                # son bölüm miktar varsayımı
                val = float(parts[-1])
            items.append(val)
        except ValueError:
            print("Hatalı giriş, tekrar deneyin.")
    return items

gelirler = collect_values("Gelir")
giderler  = collect_values("Gider")

print("Toplam gelir:", sum(gelirler))
print("Toplam gider:", sum(giderler))
print("Net:", sum(gelirler) - sum(giderler))
