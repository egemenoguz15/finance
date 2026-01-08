import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error

# --- 1. ADIM: Veri Hazırlığı ---
ticker = "MA"
# RSI hesaplaması için biraz daha geriden veri alalım
data = yf.download(ticker, start='2018-01-01', end='2024-01-01')

# --- 2. ADIM: Yeni Göstergelerin Hesaplanması ---

# A) 20 Günlük Hareketli Ortalama (Trend Göstergesi)
data['MA20'] = data['Close'].rolling(window=20).mean()

# B) RSI (Göreceli Güç Endeksi - Momentum Göstergesi)
# RSI Formülü: Piyasanın aşırı alım veya satım bölgesinde olduğunu söyler.
delta = data['Close'].diff()
gain = (delta.where(delta > 0, 0))
loss = (-delta.where(delta < 0, 0))
avg_gain = gain.rolling(window=14).mean()
avg_loss = loss.rolling(window=14).mean()
rs = avg_gain / avg_loss
data['RSI'] = 100 - (100 / (1 + rs))

# C) Hacim (Volume)
# Zaten 'Volume' sütunu var, ancak işlem kolaylığı için yeni değişkene atayalım
# Hacim çok büyük sayılar olduğu için bazen logaritmasını almak daha iyi sonuç verir ama şimdilik doğrudan kullanalım.

# --- 3. ADIM: Hedef Belirleme (Gelecek Tahmini) ---
# Hedef: YARINKİ Kapanış Fiyatı
data['Next_Day_Price'] = data['Close'].shift(-1)

# Hesaplamalardan oluşan boşlukları (NaN) temizle
data.dropna(inplace=True)

# --- 4. ADIM: Model Eğitimi (Çok Değişkenli Regresyon) ---
# X (Girdiler): Artık 3 tane ipucumuz var!
features = ['MA20', 'RSI', 'Volume']
X = data[features].values
y = data['Next_Day_Price'].values

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

model = LinearRegression()
model.fit(X_train, y_train)

y_pred = model.predict(X_test)

# --- 5. ADIM: Sonuçlar ---
mae = mean_absolute_error(y_test, y_pred)

print("-" * 40)
print(f"GELİŞMİŞ MODEL (RSI + Hacim + MA20):")
print(f"Hisse: {ticker}")
print(f"Ortalama Mutlak Hata (MAE): {mae:.2f}")
print("-" * 40)
print("Katsayılar (Hangi veriye ne kadar önem verdi?):")
for feature, coef in zip(features, model.coef_):
    print(f"{feature}: {coef:.4f}")
print("-" * 40)

# --- 6. ADIM: Görselleştirme ---
plt.figure(figsize=(12, 6))
# Son 100 günü yakınlaştırarak çizelim ki detay görülsün
plt.plot(range(100), y_test[-100:], label='Gerçek Yarınki Fiyat', color='blue')
plt.plot(range(100), y_pred[-100:], label='Modelin Tahmini', color='red', linestyle='--')

plt.title(f'Gelişmiş Model: Gerçek vs Tahmin (Son 100 Gün Kesiti)')
plt.xlabel('Gün')
plt.ylabel('Fiyat ($)')
plt.legend()
plt.grid(True)
plt.show()