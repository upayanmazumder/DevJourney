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
    print(f"\na mod n = {r}\ngcd({r}, {n}) = {g}")
    print(f"{r}*({x}) + {n}*({y}) = {r * x + n * y}")
    inv = mod_inverse(a, n)
    if inv is None:
        print(f"No inverse exists because gcd({r}, {n}) is not 1.")
    else:
        print(f"Inverse of {a} mod {n} = {inv}")
        print(f"Check: ({a} * {inv}) mod {n} = {(a * inv) % n}")


def show_successive_squaring():
    a, e, n = read_modexp_input()
    powers, result = successive_squaring(a, e, n)
    if n == 1:
        print("\nModulus is 1, so the result is 0.")
        return
    print(f"\nBinary of e = {bin(e)[2:]}")
    print(f"{'i':<4}{'2^i':<8}{'a^(2^i) mod n':<20}bit")
    for i, p in enumerate(powers):
        print(f"{i:<4}{2 ** i:<8}{p:<20}{(e >> i) & 1}")
    used = [str(p) for i, p in enumerate(powers) if (e >> i) & 1]
    if used:
        print("Multiplied:", " * ".join(used))
    print(f"{a}^{e} mod {n} = {result}")
    print(f"Check with pow: {pow(a, e, n)}")


def show_square_and_multiply():
    a, e, n = read_modexp_input()
    trace = []
    result = square_and_multiply(a, e, n, trace)
    if n == 1:
        print("\nModulus is 1, so the result is 0.")
    else:
        print(f"\nBinary of e = {bin(e)[2:]}")
        print(f"{'bit':<6}{'after square':<16}after multiply")
        for bit, squared, res in trace:
            print(f"{bit:<6}{squared:<16}{res}")
    print(f"{a}^{e} mod {n} = {result}")
    print(f"Check with pow: {pow(a, e, n)}")


def show_comparison():
    a, e, n = read_modexp_input()
    repeats = 1000
    args = (a, e, n)
    r1, m1 = iterative_modexp(*args)
    r2, m2, table_size = sliding_window_modexp(*args)
    t1 = measure_time(iterative_modexp, args, repeats) * 1000
    t2 = measure_time(sliding_window_modexp, args, repeats) * 1000
    mem1 = measure_peak_memory(iterative_modexp, args)
    mem2 = measure_peak_memory(sliding_window_modexp, args)
    expected = pow(a, e, n)
    print(f"\nResult: {r1}")
    print(f"\n{'':<26}{'Iterative':<14}Sliding window")
    print(f"{'Table entries':<26}{0:<14}{table_size}")
    print(f"{'Modular multiplications':<26}{m1:<14}{m2}")
    print(f"{'Time (ms)':<26}{t1:<14.4f}{t2:.4f}")
    print(f"{'Peak memory (bytes)':<26}{mem1:<14}{mem2}")
    print(f"{'Matches pow()':<26}{str(r1 == expected):<14}{r2 == expected}")
    print(
        "\nThe iterative method keeps only result, base and e, so its memory stays"
        "\nconstant. Sliding window stores a table of precomputed powers and uses"
        "\nfewer multiplications, but the saving is small. A wearable sensor has"
        "\nlittle RAM and battery, so the iterative method suits it. Sliding window"
        "\nsuits the hospital gateway, which has more memory and needs speed."
    )


def main():
    actions = {
        "1": show_gcd,
        "2": show_inverse,
        "3": show_successive_squaring,
        "4": show_square_and_multiply,
        "5": show_comparison,
    }
    while True:
        print(
            "\nNumber Theory for Healthcare IoT Security"
            "\n1. GCD"
            "\n2. Modular inverse"
            "\n3. Successive squaring"
            "\n4. Square-and-multiply"
            "\n5. Iterative vs sliding window"
            "\n0. Exit"
        )
        choice = input("Enter choice: ").strip()
        if choice == "0":
            break
        action = actions.get(choice)
        if action is None:
            print("Invalid choice.")
            continue
        try:
            action()
        except ValueError as err:
            print("Error:", err)


if __name__ == "__main__":
    main()
