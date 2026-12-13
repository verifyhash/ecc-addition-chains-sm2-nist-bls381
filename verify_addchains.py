#!/usr/bin/env python3
"""
Standalone zero-dependency verifier for VerifyHash's constant-time addition chains:
  1. bls12_381_fp_pm11o16_376s_64m.acc  (440 ops = 376S + 64M, BLS12-381 Fp (p - 11) / 16)
  2. sm2p256v1_scalar_inv_255s_35m.acc  (290 ops = 255S + 35M, SM2 sm2p256v1 n - 2)
  3. secp192r1_scalar_inv_191s_28m.acc  (219 ops = 191S + 28M, NIST P-192 secp192r1 n - 2)
  4. secp224r1_scalar_inv_222s_30m.acc  (252 ops = 222S + 30M, NIST P-224 secp224r1 n - 2)
  5. secp521r1_scalar_inv_517s_48m.acc  (565 ops = 517S + 48M, NIST P-521 secp521r1 n - 2)

Verifies every .acc schedule and every *_steps.txt index file starting strictly from {1},
confirms exact (S, M) counts, peak live registers, algebraic identities, and 100/100 random
modular exponentiations per chain (500/500 total), plus negative mutation controls.
"""
import random
import re
from pathlib import Path

P_BLS12_381 = 0x1a0111ea397fe69a4b1ba7b6434bacd764774b84f38512bf6730d2a0f6b0f6241eabfffeb153ffffb9feffffffffaaab
N_SM2P256V1 = 0xFFFFFFFEFFFFFFFFFFFFFFFFFFFFFFFF7203DF6B21C6052B53BBF40939D54123
N_SECP192R1 = 0xFFFFFFFFFFFFFFFFFFFFFFFF99DEF836146BC9B1B4D22831
N_SECP224R1 = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFF16A2E0B8F03E13DD29455C5C2A3D
N_SECP521R1 = 0x01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409

assert (P_BLS12_381 - 11) % 16 == 0, "BLS12-381 p != 11 (mod 16)"

TARGETS = [
    ("BLS12-381 Fp (p - 11) / 16", "bls12_381_fp_pm11o16_376s_64m.acc", "bls12_381_fp_pm11o16_steps.txt", P_BLS12_381, (P_BLS12_381 - 11) // 16, 376, 64, "pm11o16"),
    ("SM2 sm2p256v1 n - 2",        "sm2p256v1_scalar_inv_255s_35m.acc", "sm2p256v1_scalar_inv_steps.txt", N_SM2P256V1, N_SM2P256V1 - 2,          255, 35, "inv"),
    ("NIST P-192 secp192r1 n - 2", "secp192r1_scalar_inv_191s_28m.acc", "secp192r1_scalar_inv_steps.txt", N_SECP192R1, N_SECP192R1 - 2,          191, 28, "inv"),
    ("NIST P-224 secp224r1 n - 2", "secp224r1_scalar_inv_222s_30m.acc", "secp224r1_scalar_inv_steps.txt", N_SECP224R1, N_SECP224R1 - 2,          222, 30, "inv"),
    ("NIST P-521 secp521r1 n - 2", "secp521r1_scalar_inv_517s_48m.acc", "secp521r1_scalar_inv_steps.txt", N_SECP521R1, N_SECP521R1 - 2,          517, 48, "inv"),
]


def parse_acc(path: Path):
    cur_var = {"x": "x"}
    ssa_ops = []
    ssa_val = {"x": 1}
    n_sq = n_mul = step_id = 0
    last_dst = "x"

    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("//", 1)[0].split("#", 1)[0].strip()
        if not line:
            continue

        m = re.match(r"^return\s+(\w+)$", line)
        if m:
            last_dst = cur_var[m.group(1)]
            continue

        m = re.match(r"^(\w+)\s*=\s*double\((\w+)\)$", line)
        if m:
            dst, src = m.group(1), m.group(2)
            s_src = cur_var[src]
            step_id += 1
            s_dst = f"r{step_id}"
            ssa_ops.append((s_dst, s_src, s_src))
            ssa_val[s_dst] = ssa_val[s_src] * 2
            cur_var[dst] = s_dst
            last_dst = s_dst
            n_sq += 1
            continue

        m = re.match(r"^(?:(\w+)\s*=\s*|return\s+)shift\((\w+),\s*(\d+)\)$", line)
        if m:
            dst = m.group(1) or "__ret__"
            src, k = m.group(2), int(m.group(3))
            s_cur = cur_var[src]
            for _ in range(k):
                step_id += 1
                s_dst = f"r{step_id}"
                ssa_ops.append((s_dst, s_cur, s_cur))
                ssa_val[s_dst] = ssa_val[s_cur] * 2
                s_cur = s_dst
                n_sq += 1
            cur_var[dst] = s_cur
            last_dst = s_cur
            continue

        m = re.match(r"^(?:(\w+)\s*=\s*|return\s+)add\(shift\((\w+),\s*(\d+)\),\s*(\w+)\)$", line)
        if m:
            dst = m.group(1) or "__ret__"
            src, k, b = m.group(2), int(m.group(3)), m.group(4)
            s_cur = cur_var[src]
            for _ in range(k):
                step_id += 1
                s_dst = f"r{step_id}"
                ssa_ops.append((s_dst, s_cur, s_cur))
                ssa_val[s_dst] = ssa_val[s_cur] * 2
                s_cur = s_dst
                n_sq += 1
            sb = cur_var[b]
            step_id += 1
            s_dst = f"r{step_id}"
            ssa_ops.append((s_dst, s_cur, sb))
            ssa_val[s_dst] = ssa_val[s_cur] + ssa_val[sb]
            cur_var[dst] = s_dst
            last_dst = s_dst
            if s_cur == sb:
                n_sq += 1
            else:
                n_mul += 1
            continue

        m = re.match(r"^(?:(\w+)\s*=\s*|return\s+)add\((\w+),\s*(\w+)\)$", line)
        if m:
            dst = m.group(1) or "__ret__"
            a, b = m.group(2), m.group(3)
            sa, sb = cur_var[a], cur_var[b]
            step_id += 1
            s_dst = f"r{step_id}"
            ssa_ops.append((s_dst, sa, sb))
            ssa_val[s_dst] = ssa_val[sa] + ssa_val[sb]
            cur_var[dst] = s_dst
            last_dst = s_dst
            if sa == sb:
                n_sq += 1
            else:
                n_mul += 1
            continue

        raise ValueError(f"Unrecognized line in {path.name}: {line}")

    return ssa_ops, ssa_val, last_dst, n_sq, n_mul


def peak_live_regs(ops, final_var, input_var="x"):
    last_use = {final_var: len(ops)}
    for i, (dst, a, b) in enumerate(ops):
        last_use[a] = i
        last_use[b] = i

    live = {input_var}
    peak_ssa = 1
    peak_inplace = 1
    for i, (dst, a, b) in enumerate(ops):
        peak_ssa = max(peak_ssa, len(live | {dst}))
        dying = (last_use.get(a, -1) == i) or (last_use.get(b, -1) == i)
        peak_inplace = max(peak_inplace, len(live) + (0 if dying else 1))
        live.add(dst)
        for v in list(live):
            if last_use.get(v, -1) <= i:
                live.discard(v)
    return peak_inplace, peak_ssa


def verify_steps_txt(path: Path, expected_target: int, expected_s: int, expected_m: int):
    vals = [1]
    n_sq = n_mul = 0
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        parts = line.split()
        step_idx, i, j = int(parts[0]), int(parts[1]), int(parts[2])
        assert step_idx == len(vals), f"Non-sequential step {step_idx} != {len(vals)}"
        assert 0 <= i < step_idx and 0 <= j < step_idx, f"Out-of-range indices ({i}, {j}) at step {step_idx}"
        vals.append(vals[i] + vals[j])
        if i == j:
            n_sq += 1
        else:
            n_mul += 1
    assert vals[-1] == expected_target, f"{path.name}: final value mismatch"
    assert n_sq == expected_s and n_mul == expected_m, f"{path.name}: op count {n_sq}S+{n_mul}M != {expected_s}S+{expected_m}M"
    return vals


def eval_chain_mod(ops, final_var, x: int, mod: int) -> int:
    vals = {"x": x}
    for dst, a, b in ops:
        vals[dst] = (vals[a] * vals[b]) % mod
    return vals[final_var]


def main():
    base_dir = Path(__file__).resolve().parent
    rng = random.Random(20261213)
    total_mod_checks = 0

    for label, acc_name, steps_name, mod, expected_exp, exp_s, exp_m, kind in TARGETS:
        acc_path = base_dir / acc_name
        steps_path = base_dir / steps_name

        ops, ssa_val, final_var, n_sq, n_mul = parse_acc(acc_path)
        assert ssa_val[final_var] == expected_exp, f"{acc_name}: target mismatch"
        assert n_sq == exp_s and n_mul == exp_m, f"{acc_name}: got {n_sq}S+{n_mul}M, expected {exp_s}S+{exp_m}M"

        p_in, p_ssa = peak_live_regs(ops, final_var)
        step_vals = verify_steps_txt(steps_path, expected_exp, exp_s, exp_m)
        assert len(step_vals) - 1 == len(ops), f"{steps_name}: length mismatch against {acc_name}"

        # 100 random modular exponentiation checks starting strictly from x^1
        for _ in range(100):
            x = rng.randrange(2, mod - 1)
            y = eval_chain_mod(ops, final_var, x, mod)
            assert y == pow(x, expected_exp, mod), f"{acc_name}: modexp mismatch"
            if kind == "inv":
                assert (x * y) % mod == 1, f"{acc_name}: inverse identity failed"
            elif kind == "pm11o16":
                assert (pow(y, 16, mod) * pow(x, 11, mod)) % mod == x, f"{acc_name}: (p-11)/16 identity failed"
            total_mod_checks += 1

        # Negative mutation control: perturb last step and confirm mismatch is detected
        bad_ops = list(ops)
        dst_last, a_last, b_last = bad_ops[-1]
        alt_b = "r1" if b_last == "x" else "x"
        bad_ops[-1] = (dst_last, a_last, alt_b)
        bad_x = 3
        assert eval_chain_mod(bad_ops, final_var, bad_x, mod) != pow(bad_x, expected_exp, mod), (
            f"{acc_name}: mutation control failed to detect corruption"
        )

        limbs = (mod.bit_length() + 63) // 64
        b_per_elem = limbs * 8
        print(
            f"[PASS 100/100] {label:<28} | {n_sq+n_mul:3d} ops = {n_sq:3d}S + {n_mul:2d}M "
            f"| 0.80={0.8*n_sq+n_mul:6.2f} | 0.92={0.92*n_sq+n_mul:6.2f} "
            f"| regs: {p_in:2d} in-place ({p_in*b_per_elem:4d} B) / {p_ssa:2d} SSA"
        )

    print(
        f"\n[VERIFY PASS] ALL 5 ADDITION CHAINS VERIFIED "
        f"({total_mod_checks}/{total_mod_checks} modular checks + algebraic identities + 5/5 mutation controls)."
    )


if __name__ == "__main__":
    main()
