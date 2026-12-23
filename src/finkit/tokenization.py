"""A toy ledger that splits an asset into tokens. It teaches the idea; it is not a blockchain
network: there is one copy, no mining and no signatures."""

import hashlib
import json
from collections import defaultdict
from dataclasses import asdict, dataclass

ISSUER = "issuer"


@dataclass(frozen=True)
class Transfer:
    asset: str
    sender: str
    recipient: str
    amount: int


@dataclass(frozen=True)
class Block:
    index: int
    transfer: Transfer | None
    previous_hash: str

    @property
    def hash(self) -> str:
        return hashlib.sha256(json.dumps(asdict(self), sort_keys=True).encode()).hexdigest()


class TokenLedger:
    def __init__(self) -> None:
        self.blocks = [Block(0, None, "0" * 64)]
        self.token_prices: dict[str, float] = {}

    def _record(self, transfer: Transfer) -> None:
        self.blocks.append(Block(len(self.blocks), transfer, self.blocks[-1].hash))

    def tokenize(self, asset: str, owner: str, valuation: float, tokens: int) -> float:
        """Split an asset into tokens, give them to its owner and return the token price."""
        if asset in self.token_prices:
            raise ValueError(f"{asset} is already tokenised.")
        if tokens < 1 or valuation <= 0:
            raise ValueError("The valuation and the number of tokens must be positive.")
        self.token_prices[asset] = valuation / tokens
        self._record(Transfer(asset, ISSUER, owner, tokens))
        return self.token_prices[asset]

    def transfer(self, asset: str, sender: str, recipient: str, amount: int) -> None:
        held = self.holders(asset).get(sender, 0)
        if amount < 1:
            raise ValueError("At least one token must be transferred.")
        if held < amount:
            raise ValueError(f"{sender} holds {held} {asset} tokens, not {amount}.")
        self._record(Transfer(asset, sender, recipient, amount))

    def holders(self, asset: str) -> dict[str, int]:
        balances: dict[str, int] = defaultdict(int)
        for block in self.blocks:
            move = block.transfer
            if move and move.asset == asset:
                balances[move.recipient] += move.amount
                if move.sender != ISSUER:
                    balances[move.sender] -= move.amount
        return {name: amount for name, amount in balances.items() if amount}

    def is_intact(self) -> bool:
        """False when any earlier block was changed after it was recorded."""
        pairs = zip(self.blocks, self.blocks[1:], strict=False)
        return all(block.previous_hash == before.hash for before, block in pairs)
