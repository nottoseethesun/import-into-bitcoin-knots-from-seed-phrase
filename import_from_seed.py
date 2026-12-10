#!/usr/bin/env python3
"""
import_from_seed.py — Derive BIP-84/49/86 receiving (/0/*) and change (/1/*)
private descriptors (with native BIP-380 xprv checksums) from a BIP-39 seed
phrase and import them into a blank Bitcoin Knots (BLAKE2b) descriptor wallet.

USAGE:
    # Option A — Import directly via bitcoin-cli RPC:
    python3 import_from_seed.py <wallet_name> [derivation_path] [range_end]

    # Option B — Print ready-to-paste GUI Console command (no RPC needed):
    python3 import_from_seed.py --print-only [derivation_path] [range_end]
"""

import getpass
import json
import os
import subprocess
import sys

try:
    from bip_utils import Bip32Secp256k1, Bip39SeedGenerator
except ImportError:
    print("ERROR: 'bip-utils' is not installed.", file=sys.stderr)
    print("Install it in your venv with:  pip install bip-utils", file=sys.stderr)
    sys.exit(1)

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

BITCOIN_CLI = os.environ.get("BITCOIN_CLI", "bitcoin-cli")
BITCOIN_DATADIR = os.environ.get("BITCOIN_DATADIR", "")
DEFAULT_DERIVATION = "m/84'/0'/0'"
DEFAULT_RANGE_END = 1000

# ---------------------------------------------------------------------------
# Native BIP-380 Descriptor Checksum (matches Bitcoin Core / Knots exactly)
# ---------------------------------------------------------------------------

_INPUT_CHARSET = (
    "0123456789()[],'/*abcdefgh@:$%{}"
    "IJKLMNOPQRSTUVWXYZ&+-.;<=>?!^_|~"
    "ijklmnopqrstuvwxyzABCDEFGH`#"
    '\\" '
)
_CHECKSUM_CHARSET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
_GENERATOR = [0xF5DEE51989, 0xA9FDCA3312, 0x1BAB10E32D, 0x3706B1677A, 0x644D626FFD]


def _descsum_polymod(symbols: list[int]) -> int:
    chk = 1
    for value in symbols:
        top = chk >> 35
        chk = (chk & 0x7FFFFFFFF) << 5 ^ value
        for i in range(5):
            chk ^= _GENERATOR[i] if ((top >> i) & 1) else 0
    return chk


def _descsum_expand(s: str) -> list[int]:
    groups = []
    symbols = []
    for c in s:
        idx = _INPUT_CHARSET.find(c)
        if idx == -1:
            raise ValueError(f"Invalid descriptor character: {c!r}")
        symbols.append(idx & 31)
        groups.append(idx >> 5)
        if len(groups) == 3:
            symbols.append(groups[0] * 9 + groups[1] * 3 + groups[2])
            groups = []
    if len(groups) == 1:
        symbols.append(groups[0])
    elif len(groups) == 2:
        symbols.append(groups[0] * 3 + groups[1])
    return symbols


def add_descriptor_checksum(descriptor: str) -> str:
    """
    Compute and append the exact 8-character BIP-380 checksum for a descriptor
    string (including private xprv keys, without normalizing to xpub).
    """
    symbols = _descsum_expand(descriptor) + [0, 0, 0, 0, 0, 0, 0, 0]
    polymod = _descsum_polymod(symbols) ^ 1
    checksum = "".join(_CHECKSUM_CHARSET[(polymod >> (5 * (7 - i))) & 31] for i in range(8))
    return f"{descriptor}#{checksum}"


# ---------------------------------------------------------------------------
# BIP-39 / BIP-32 Helpers
# ---------------------------------------------------------------------------

def get_seed(phrase: str, passphrase: str = "") -> bytes:
    """Validate BIP-39 mnemonic checksum/words and derive the 64-byte seed."""
    return Bip39SeedGenerator(phrase).Generate(passphrase)


def derive_xprv(seed_bytes: bytes, path: str) -> str:
    """Derive the Base58Check account extended private key (xprv) at path."""
    ctx = Bip32Secp256k1.FromSeedAndPath(seed_bytes, path)
    return ctx.PrivateKey().ToExtended()


def get_root_fingerprint(seed_bytes: bytes) -> str:
    """Compute the 4-byte (8 hex char) BIP-32 master key fingerprint."""
    root_ctx = Bip32Secp256k1.FromSeed(seed_bytes)
    return root_ctx.PublicKey().FingerPrint().ToBytes().hex()


def infer_output_type(path: str) -> str:
    """Infer descriptor script wrapper from the BIP purpose number."""
    if path.startswith(("m/86'", "m/86h")):
        return "tr"
    if path.startswith(("m/49'", "m/49h")):
        return "sh_wpkh"
    return "wpkh"


def build_descriptors(fingerprint: str, path: str, xprv: str,
                      output_type: str = "wpkh") -> tuple[str, str]:
    """
    Build both external receiving (/0/*) and internal change (/1/*)
    xprv descriptors with valid BIP-380 checksums already appended.
    """
    path_str = path.removeprefix("m/").replace("'", "h")

    if output_type == "wpkh":
        recv_raw = f"wpkh([{fingerprint}/{path_str}]{xprv}/0/*)"
        change_raw = f"wpkh([{fingerprint}/{path_str}]{xprv}/1/*)"
    elif output_type == "sh_wpkh":
        recv_raw = f"sh(wpkh([{fingerprint}/{path_str}]{xprv}/0/*))"
        change_raw = f"sh(wpkh([{fingerprint}/{path_str}]{xprv}/1/*))"
    elif output_type == "tr":
        recv_raw = f"tr([{fingerprint}/{path_str}]{xprv}/0/*)"
        change_raw = f"tr([{fingerprint}/{path_str}]{xprv}/1/*)"
    else:
        raise ValueError(f"Unsupported output_type: {output_type}")

    return add_descriptor_checksum(recv_raw), add_descriptor_checksum(change_raw)


# ---------------------------------------------------------------------------
# Bitcoin Knots RPC Helpers
# ---------------------------------------------------------------------------

def run_bitcoin_cli(*args: str) -> str:
    """Execute bitcoin-cli (with optional -datadir) and return stdout."""
    cmd = [BITCOIN_CLI]
    if BITCOIN_DATADIR:
        cmd.append(f"-datadir={BITCOIN_DATADIR}")
    cmd.extend(args)

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(
            f"Command failed (exit {result.returncode}): {' '.join(cmd)}\n"
            f"  stderr: {result.stderr.strip()}"
        )
    return result.stdout


def import_descriptors(wallet: str, recv_desc: str, change_desc: str,
                       range_end: int) -> None:
    """Import both receiving (/0/*) and change (/1/*) checksummed descriptors."""
    payload = json.dumps([
        {
            "desc": recv_desc,
            "timestamp": "now",
            "active": True,
            "range": [0, range_end],
            "internal": False,
        },
        {
            "desc": change_desc,
            "timestamp": "now",
            "active": True,
            "range": [0, range_end],
            "internal": True,
        },
    ])

    raw = run_bitcoin_cli(f"-rpcwallet={wallet}", "importdescriptors", payload)
    results = json.loads(raw)

    for idx, res in enumerate(results):
        label = "receiving (/0/*)" if idx == 0 else "change (/1/*)"
        if not res.get("success", False):
            raise RuntimeError(
                f"Failed to import {label}: {res.get('error', 'unknown error')}"
            )


# ---------------------------------------------------------------------------
# Input Helpers
# ---------------------------------------------------------------------------

def read_secret(prompt: str) -> str:
    """Read a secret via getpass when interactive, or stdin when piped."""
    if sys.stdin.isatty():
        return getpass.getpass(prompt).strip()
    sys.stdout.write(prompt)
    sys.stdout.flush()
    return sys.stdin.readline().strip()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__.strip())
        sys.exit(0)

    print_only = sys.argv[1] == "--print-only"
    wallet = None if print_only else sys.argv[1]
    derivation_path = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_DERIVATION

    if not derivation_path.startswith("m/"):
        print("ERROR: Derivation path must start with 'm/' (e.g. m/84'/0'/0').", file=sys.stderr)
        sys.exit(1)

    try:
        range_end = int(sys.argv[3]) if len(sys.argv) > 3 else DEFAULT_RANGE_END
        if range_end < 0:
            raise ValueError
    except ValueError:
        print("ERROR: range_end must be a non-negative integer.", file=sys.stderr)
        sys.exit(1)

    print("\nEnter your BIP-39 seed phrase (12 or 24 words, space-separated).")
    print("Input is hidden as you type. Press Enter when finished.\n")

    phrase = read_secret("  Seed phrase: ")
    if not phrase:
        print("ERROR: No seed phrase entered.", file=sys.stderr)
        sys.exit(1)

    use_passphrase = input("  Do you have a BIP-39 passphrase? [y/N]: ").strip().lower()
    passphrase = ""
    if use_passphrase in ("y", "yes"):
        passphrase = read_secret("  Passphrase: ")

    print("\n  Validating seed phrase and deriving checksummed xprv descriptors...")
    try:
        seed_bytes = get_seed(phrase, passphrase)
        xprv = derive_xprv(seed_bytes, derivation_path)
        fingerprint = get_root_fingerprint(seed_bytes)
        output_type = infer_output_type(derivation_path)
        recv_final, change_final = build_descriptors(
            fingerprint, derivation_path, xprv, output_type
        )
    except Exception as exc:
        print(f"ERROR: Key derivation failed: {exc}", file=sys.stderr)
        sys.exit(1)

    print(f"  Master fingerprint: {fingerprint}")
    print(f"  Derivation path:    {derivation_path} ({output_type})")

    if print_only:
        payload_single_line = json.dumps([
            {
                "desc": recv_final,
                "timestamp": "now",
                "active": True,
                "range": [0, range_end],
                "internal": False,
            },
            {
                "desc": change_final,
                "timestamp": "now",
                "active": True,
                "range": [0, range_end],
                "internal": True,
            },
        ])
        print("\n=== GUI CONSOLE MODE (--print-only) ===")
        print("Paste this single command directly into Bitcoin Knots Console (Window -> Console)")
        print("with your blank target wallet selected in the top-right dropdown:\n")
        print(f"importdescriptors '{payload_single_line}'\n")
        return

    print(f"  Importing receiving + change descriptors into '{wallet}'...")
    import_descriptors(wallet, recv_final, change_final, range_end)

    print("\n✅ Success! Both receiving (/0/*) and change (/1/*) descriptors imported.")
    print(f"   Wallet:          {wallet}")
    print(f"   Derivation path: {derivation_path}")
    print(f"   Range:           0..{range_end}")
    print("\n   Next steps:")
    print(f'     1. Verify first address:  bitcoin-cli -rpcwallet="{wallet}" getnewaddress "" "bech32"')
    print("     2. Encrypt wallet in GUI: Settings -> Encrypt Wallet")
    print("     3. Clear terminal scrollback: reset\n")


if __name__ == "__main__":
    main()
