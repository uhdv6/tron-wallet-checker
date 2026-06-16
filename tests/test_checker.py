import unittest

from tronwallet.core import scan_wallet, scan_wallets


class WalletCheckerTests(unittest.TestCase):
    def test_scan_wallet_flags_low_balance_and_denylist(self) -> None:
        address = "T" + "A" * 33
        report = scan_wallet(
            address=address,
            trx_balance=0.25,
            assets={"usdt": 100},
            prices={"trx": 0.1, "usdt": 1.0},
            denylist=[address],
            min_trx=1.0,
        )
        codes = {flag.code for flag in report.flags}
        self.assertIn("low_trx", codes)
        self.assertIn("denylisted", codes)
