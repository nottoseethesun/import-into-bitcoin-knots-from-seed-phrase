# Importing a BIP-39 Seed Phrase into Bitcoin Knots (BLAKE2b)

![Manwë at the Fall of Númenor (from the book by JRR Tolkien, "The Silmarillion", chapter "Akallabêth"). Manwë, King of the Valar, is so free of evil that he can't understand it. For thousands of years he has held the Númenóreans to the Ban, which forbids them to sail west. When Ar-Pharazôn's fleet lands on Aman anyway, Manwë doesn't strike them himself. From his mountain, Taniquetil, he calls on Ilúvatar, and the Valar give up their rule of the world. Eru then sinks Númenor and makes the world round. In Quenya, the tongue of Valinor, built from the words Tolkien left: Manwë i atalantessë Númenórëo, i nyarnassë "Atalantë" (Akallabêth) mi Tolkieno parma "Silmarillion". Manwë, aran Valaron, ná lehta ulcullo, ar epetai lá polë hanya ulco. Ter rimbë yéni tíras i Axan, ya váquetë i Núnatanin ciryasta númenna. Ananta Tar-Calion (Ar-Pharazôn) ar ciryaryar tulir Amanna, ar Manwë lá nahta te máryanen. I orontello Taniquetil yalis Ilúvatar, ar i Valar hehtar túrenta Ardo. Tá Eru núta Númenórë nu ëar, ar carë Arda corna.](./assets/Manwe-at-the-Fall-of-Numenor.jpg)

_Manwë at the Fall of Númenor (from the book by JRR Tolkien, "The Silmarillion", chapter "Akallabêth"). Manwë, King of the Valar, is so free of evil that he can't understand it. For thousands of years he has held the Númenóreans to the Ban, which forbids them to sail west. When Ar-Pharazôn's fleet lands on Aman anyway, Manwë doesn't strike them himself. From his mountain, Taniquetil, he calls on Ilúvatar, and the Valar give up their rule of the world. Eru then sinks Númenor and makes the world round._

_In Quenya, the tongue of Valinor, built from the words Tolkien left: Manwë i atalantessë Númenórëo, i nyarnassë "Atalantë" (Akallabêth) mi Tolkieno parma "Silmarillion". Manwë, aran Valaron, ná lehta ulcullo, ar epetai lá polë hanya ulco. Ter rimbë yéni tíras i Axan, ya váquetë i Núnatanin ciryasta númenna. Ananta Tar-Calion (Ar-Pharazôn) ar ciryaryar tulir Amanna, ar Manwë lá nahta te máryanen. I orontello Taniquetil yalis Ilúvatar, ar i Valar hehtar túrenta Ardo. Tá Eru núta Númenórë nu ëar, ar carë Arda corna._

[Listen to the caption in Quenya, the tongue of Valinor](https://nottoseethesun.github.io/import-into-bitcoin-knots-from-seed-phrase/)

## Overview

Bitcoin Knots does not directly support seed phrases: it cannot generate a BIP-39 seed phrase (the 12 or 24 words that many other wallets use as a backup), and it cannot restore a wallet from one. It can, however, import *descriptors*, which describe a wallet's keys and the addresses made from them.

The aim of this project is to make it easy to use a seed-phrase-based wallet with Bitcoin Knots. Its script, `import_from_seed.py`, turns a seed phrase into descriptors and imports them into a blank Bitcoin Knots wallet. That wallet then holds the same keys as the seed phrase, so the phrase serves as its backup.

Below is a complete, offline-first workflow for generating a fresh 24-word BIP-39 seed phrase in **Sparrow Wallet** and importing both the **receiving (`/0/*`)** and **change (`/1/*`)** private descriptors—with valid BIP-380 `xprv` checksums—into your **Bitcoin Knots (BLAKE2b)** wallet via `import_from_seed.py`.

---

## Table of Contents

- [Disclaimer](#disclaimer)
- [1. Prerequisites & System Dependencies (Complete While Online)](#1-prerequisites--system-dependencies-complete-while-online)
  - [1.1 Install `python3-venv` (Ubuntu / Pop!_OS)](#11-install-python3-venv-ubuntu--pop_os)
  - [1.2 Install Bitcoin Knots](#12-install-bitcoin-knots)
  - [1.3 Choose Your Import Method (Option A or B)](#13-choose-your-import-method-option-a-or-b)
  - [1.4 Create the Python Project & Install `bip-utils`](#14-create-the-python-project--install-bip-utils)
  - [1.5 Run a 1-Second Sanity Check (Dummy Test Vector)](#15-run-a-1-second-sanity-check-dummy-test-vector)
  - [1.6 Create a Blank Descriptor Wallet in Bitcoin Knots](#16-create-a-blank-descriptor-wallet-in-bitcoin-knots)
- [2. Generate Your 24-Word Seed Phrase Offline in Sparrow](#2-generate-your-24-word-seed-phrase-offline-in-sparrow)
- [3. Import the Seed Phrase into Bitcoin Knots](#3-import-the-seed-phrase-into-bitcoin-knots)
  - [Option A: Automated Import via `bitcoin-cli`](#option-a-automated-import-via-bitcoin-cli)
  - [Option B: Manual GUI Console Mode (`--print-only`)](#option-b-manual-gui-console-mode---print-only)
- [4. Final Verification & Lockdown](#4-final-verification--lockdown)
- [5. End-to-End Checklist](#5-end-to-end-checklist)
- [License](#license)

---

## Disclaimer

This software is provided "as is", without warranty of any kind. It has not been formally audited and may contain bugs or vulnerabilities. Bitcoin transactions are irreversible, so funds that are stolen or sent to the wrong address cannot be recovered. Do not use this software with funds you cannot afford to lose.

You alone are responsible for keeping your seed phrase secret and safe, and for confirming that your Bitcoin Knots wallet's first address matches Sparrow's ([step 4](#4-final-verification--lockdown)) before you send funds to it. The author is not liable for any loss of funds arising from the use of this software.

---

## 1. Prerequisites & System Dependencies (Complete While Online)

Complete all setup steps below **before** disconnecting from the internet or generating any seed phrase.

### 1.1 Install `python3-venv` (Ubuntu / Pop!_OS)
Ensure `python3-venv` is installed so you can create an isolated Python virtual environment without modifying system Python packages:

```bash
sudo apt update && sudo apt install -y python3-venv
```

### 1.2 Install Bitcoin Knots
> **CRITICAL WARNING:** Do **NOT** run `sudo apt install bitcoind`. That installs standard **Bitcoin Core** from Ubuntu's repositories and can conflict with or overwrite your **Bitcoin BLAKE2b** software. Use only the `bitcoin-qt` and `bitcoin-cli` binaries that came with your Bitcoin BLAKE2b release.

Bitcoin Knots may be installed, with variation depending on your choice of either Option A or Option B below in [Section 1.3](#13-choose-your-import-method-option-a-or-b), from <https://github.com/bitcoinknots/bitcoin>, and it is suggested to perform a Social Verification of that resource by doing a smoke-check for any problems that may be announced here: <https://x.com/BitcoinKnots>.

### 1.3 Choose Your Import Method (Option A or B)
Now that Bitcoin Knots is installed, decide how `import_from_seed.py` will talk to your Bitcoin Knots node in Step 3:

| Method | Best For | How It Works |
| :--- | :--- | :--- |
| **Option A: Automated RPC Import** *(Default)* | Users running `bitcoind` or Bitcoin Knots GUI with `server=1` enabled in `bitcoin.conf` | `import_from_seed.py` computes the BIP-380 `xprv` checksums locally and imports both descriptors via `bitcoin-cli` automatically. |
| **Option B: Manual GUI Console (`--print-only`)** | Users running the Bitcoin Knots GUI **without** `server=1` / `bitcoin-cli` configured | `import_from_seed.py` computes the BIP-380 `xprv` checksums locally and prints one ready-to-paste `importdescriptors` command for **Window -> Console**. |

*(Note: `import_from_seed.py` computes exact BIP-380 private-key checksums natively in Python rather than calling `getdescriptorinfo`, because Bitcoin Core/Knots strips `xprv` to `xpub` during `getdescriptorinfo`.)*

Run these checks to see which option your installation supports:

1. Confirm your BLAKE2b `bitcoin-cli` binary works:
   ```bash
   which bitcoin-cli
   bitcoin-cli --version
   ```
   *(If your binaries are in a custom folder not on `$PATH`, note the full path—e.g., `/opt/bitcoin-blake2b/bin/bitcoin-cli`).*
   * **If it works,** you can use **Option A**: go on to check 2.
   * **If it doesn't,** use **Option B**, which needs no `bitcoin.conf` edits or `bitcoin-cli` path configuration—skip straight to Step 1.4.
2. **Option A only:** Ensure `server=1` is present in your BLAKE2b `bitcoin.conf` file (and restart the GUI if you just added it). If you'd rather not enable `server=1`, use **Option B** instead.

### 1.4 Create the Python Project & Install `bip-utils`
Create your project directory in `~/code`, initialize a virtual environment, and install `bip-utils` (the **only** third-party Python dependency required):

```bash
mkdir -p ~/code/import-into-bitcoin-knots-from-seed-phrase
cd ~/code/import-into-bitcoin-knots-from-seed-phrase
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install bip-utils
```

Place `import_from_seed.py` inside `~/code/import-into-bitcoin-knots-from-seed-phrase/import_from_seed.py` and make it executable:

```bash
chmod +x import_from_seed.py
```

### 1.5 Run a 1-Second Sanity Check (Dummy Test Vector)
Verify that `bip-utils` imports cleanly and computes the exact standard BIP-32 master fingerprint (`73c5da0a`) and BIP-380 `xprv` checksums on the public dummy seed phrase (`abandon ... about`):

```bash
printf "abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about\nN\n" \
  | .venv/bin/python import_from_seed.py --print-only
```

Confirm the output includes **`Master fingerprint: 73c5da0a`** and a ready-to-paste `importdescriptors '...'` command with `#checksum` endings attached to both `xprv` strings.

### 1.6 Create a Blank Descriptor Wallet in Bitcoin Knots
> **IMPORTANT:** Always pass `blank=true` (`false true "" false true`) so Bitcoin Knots does not generate random non-seed keys inside your wallet.

In the **Bitcoin Knots GUI Console** (**Window -> Console**), run:

```text
createwallet "xbt_blake2b_from_seed_phrase" false true "" false true
```
*(Skip this if you already created and loaded `xbt_blake2b_from_seed_phrase`).*

---

## 2. Generate Your 24-Word Seed Phrase Offline in Sparrow

1. **Disconnect from the internet:** Turn **Wi-Fi Off** (or enable **Airplane Mode**) and unplug any Ethernet cable.
2. **Secure your workspace:** Close unnecessary windows, verify screen sharing/remote desktop is off, and ensure no camera can see your screen.
3. **Create a temporary wallet in Sparrow:**
   * Open **Sparrow Wallet** -> **File -> New Wallet** -> name it `temp` -> **Create Wallet**.
   * Set **Policy Type** to **Single Signature** and **Script Type** to **Native SegWit (P2WPKH)**.
   * Click **New or Imported Software Wallet**.
4. **Generate & record the 24 words:**
   * Select **24 Words** and click **Generate New**.
   * **Write all 24 words down on paper** in exact numbered order (1–24). **Never photograph, screenshot, or paste them into a file.**
   * Click **Confirm Backup**, re-enter the words from your paper to verify the checksum, and click **Create Keystore -> Import Keystore -> Apply**.
5. **Save your first receiving addresses:**
   * Click **Addresses** in the left sidebar and save the **first receiving address** (`bc1q...`), plus the **next five** (recommended), so you can verify an exact match in Bitcoin Knots later.
6. **Delete the temporary wallet:**
   * Go to **File -> Delete Wallet** in Sparrow to wipe `temp`, then close Sparrow.

---

## 3. Import the Seed Phrase into Bitcoin Knots

Stay offline while running the script (the script makes zero external network calls).

### Option A: Automated Import via `bitcoin-cli`
Run the script from your project folder, targeting your blank wallet:

```bash
cd ~/code/import-into-bitcoin-knots-from-seed-phrase
.venv/bin/python import_from_seed.py xbt_blake2b_from_seed_phrase
```

*(If your BLAKE2b `bitcoin-cli` binary or data directory is in a custom location, specify them via environment variables)*:

```bash
BITCOIN_CLI=/path/to/bitcoin-cli BITCOIN_DATADIR=/path/to/blake2b_datadir \
  .venv/bin/python import_from_seed.py xbt_blake2b_from_seed_phrase
```

1. Type your 24 words separated by single spaces when prompted (input is hidden via `getpass`) and press **Enter**.
2. Answer **`N`** when asked for a BIP-39 passphrase (unless you intentionally added a 25th word in Sparrow).
3. Wait for **`✅ Success! Both receiving (/0/*) and change (/1/*) descriptors imported.`**

### Option B: Manual GUI Console Mode (`--print-only`)
If `server=1` is not enabled for `bitcoin-cli`, run:

```bash
cd ~/code/import-into-bitcoin-knots-from-seed-phrase
.venv/bin/python import_from_seed.py --print-only
```

1. Type your 24 words when prompted (input is hidden) and press **Enter**, then answer **`N`** for passphrase.
2. Confirm `xbt_blake2b_from_seed_phrase` is selected in the top-right **Wallet** dropdown of the **Bitcoin Knots GUI Console** (**Window -> Console**).
3. Copy the single `importdescriptors '...'` command printed by the script (it already includes valid BIP-380 checksums for both your `/0/*` receiving and `/1/*` change `xprv` descriptors) and run it in the console.
4. Confirm the output returns `"success": true` for both items.

---

## 4. Final Verification & Lockdown

1. **Verify Exact Address Match:**
   In the Bitcoin Knots GUI Console (or via `bitcoin-cli`), generate your first receiving address:
   ```text
   getnewaddress "" "bech32"
   ```
   Confirm that this exact `bc1q...` address matches the first receiving address you noted from Sparrow in Step 2.5.

2. **Encrypt Your Wallet:**
   In the Bitcoin Knots top menu, click **Settings -> Encrypt Wallet** and enter a strong passphrase. *(Bitcoin Knots will automatically close after encrypting; reopen it and confirm `xbt_blake2b_from_seed_phrase` loads cleanly).*

3. **Shred Any Files Holding Private Keys:**
   If you saved any private key or private-key-derived information to disk (for example under Option B, when preparing the `importdescriptors` command for the Bitcoin Knots console), shred each such file before you reconnect to the internet, replacing the example path with that file's path:
   ```bash
   shred -n 5 -u /path/to/saved-file.txt
   ```
   `shred` overwrites the file five times (`-n 5`; the default is three), and `-u` then deletes it. *(On SSDs and some file systems, `shred` cannot guarantee that every copy of the data is gone; see `man shred`.)*

4. **Wipe Terminal Scrollback & Reconnect:**
   ```bash
   reset
   ```
   You can now safely reconnect to the internet.

---

## 5. End-to-End Checklist

- [ ] 1. Installed `python3-venv` (did NOT install Ubuntu's `bitcoind` package)
- [ ] 2. Chose Option A (RPC) or Option B (GUI Console `--print-only`)
- [ ] 3. Created `~/code/import-into-bitcoin-knots-from-seed-phrase/.venv` and installed `bip-utils`
- [ ] 4. Ran dummy test vector and confirmed `Master fingerprint: 73c5da0a`
- [ ] 5. Created blank descriptor wallet (`xbt_blake2b_from_seed_phrase`) in Bitcoin Knots
- [ ] 6. Disconnected from internet
- [ ] 7. Generated 24 words offline in Sparrow, wrote on paper, noted first `bc1q...` address, deleted temp wallet
- [ ] 8. Imported both `/0/*` (receiving) and `/1/*` (change) `xprv` descriptors into Bitcoin Knots
- [ ] 9. Confirmed `getnewaddress "" "bech32"` matches Sparrow's first address
- [ ] 10. Encrypted wallet via **Settings -> Encrypt Wallet**, cleared terminal (`reset`), and reconnected
- [ ] 11. First test the new wallet with a very small amount and make sure you can send from it and receive to it.

---

## License

Licensed under the Apache License, Version 2.0. See [LICENSE](LICENSE) for the full text.
