# Constant-Time Addition Chains for BLS12-381 `(p - 11)/16`, SM2 (`sm2p256v1`), and NIST P-192 / P-224 / P-521 Scalar Inversion

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25151653.svg)](https://doi.org/10.5281/zenodo.25151653)

Author: **VerifyHash** (<https://verifyhash.com>)  
Date: 2026

Verified, constant-time addition chains (`.acc` schedules and 0-indexed `*_steps.txt` step sequences) with a standalone zero-dependency Python verifier for five elliptic-curve exponentiations:

1. **BLS12-381 $\mathbb{F}_p$ exponent $(p - 11) / 16$** (Hash-to-G2 $\mathbb{F}_{p^2}$ square-root / `sqrt_ratio` helper; RFC 9380)
2. **SM2 (`sm2p256v1`) scalar inversion $n - 2$** (GB/T 32918.5-2017 / ISO/IEC 14888-3)
3. **NIST P-192 (`secp192r1`) scalar inversion $n - 2$** (SEC 2 / FIPS 186-4)
4. **NIST P-224 (`secp224r1`) scalar inversion $n - 2$** (SEC 2 / FIPS 186-5)
5. **NIST P-521 (`secp521r1`) scalar inversion $n - 2$** (SEC 2 / FIPS 186-5) — included as an MIT-licensed VerifyHash chain improving on `mmcloughlin/addchain` v0.4.0 (`583 → 565`); see prior-art note below crediting Brian Smith's shorter `563`-step chain on `additionchains.com`.

## Mathematical Constants & Identities

All target exponents are exact integers derived directly from the standard prime moduli and group orders:

```text
BLS12-381 p       = 0x1a0111ea397fe69a4b1ba7b6434bacd764774b84f38512bf6730d2a0f6b0f6241eabfffeb153ffffb9feffffffffaaab
(p - 11) / 16     = 0x01a0111ea397fe69a4b1ba7b6434bacd764774b84f38512bf6730d2a0f6b0f6241eabfffeb153ffffb9feffffffffaaa

SM2 n             = 0xfffffffeffffffffffffffffffffffff7203df6b21c6052b53bbf40939d54123
n - 2             = 0xfffffffeffffffffffffffffffffffff7203df6b21c6052b53bbf40939d54121

NIST P-192 n      = 0xffffffffffffffffffffffff99def836146bc9b1b4d22831
n - 2             = 0xffffffffffffffffffffffff99def836146bc9b1b4d2282f

NIST P-224 n      = 0xffffffffffffffffffffffffffff16a2e0b8f03e13dd29455c5c2a3d
n - 2             = 0xffffffffffffffffffffffffffff16a2e0b8f03e13dd29455c5c2a3b

NIST P-521 n      = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
n - 2             = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386407
```

- **Scalar inversion ($n - 2$):** Because each group order $n$ is prime, Fermat's Little Theorem gives $x^{n-2} \equiv x^{-1} \pmod{n}$ for every nonzero scalar $x \in \mathbb{F}_n^\times$, providing branch-free, constant-time inversion using only squarings (`S`) and multiplications (`M`).
- **BLS12-381 $(p - 11)/16$:** Since $p \equiv 11 \pmod{16}$, the quotient $e = (p - 11)/16$ is an exact 377-bit integer satisfying $(x^e)^{16} \cdot x^{11} \equiv x^p \equiv x \pmod{p}$ for all $x \in \mathbb{F}_p$. In $\mathbb{F}_{p^2} = \mathbb{F}_p[u]/(u^2 + 1)$ (where $p^2 \equiv 9 \pmod{16}$), raising an $\mathbb{F}_{p^2}$ element to this base-field-size exponent $(p - 11)/16$ is the main exponentiation step inside RFC 9380 `sqrt_ratio` / Hash-to-G2 implementations (e.g., Botan's `pow_p_minus_11_over_16` inside `pow_p2_minus_9_over_16`).

## Summary vs. `mmcloughlin/addchain` v0.4.0 and Prior Art

The first four chains strictly improve on [`mmcloughlin/addchain`](https://github.com/mmcloughlin/addchain) v0.4.0 (`addchain search`, default settings), and none of those four exponents has a shorter chain listed on [`additionchains.com`](https://additionchains.com/LargeChains.html) at the time of release.

### Primary Record-Improving Chains (4 Exponents)

| Exponent | `addchain` v0.4.0 | **VerifyHash Chain** | **Delta (`Total`, `S`, `M`)** | `0.80S + M` | `0.92S + M` | Peak Live Regs *(In-Place / SSA)* |
|---|---|---|---:|---:|---:|---:|
| **BLS12-381 $\mathbb{F}_p$ `(p - 11)/16`** | `446` (`372S + 74M`) | **`440` (`376S + 64M`)** | **`-6`** (`+4S, -10M`) | **364.80** *(vs 371.60)* | **409.92** *(vs 416.24)* | **14 / 15** *(672 B)* |
| **SM2 `sm2p256v1` `n - 2`** | `294` (`253S + 41M`) | **`290` (`255S + 35M`)** | **`-4`** (`+2S, -6M`) | **239.00** *(vs 243.40)* | **269.60** *(vs 273.76)* | **9 / 10** *(288 B)* |
| **NIST P-192 `secp192r1` `n - 2`** | `221` (`188S + 33M`) | **`219` (`191S + 28M`)** | **`-2`** (`+3S, -5M`) | **180.80** *(vs 183.40)* | **203.72** *(vs 205.96)* | **7 / 8** *(168 B)* |
| **NIST P-224 `secp224r1` `n - 2`** | `255` (`221S + 34M`) | **`252` (`222S + 30M`)** | **`-3`** (`+1S, -4M`) | **207.60** *(vs 210.80)* | **234.24** *(vs 237.32)* | **8 / 9** *(256 B)* |

Each of the four chains trades `1–4` additional squarings for `4–10` fewer multiplications, so it has lower cost whenever a squaring costs less than `1.67`–`4.0` multiplications (in finite-field implementations a squaring is always at most one multiplication, typically `0.65M–0.92M`). For BLS12-381 `(p - 11)/16`, [`randombit/botan`](https://github.com/randombit/botan/blob/master/src/lib/math/bls12_381/bls12_381_fp2.cpp) (`pow_p_minus_11_over_16`) ships the `addchain` v0.4.0 chain of `446` ops (`372S + 74M`, `0.80S + M = 371.60`), so the `440`-op chain saves `6` total ops (`+4S, -10M`) and `10` $\mathbb{F}_{p^2}$ multiplications.

### Companion Chain: NIST P-521 (`secp521r1`) Scalar Inversion (`n - 2`)

| Exponent | `addchain` v0.4.0 | **VerifyHash Chain** | **Prior Shortest Published** | `0.80S + M` | `0.92S + M` | Peak Live Regs *(In-Place / SSA)* |
|---|---|---|---|---:|---:|---:|
| **NIST P-521 `secp521r1` `n - 2`** | `583` (`516S + 67M`) | **`565` (`517S + 48M`)** | **Brian Smith `563` (`516S + 47M`)** | **461.60** *(vs `addchain` 479.80; Smith 459.80)* | **523.64** *(vs `addchain` 541.72; Smith 521.72)* | **19 / 20** *(1,368 B)* |

**Explicit prior-art attribution:** On 22 November 2026, Brian Smith published a shorter **`563`-step** (`516S + 47M`, `0.80S + M = 459.80`) addition chain for NIST P-521 scalar inversion on Neill Clift's [`additionchains.com/LargeChains.html`](https://additionchains.com/LargeChains.html) (`p521-scalar-inverse-563.txt`), which is 2 operations shorter than VerifyHash's `565`-step chain. VerifyHash's `565`-step chain (`517S + 48M`, saving `18` ops and `19` multiplications over `addchain` v0.4.0's `583`-step chain) is included in this repository under the MIT license as an original, independently verified schedule.

### Related Published Chains & Optimality Scope

- None of the five chain lengths in this release is proved optimal.
- For other BLS12-381 base- and scalar-field exponents (`p - 2`, `(p - 3)/4`, `(p + 1)/4`, `r - 2`, `(t - 1)/2`), see [`verifyhash/bls12-381-addition-chains`](https://github.com/verifyhash/bls12-381-addition-chains) (`doi:10.5281/zenodo.25039706`) and Neill Clift's [`additionchains.com/LargeChains.html`](https://additionchains.com/LargeChains.html), which documents parameter-polynomial chains achieving `418`, `416`, `415`, `277`, and `243` steps for those exponents.
- For NIST P-192 / P-521 *base-field* inversions (`p - 2`) and NIST P-256 / P-384 / Curve25519 / secp256k1 / Ed448 scalar inversions, see [`additionchains.com/LargeChains.html`](https://additionchains.com/LargeChains.html) and Brian Smith's [ECC Inversion Addition Chains](https://briansmith.org/ecc-inversion-addition-chains-01).

## Files Included

- `bls12_381_fp_pm11o16_376s_64m.acc` & `bls12_381_fp_pm11o16_steps.txt` — BLS12-381 $\mathbb{F}_p$ `(p - 11)/16` (`440 = 376S + 64M`)
- `sm2p256v1_scalar_inv_255s_35m.acc` & `sm2p256v1_scalar_inv_steps.txt` — SM2 `sm2p256v1` `n - 2` (`290 = 255S + 35M`)
- `secp192r1_scalar_inv_191s_28m.acc` & `secp192r1_scalar_inv_steps.txt` — NIST P-192 `secp192r1` `n - 2` (`219 = 191S + 28M`)
- `secp224r1_scalar_inv_222s_30m.acc` & `secp224r1_scalar_inv_steps.txt` — NIST P-224 `secp224r1` `n - 2` (`252 = 222S + 30M`)
- `secp521r1_scalar_inv_517s_48m.acc` & `secp521r1_scalar_inv_steps.txt` — NIST P-521 `secp521r1` `n - 2` (`565 = 517S + 48M`)
- `verify_addchains.py` — standalone zero-dependency verifier (Python 3 standard library only)
- `SHA256SUMS` — SHA-256 checksums of all public release files

## Quick Verification

```bash
python3 verify_addchains.py
sha256sum -c SHA256SUMS
```

`verify_addchains.py` parses every `.acc` schedule and every `*_steps.txt` index file starting strictly from `{1}`, confirms exact exponent equality, exact `(S, M)` counts, and peak live registers, runs **100/100** random modular exponentiation checks per chain (`500/500` total) including $x \cdot x^{n-2} \equiv 1 \pmod n$ and $(x^{(p-11)/16})^{16} x^{11} \equiv x \pmod p$, and executes `5/5` negative mutation controls.

## License

MIT License — free for use in cryptographic libraries with attribution.

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-13T11:00:09Z`
- **Strongest Prior Published Record Checked:** mmcloughlin/addchain v0.4.0 (`addchain search`, re-run locally): SM2 n-2 = 294 (253S+41M, also shipped in emmansun/gmsm); P-192 n-2 = 221; P-224 n-2 = 255; BLS12-381 (p-11)/16 = 446 (372S+74M; README says Botan ships this chain). additionchains.com lists no entry for any of these four exponents. For the companion P-521 n-2 chain, the best prior result is Brian Smith's 563-step chain (516S+47M), 22 Nov 2026, on additionchains.com/LargeChains.html. It beats the bundle's 565, and README discloses this explicitly.
- **Live External Sources Checked:**
  - https://additionchains.com/LargeChains.html (updated 12 Dec 2026; scalar table lists only P-256/Curve25519/secp256k1/P-384/Ed448/P-521; no SM2, P-192 n, P-224 n, or BLS12-381 (p-11)/16 entry)
  - https://additionchains.com/LargeChains/additional-exponents.csv (41 rows; BLS12-381 entries only p-2, (p-3)/4, (p+1)/4, r-2, (t-1)/2, inverse 5th/7th power maps; no (p-11)/16)
  - https://briansmith.org/ecc-inversion-addition-chains-01 (secp256k1, P-256, P-384, Curve25519 only; no SM2/P-192/P-224 scalar)
  - https://github.com/mmcloughlin/addchain (v0.4.0 run locally: SM2 n-2 = 294, P-192 n-2 = 221, P-224 n-2 = 255, BLS12-381 (p-11)/16 = 446, P-521 n-2 = 583; all match README)
  - https://github.com/emmansun/gmsm/blob/main/internal/sm2ec/p256_asm_ord.go (SM2 order inverse: addchain v0.4.0 chain, 253S + 41M = 294)
  - https://github.com/openssl/openssl/blob/master/crypto/ec/ecp_sm2p256.c (uses binary inversion, not an addition chain)
  - https://eprint.iacr.org/2019/403 (Wahby–Boneh BLS12-381 hash-to-curve; no (p-11)/16 chain length)
  - https://eprint.iacr.org/2025/1387 (BLS12 final-exponentiation chains, not comparable)
<!-- VERIFYHASH_PRIOR_ART_END -->
