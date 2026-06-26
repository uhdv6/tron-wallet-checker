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
        self.assertIn("asset_without_gas", codes)
        self.assertEqual(report.risk_level, "high")
        self.assertAlmostEqual(report.total_usd, 100.025)
        self.assertEqual(report.assets, {"USDT": 100.0})

    def test_scan_wallets_preserves_order_and_allowlist(self) -> None:
        first = "T" + "B" * 33
        second = "T" + "C" * 33
        reports = scan_wallets(
            [
                {"address": first, "trx_balance": 5, "assets": {"trx": 0}},
                {"address": second, "trx_balance": 2, "assets": {}},
            ],
            allowlist=[first],
            min_trx=1.0,
        )
        self.assertEqual([report.address for report in reports], [first, second])
        self.assertEqual(reports[0].risk_level, "low")
        self.assertIn("allowlisted", {flag.code for flag in reports[0].flags})
        self.assertEqual(reports[1].flags, [])


if __name__ == "__main__":
    unittest.main()
