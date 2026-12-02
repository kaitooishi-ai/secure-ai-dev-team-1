def fibonacci(n: int) -> list[int]:
    """フィボナッチ数列の先頭 n 項を返す。"""
    if n < 0:
        raise ValueError("n は 0 以上にしてください")

    sequence = []
    a, b = 0, 1

    for _ in range(n):
        sequence.append(a)
        a, b = b, a + b

    return sequence


if __name__ == "__main__":
    print(fibonacci(10))
