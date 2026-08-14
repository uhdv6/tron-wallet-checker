# Tron Wallet Checker

Offline-first wallet inspection for Tron addresses. The tool reads local JSON records, reports TRX and asset balances, computes optional USD totals, and applies deterministic risk flags without making network calls.

## Download

[Windows](../../releases/latest/download/tron-wallet-win-x64.zip) · [macOS](../../releases/latest/download/tron-wallet-macos-universal.zip) · [Linux](../../releases/latest/download/tron-wallet-linux-x86_64.tar.gz)

Supports Windows, macOS, and Linux.

## Usage

<img src="screenshots/tron-wallet-windows-a2dbe2.jpg" width="690" alt="Tron Wallet Checker Windows">

<img src="screenshots/tron-wallet-linux-9d8609.webp" width="660" alt="Tron Wallet Checker Linux">

<img src="screenshots/tron-wallet-macos-8128bb.webp" width="520" alt="Tron Wallet Checker macOS">

Run the CLI against a local JSON file or standard input:

```sh
tron-wallet-checker wallets.json --prices prices.json --pretty
```

Each wallet record contains an address, a TRX balance, and an optional asset mapping. Allowlist and denylist addresses can be supplied as command-line arguments, and `--min-trx` controls the low-balance threshold.

## Output

![Tron Wallet Checker output summary](screenshots/tron-wallet-view1-a9278f.webp)

The command emits JSON reports with normalized balances, sorted asset holdings, USD totals, risk level, and flag details. Flags cover malformed addresses, denylisted and allowlisted entries, low TRX balances, asset holdings without fee balance, and excessive asset counts.

## Source Layout

```text
pyproject.toml
.gitignore
tronwallet/__init__.py
tronwallet/__main__.py
tronwallet/core.py
tests/__init__.py
tests/test_checker.py
```

Local checks use only the Python standard library:

```sh
python3 -m unittest discover -s tests -v
python3 -m compileall -q .
```

## Limitations

Balances and prices are supplied by local input files; the tool does not query a chain or price feed. Address validation checks the expected prefix and length only, and risk flags are deterministic heuristics rather than a compliance verdict.

## License

MIT. See [LICENSE](LICENSE).