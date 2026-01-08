def loan_schedule(principal, monthly_rate, months):
    balance = principal
    monthly_principal_payment = principal / months # Her ay ödenen sabit anapara
    
    print(f"{'Ay':<5} {'Anapara':<10} {'Faiz':<10} {'Toplam Taksit':<15} {'Kalan Borç'}")
    print("-" * 55)
    
    for i in range(1, months + 1):
        interest_payment = balance * monthly_rate
        total_installment = monthly_principal_payment + interest_payment
        balance -= monthly_principal_payment
        
        # Formatlı yazdırma (Korkma, print(f"...") yeterli olur)
        print(f"{i:<5} {int(monthly_principal_payment):<10} {int(interest_payment):<10} {int(total_installment):<15} {int(abs(balance))}")

# Test
loan_schedule(12000, 0.02, 3)