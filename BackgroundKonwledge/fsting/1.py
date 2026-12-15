rows = [("1", "2026-12-10T20:59:24", 2, "first"),
        ("2", "2026-12-10T21:00:10", 2, "second")
    ]

print(f"{'ID':<4} {'TIME':<23} {'FILES':<6} MESSAGE")
for rid, when, n, msg in rows:
    print(f"{rid:<4} {when:<23} {n:<6} {msg}")