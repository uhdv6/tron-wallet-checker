"""Command-line interface for the offline wallet checker."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from .core import scan_wallets


