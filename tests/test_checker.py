import unittest

from tronwallet.core import scan_wallet, scan_wallets


class WalletCheckerTests(unittest.TestCase):
    def test_scan_wallet_flags_low_balance_and_denylist(self) -> None:
        address = "T" + "A" * 33
        report = scan_wallet(
            address=address,
