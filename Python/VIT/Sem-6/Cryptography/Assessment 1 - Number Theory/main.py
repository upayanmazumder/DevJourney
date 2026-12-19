import random
import time
import tracemalloc

WINDOW_SIZE = 4


def check_modexp_input(e, n):
    if e < 0:
        raise ValueError("exponent must be non-negative")
    if n < 1:
        raise ValueError("modulus must be a positive integer")


def gcd_euclid(a, b, steps=None):
    a, b = abs(a), abs(b)
    while b:
        q, r = divmod(a, b)
        if steps is not None:
            steps.append((a, b, q, r))
        a, b = b, r
    return a


def extended_gcd(a, b):
    old_r, r = a, b
    old_x, x = 1, 0
    old_y, y = 0, 1
    while r:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_x, x = x, old_x - q * x
        old_y, y = y, old_y - q * y
    return old_r, old_x, old_y


def mod_inverse(a, n):
    if n < 2:
        raise ValueError("modulus must be at least 2")
    a %= n
    g, x, _ = extended_gcd(a, n)
    if g != 1:
        return None
    return x % n


def successive_squaring(a, e, n):
    check_modexp_input(e, n)
    if n == 1:
        return [], 0
    base = a % n
    powers = []
    for _ in range(max(e.bit_length(), 1)):
        powers.append(base)
        base = base * base % n
    result = 1
    for i, p in enumerate(powers):
        if (e >> i) & 1:
            result = result * p % n
    return powers, result


def square_and_multiply(a, e, n, trace=None):
    check_modexp_input(e, n)
    if n == 1:
        return 0
    base = a % n
    result = 1
    for bit in bin(e)[2:]:
        result = result * result % n
        squared = result
        if bit == "1":
            result = result * base % n
        if trace is not None:
            trace.append((bit, squared, result))
    return result


def iterative_modexp(a, e, n):
    check_modexp_input(e, n)
    if n == 1:
        return 0, 0
    result = 1
    base = a % n
    mults = 0
    while e > 0:
        if e & 1:
            result = result * base % n
            mults += 1
        e >>= 1
        if e:
            base = base * base % n
            mults += 1
    return result, mults


def sliding_window_modexp(a, e, n, k=WINDOW_SIZE):
    check_modexp_input(e, n)
    if n == 1:
        return 0, 0, 0
    if e == 0:
        return 1, 0, 0
    base = a % n
    size = 1 << (k - 1)
    table = [base] * size
    base_sq = base * base % n
    mults = 1
    for i in range(1, size):
        table[i] = table[i - 1] * base_sq % n
        mults += 1
    result = 1
    i = e.bit_length() - 1
    while i >= 0:
        if not (e >> i) & 1:
            result = result * result % n
            mults += 1
            i -= 1
        else:
            low = max(i - k + 1, 0)
            while not (e >> low) & 1:
                low += 1
            for _ in range(i - low + 1):
                result = result * result % n
                mults += 1
            window = (e >> low) & ((1 << (i - low + 1)) - 1)
            result = result * table[(window - 1) // 2] % n
            mults += 1
            i = low - 1
    return result, mults, size


def read_int(prompt):
    while True:
        try:
            return int(input(prompt).strip())
        except ValueError:
            print("Enter a valid integer.")


def read_modexp_input():
    while True:
        a = read_int("Enter base a: ")
        e = read_int("Enter exponent e (>= 0): ")
        n = read_int("Enter modulus n (>= 1): ")
        try:
            check_modexp_input(e, n)
            return a, e, n
        except ValueError as err:
            print("Invalid input:", err)


def measure_time(func, args, repeats):
    start = time.perf_counter()
    for _ in range(repeats):
        func(*args)
    return (time.perf_counter() - start) / repeats


def measure_peak_memory(func, args):
    tracemalloc.start()
    func(*args)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak


def show_gcd():
    a = read_int("Enter first integer: ")
    b = read_int("Enter second integer: ")
    steps = []
    g = gcd_euclid(a, b, steps)
    print()
    for x, y, q, r in steps:
        print(f"{x} = {q} * {y} + {r}")
    print(f"GCD({a}, {b}) = {g}")


def show_inverse():
    a = read_int("Enter integer a: ")
    n = read_int("Enter modulus n (>= 2): ")
    if n < 2:
        print("Modulus must be at least 2.")
        return
    r = a % n
    g, x, y = extended_gcd(r, n)
    print()
    print(f"a mod n = {r}")
    print(f"gcd({r}, {n}) = {g}")
    print(f"Bezout coefficients: x = {x}, y = {y}")
    print(f"{r}*({x}) + {n}*({y}) = {r * x + n * y}")
    inv = mod_inverse(a, n)
    if inv is None:
        print(f"No modular inverse exists because gcd({r}, {n}) != 1.")
    else:
        print(f"Modular inverse of {a} mod {n} = {inv}")
        print(f"Verification: ({a} * {inv}) mod {n} = {(a * inv) % n}")


def show_successive_squaring():
    a, e, n = read_modexp_input()
    powers, result = successive_squaring(a, e, n)
    print()
    if n == 1:
        print("Modulus is 1, so every result is 0.")
        print(f"Result: {a}^{e} mod {n} = 0")
        return
    print(f"Binary of e = {bin(e)[2:]}")
    print(f"{'i':<4}{'2^i':<8}{'a^(2^i) mod n':<24}{'bit of e'}")
    for i, p in enumerate(powers):
        print(f"{i:<4}{2 ** i:<8}{p:<24}{(e >> i) & 1}")
    chosen = [p for i, p in enumerate(powers) if (e >> i) & 1]
    if chosen:
        print("Terms multiplied:", " * ".join(str(p) for p in chosen))
    else:
        print("No bits set in e, result is 1 mod n.")
    print(f"Result: {a}^{e} mod {n} = {result}")
    print(f"Verification with built-in pow: {pow(a, e, n)}")


def show_square_and_multiply():
    a, e, n = read_modexp_input()
    trace = []
    result = square_and_multiply(a, e, n, trace)
    print()
    if n == 1:
        print("Modulus is 1, so every result is 0.")
    else:
        print(f"Binary of e = {bin(e)[2:]}")
        print(f"{'bit':<6}{'after square':<18}{'after multiply'}")
        for bit, sq, res in trace:
            print(f"{bit:<6}{sq:<18}{res}")
    print(f"Result: {a}^{e} mod {n} = {result}")
    print(f"Verification with built-in pow: {pow(a, e, n)}")


def show_comparison():
    choice = input("Use default 1024-bit sample? (y/n): ").strip().lower()
    if choice == "y":
        rng = random.Random(2026)
        n = rng.getrandbits(1024) | (1 << 1023) | 1
        a = rng.getrandbits(1000)
        e = rng.getrandbits(1024) | (1 << 1023)
        repeats = 100
        print(f"Sample: 1024-bit modulus, 1024-bit exponent, {repeats} timing runs")
    else:
        a, e, n = read_modexp_input()
        repeats = 2000
    r1, m1 = iterative_modexp(a, e, n)
    r2, m2, t2 = sliding_window_modexp(a, e, n)
    time1 = measure_time(iterative_modexp, (a, e, n), repeats)
    time2 = measure_time(sliding_window_modexp, (a, e, n), repeats)
    mem1 = measure_peak_memory(iterative_modexp, (a, e, n))
    mem2 = measure_peak_memory(sliding_window_modexp, (a, e, n))
    print()
    print(f"{'Metric':<28}{'Iterative (R-to-L)':<22}{'Sliding window (k=4)'}")
    print(f"{'Precomputed table entries':<28}{0:<22}{t2}")
    print(f"{'Modular multiplications':<28}{m1:<22}{m2}")
    print(f"{'Execution time (ms)':<28}{time1 * 1000:<22.4f}{time2 * 1000:.4f}")
    print(f"{'Peak memory (bytes)':<28}{mem1:<22}{mem2}")
    print(f"{'Same result as pow()':<28}{str(r1 == pow(a, e, n)):<22}{r2 == pow(a, e, n)}")
    print()
    print("Justification:")
    print("1. Iterative modular exponentiation keeps only result, base and e,")
    print("   so extra memory stays constant and no table is stored.")
    print("2. Sliding window needs a table of 2^(k-1) precomputed values and more")
    print("   code, which costs RAM and flash on a small wearable microcontroller.")
    print("3. Sliding window does fewer multiplications, so it is faster, but the")
    print("   saving is small compared with the extra memory it needs.")
    print("4. Wearable sensors have limited RAM, battery and CPU, so the memory-")
    print("   efficient iterative method is the most suitable choice on the sensor.")
    print("5. Sliding window is better on the hospital gateway, which has more")
    print("   memory and handles many sensors, where speed matters more.")


def run_tests():
    passed = 0
    total = 0

    def report(label, expected, got):
        nonlocal passed, total
        total += 1
        ok = expected == got
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  {label:<34} expected={expected}  got={got}")

    print("--- GCD ---")
    gcd_cases = [
        (48, 18, 6),
        (17, 5, 1),
        (0, 9, 9),
        (9, 0, 9),
        (0, 0, 0),
        (-24, 36, 12),
        (1071, 462, 21),
        (7, 7, 7),
    ]
    for a, b, exp in gcd_cases:
        report(f"gcd({a}, {b})", exp, gcd_euclid(a, b))

    print("--- Modular inverse ---")
    inv_cases = [
        (3, 11, 4),
        (10, 17, 12),
        (6, 9, None),
        (1, 2, 1),
        (-3, 11, 7),
        (17, 3120, 2753),
        (0, 5, None),
        (4, 8, None),
    ]
    for a, n, exp in inv_cases:
        report(f"inverse({a}, {n})", exp, mod_inverse(a, n))

    print("--- Modular exponentiation (all four methods) ---")
    exp_cases = [
        (2, 10, 1000),
        (4, 13, 497),
        (7, 0, 13),
        (5, 3, 1),
        (0, 5, 7),
        (0, 0, 7),
        (-2, 3, 5),
        (3, 200, 13),
        (2, 1, 2),
        (123456789, 987654321, 1000000007),
    ]
    for a, e, n in exp_cases:
        exp = pow(a, e, n)
        report(f"successive_sq({a}, {e}, {n})", exp, successive_squaring(a, e, n)[1])
        report(f"square_multiply({a}, {e}, {n})", exp, square_and_multiply(a, e, n))
        report(f"iterative({a}, {e}, {n})", exp, iterative_modexp(a, e, n)[0])
        report(f"sliding_window({a}, {e}, {n})", exp, sliding_window_modexp(a, e, n)[0])

    print()
    print(f"{passed}/{total} test cases passed")


def main():
    options = {
        "1": show_gcd,
        "2": show_inverse,
        "3": show_successive_squaring,
        "4": show_square_and_multiply,
        "5": show_comparison,
        "6": run_tests,
    }
    while True:
        print()
        print("=== Number-Theoretic Algorithms for Healthcare IoT Security ===")
        print("1. GCD (Euclidean Algorithm)")
        print("2. Modular Inverse (Extended Euclidean Algorithm)")
        print("3. Successive Squaring Method")
        print("4. Fast Modular Exponentiation (Square-and-Multiply)")
        print("5. Iterative vs Sliding Window comparison and justification")
        print("6. Run all built-in test cases")
        print("0. Exit")
        choice = input("Enter choice: ").strip()
        if choice == "0":
            print("Exiting.")
            break
        action = options.get(choice)
        if action is None:
            print("Invalid choice.")
            continue
        try:
            action()
        except ValueError as err:
            print("Error:", err)


if __name__ == "__main__":
    main()
