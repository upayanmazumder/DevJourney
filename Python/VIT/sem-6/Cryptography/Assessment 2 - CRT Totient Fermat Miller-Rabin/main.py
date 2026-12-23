MR_BASES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]


def read_int(prompt):
    while True:
        try:
            return int(input(prompt).strip())
        except ValueError:
            print("Enter a valid integer.")


def gcd(a, b):
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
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


def crt(pairs):
    if not pairs:
        raise ValueError("k must be at least 1")
    for _, m in pairs:
        if m < 1:
            raise ValueError("every modulus must be a positive integer")
    coprime = all(
        gcd(pairs[i][1], pairs[j][1]) == 1
        for i in range(len(pairs))
        for j in range(i + 1, len(pairs))
    )
    if coprime:
        M = 1
        for _, m in pairs:
            M *= m
        rows = []
        x = 0
        for a, m in pairs:
            Mi = M // m
            _, y, _ = extended_gcd(Mi % m, m)
            y %= m
            rows.append((a % m, m, Mi, y))
            x += a * Mi * y
        return x % M, M, rows, True
    x, M = 0, 1
    for a, m in pairs:
        g, p, _ = extended_gcd(M, m)
        if (a - x) % g:
            return None, None, None, False
        lcm = M // g * m
        x = (x + (a - x) // g * p % (m // g) * M) % lcm
        M = lcm
    return x, M, None, False


def factorise(n):
    factors = []
    p = 2
    while p * p <= n:
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            factors.append((p, e))
        p += 1 if p == 2 else 2
    if n > 1:
        factors.append((n, 1))
    return factors


def totient(n):
    if n < 1:
        raise ValueError("N must be a positive integer")
    factors = factorise(n)
    phi = n
    for p, _ in factors:
        phi = phi // p * (p - 1)
    return phi, factors


def mod_pow(a, e, n):
    if n == 1:
        return 0
    result = 1
    a %= n
    while e > 0:
        if e & 1:
            result = result * a % n
        a = a * a % n
        e >>= 1
    return result


def miller_rabin(n):
    if n < 2:
        return "NOT PRIME", None, None, []
    if n in (2, 3):
        return "PRIME", None, None, []
    if n % 2 == 0:
        return "COMPOSITE", None, None, []
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    rounds = []
    for a in MR_BASES:
        if a > n - 2:
            break
        x = mod_pow(a, d, n)
        seq = [x]
        passed = x == 1 or x == n - 1
        for _ in range(s - 1):
            if passed:
                break
            x = x * x % n
            seq.append(x)
            passed = x == n - 1
        rounds.append((a, seq, passed))
        if not passed:
            return "COMPOSITE", s, d, rounds
    return "PROBABLY PRIME", s, d, rounds


def is_prime(n):
    return miller_rabin(n)[0] in ("PRIME", "PROBABLY PRIME")


def fermat(a, p):
    if not is_prime(p):
        raise ValueError(f"p = {p} is not prime")
    if a % p == 0:
        raise ValueError(f"gcd({a}, {p}) is not 1")
    return mod_pow(a, p - 1, p), mod_pow(a, p - 2, p)


def read_pairs():
    k = read_int("Enter number of congruences k: ")
    pairs = []
    for i in range(1, k + 1):
        a = read_int(f"Enter a{i}: ")
        m = read_int(f"Enter m{i}: ")
        pairs.append((a, m))
    return pairs


def show_crt():
    pairs = read_pairs()
    try:
        x, M, rows, coprime = crt(pairs)
    except ValueError as err:
        print("Invalid input:", err)
        return
    text = ", ".join(f"x ≡ {a} (mod {m})" for a, m in pairs)
    print(f"\nSystem: {text}")
    if coprime:
        print(f"Moduli are pairwise coprime, M = {M}")
        print(f"{'a':<8}{'m':<8}{'Mi':<12}yi = Mi^-1 mod m")
        for a, m, Mi, y in rows:
            print(f"{a:<8}{m:<8}{Mi:<12}{y}")
    elif x is None:
        print("Moduli are not pairwise coprime and the congruences are inconsistent.")
        print("No solution exists.")
        return
    else:
        print(f"Moduli are not pairwise coprime, but the system is consistent (lcm = {M}).")
    print(f"CRT solution = {x}")
    print("Check: " + ", ".join(f"{x} mod {m} = {x % m}" for _, m in pairs))


def show_totient():
    n = read_int("Enter N: ")
    if n < 1:
        print("N must be a positive integer.")
        return
    phi, factors = totient(n)
    if factors:
        print("\nPrime factors: " + " * ".join(f"{p}^{e}" for p, e in factors))
        print(f"φ({n}) = {n}" + "".join(f" * (1 - 1/{p})" for p, _ in factors))
    else:
        print("\nN = 1 has no prime factors, and gcd(1, 1) = 1.")
    print(f"φ({n}) = {phi}")


def show_fermat():
    p = read_int("Enter prime p: ")
    a = read_int("Enter integer a (coprime to p): ")
    try:
        check, inv = fermat(a, p)
    except ValueError as err:
        print("Invalid input:", err)
        return
    b = f"({a})" if a < 0 else a
    print(f"\n{b}^({p}-1) mod {p} = {check}")
    print("Fermat's Little Theorem verified." if check == 1 else "Verification failed.")
    print(f"Modular inverse of {a} mod {p} = {b}^({p}-2) mod {p} = {inv}")
    print(f"Check: ({b} * {inv}) mod {p} = {a * inv % p}")


def show_miller_rabin():
    n = read_int("Enter candidate n: ")
    result, s, d, rounds = miller_rabin(n)
    if n < 2:
        print(f"\n{n} < 2, so it is neither prime nor composite.")
    elif n in (2, 3):
        print(f"\n{n} is a small prime, so no test round is needed.")
    elif n % 2 == 0:
        print(f"\n{n} is even and greater than 2.")
    else:
        print(f"\n{n} - 1 = 2^{s} * {d}")
        print("Bases: " + ", ".join(str(a) for a, _, _ in rounds))
        for a, seq, passed in rounds:
            state = "pass" if passed else "witness, composite"
            print(f"a = {a:<4}x = {', '.join(map(str, seq)):<24}{state}")
    print(f"Miller-Rabin result for {n} = {result}")
    if result == "PROBABLY PRIME":
        print(
            "Probably prime means no base proved n composite. The bases are the first"
            "\n12 primes, which give a correct answer for every n below 3.3 * 10^24."
        )


def show_full_run():
    pairs = read_pairs()
    N = read_int("Enter N: ")
    p = read_int("Enter prime p: ")
    a = read_int("Enter integer a (coprime to p): ")
    n = read_int("Enter candidate n: ")
    lines = []
    try:
        x = crt(pairs)[0]
        lines.append(f"CRT solution = {x}" if x is not None else "CRT: no solution exists")
    except ValueError as err:
        lines.append(f"CRT: invalid input, {err}")
    try:
        lines.append(f"φ({N}) = {totient(N)[0]}")
    except ValueError as err:
        lines.append(f"Totient: invalid input, {err}")
    try:
        check, inv = fermat(a, p)
        b = f"({a})" if a < 0 else a
        lines.append(f"{b}^({p}-1) mod {p} = {check}")
        lines.append(f"Modular inverse of {a} mod {p} = {inv}")
    except ValueError as err:
        lines.append(f"Fermat: invalid input, {err}")
    result, _, _, rounds = miller_rabin(n)
    if rounds:
        lines.append("Miller-Rabin bases tested: " + ", ".join(str(r[0]) for r in rounds))
    lines.append(f"Miller-Rabin result for {n} = {result}")
    print("\nResults\n" + "\n".join(lines))


def main():
    actions = {
        "1": show_crt,
        "2": show_totient,
        "3": show_fermat,
        "4": show_miller_rabin,
        "5": show_full_run,
    }
    while True:
        print(
            "\nSmart Campus IoT Controller"
            "\n1. Chinese Remainder Theorem"
            "\n2. Euler's Totient Function"
            "\n3. Fermat's Little Theorem"
            "\n4. Miller-Rabin Primality Test"
            "\n5. Full test run (all four)"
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
