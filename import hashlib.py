import hashlib
import json
from time import time
from uuid import uuid4

class Blockchain:
    def __init__(self):
        self.chain = []
        self.pending_transactions = []
        self.new_block(previous_hash='1', proof=100)

    def new_block(self, proof, previous_hash=None):
        """Zincire yeni bir blok ekler"""
        block = {
            'index': len(self.chain) + 1,
            'timestamp': time(),
            'transactions': self.pending_transactions,
            'proof': proof,
            'previous_hash': previous_hash or self.hash(self.chain[-1]),
        }
        self.pending_transactions = []
        self.chain.append(block)
        return block

    def new_transaction(self, sender, recipient, amount, asset_id):
        """Yeni bir işlem oluşturur (Token transferi)"""
        self.pending_transactions.append({
            'sender': sender,
            'recipient': recipient,
            'amount': amount,
            'asset_id': asset_id
        })
        return self.last_block['index'] + 1

    @staticmethod
    def hash(block):
        """Bloğun SHA-256 hash'ini alır"""
        block_string = json.dumps(block, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    @property
    def last_block(self):
        return self.chain[-1]

class AssetTokenizationPlatform:
    def __init__(self):
        self.blockchain = Blockchain()
        self.assets = {} # Kayıtlı varlıklar

    def register_asset(self, asset_id, owner, valuation, asset_type):
        """
        Bilançodaki bir varlığı (örn: Depo, Arsa) sisteme kaydeder.
        """
        self.assets[asset_id] = {
            "owner": owner,
            "valuation": valuation, # Varlığın Değeri (TL/USD)
            "type": asset_type,
            "is_tokenized": False,
            "total_tokens": 0,
            "token_price": 0
        }
        print(f"[BİLGİ] '{asset_id}' kimlikli varlık sisteme eklendi. Değer: {valuation}")

    def tokenize_asset(self, asset_id, total_tokens):
        """
        Varlığı menkul kıymetleştirir (Tokenlara böler).
        """
        if asset_id not in self.assets:
            return "Varlık bulunamadı."
        
        asset = self.assets[asset_id]
        asset['total_tokens'] = total_tokens
        asset['token_price'] = asset['valuation'] / total_tokens
        asset['is_tokenized'] = True
        
        # Blockchain üzerinde ilk ihracı (Minting) yapıyoruz
        # Gönderen '0' olduğunda bu bir üretim işlemidir.
        self.blockchain.new_transaction(
            sender="0", 
            recipient=asset['owner'], 
            amount=total_tokens, 
            asset_id=asset_id
        )
        
        # İşlemi bloğa yazalım (Madencilik simülasyonu)
        self.blockchain.new_block(proof=12345)
        
        print(f"[BAŞARILI] '{asset_id}' tokenlaştırıldı.")
        print(f" -> Toplam Token: {total_tokens}")
        print(f" -> Token Başına Değer: {asset['token_price']:.2f}")

    def sell_tokens(self, asset_id, seller, buyer, amount):
        """
        Yatırımcıya token satışı (Menkul kıymet transferi).
        """
        self.blockchain.new_transaction(seller, buyer, amount, asset_id)
        self.blockchain.new_block(proof=time()) # İşlemi onayla
        print(f"[TRANSFER] {seller} -> {buyer}: {amount} adet {asset_id} tokenı devredildi.")

# --- SENARYO ---

# 1. Platformu Başlat
platform = AssetTokenizationPlatform()

# 2. Şirket Bilançosundaki Atıl Varlığı Tanımla
# Örnek: Şirketin kullanmadığı İzmir'deki bir depo. Değeri 10 Milyon TL.
platform.register_asset(
    asset_id="IZMIR-DEPO-01", 
    owner="Sirket_A_Wallet", 
    valuation=10_000_000, 
    asset_type="Gayrimenkul"
)

# 3. Menkul Kıymetleştirme (Tokenizasyon)
# Varlığı 10.000 parçaya bölüyoruz. Her token 1.000 TL değerinde olur.
platform.tokenize_asset(asset_id="IZMIR-DEPO-01", total_tokens=10_000)

print("-" * 30)

# 4. Yatırımcılara Satış
# Yatırımcı B, 50 token (50.000 TL'lik pay) satın alıyor.
platform.sell_tokens(
    asset_id="IZMIR-DEPO-01", 
    seller="Sirket_A_Wallet", 
    buyer="Yatirimci_B_Wallet", 
    amount=50
)

# 5. Blockchain Durumunu Göster
print("\n--- Blockchain Son Durumu ---")
for block in platform.blockchain.chain:
    print(f"Index: {block['index']}")
    print(f"Transactions: {block['transactions']}")
    print(f"Prev Hash: {block['previous_hash'][:10]}...")
    print("-" * 20)