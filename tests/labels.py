"""Replay the seeded draws and verify alignment before recording maker names."""
import generate
from checker import DATA, read


def record(name, batch):
    generate.rng.shuffle(batch)
    folder = DATA / name
    cases = [case for case, *_ in batch]
    assert cases == list(read(folder / (name + '.in')))
    assert [a for _, a, _, _ in batch] == list(map(int, (DATA / (name + '.out')).read_text().split()))
    (DATA / (name + '.makers')).write_text(''.join(k + '\n' for *_, k in batch))
    print(name, len(batch), flush=True)


generate.write = record
generate.generate()
