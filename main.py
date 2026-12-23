from os import listdir, open as _open, read, write, close, O_RDONLY, O_WRONLY, O_CREAT, O_TRUNC

name, = listdir('/input')
fd = _open('/input/' + name, O_RDONLY)
data = read(fd, 1 << 22)
if len(data) == 1 << 22:
    while True:
        more = read(fd, 1 << 22)
        data += more
        if len(more) < 1 << 22:
            break
close(fd)

if len(data) < 4096:
    # Few pairs: a plain byte loop beats building lookup tables.
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        letter = data[i]
        if letter < 97:
            break
        i += 1
        count = 0
        while i < n and 48 <= data[i] <= 57:
            count = count * 10 + data[i] - 48
            i += 1
        out += bytes((letter,)) * count
    out += b'\n'
    result = bytes(out)
else:
    # Many pairs, mostly single-digit counts: split the counts out with
    # C-level translate/split, then one comprehension that looks each
    # finished run up in a prebuilt table (index = letter * 10 + digit
    # byte) instead of multiplying, falling back to int() only for the
    # rare multi-digit count.
    table = [b''] * 1018 + [bytes((letter,)) * d
                             for letter in range(97, 123) for d in range(10)]
    letters = data.translate(None, delete=b'0123456789\n')
    counts = data.translate(
        bytes.maketrans(b'abcdefghijklmnopqrstuvwxyz', b' ' * 26)).split()
    result = b''.join([
        table[letter * 10 + count[0]] if len(count) == 1
        else table[letter * 10 + 49] * int(count)
        for letter, count in zip(letters, counts)
    ]) + b'\n'

fd = _open('/output/' + name[:-2] + 'out', O_WRONLY | O_CREAT | O_TRUNC, 0o644)
view = memoryview(result)
while view:
    view = view[write(fd, view):]
close(fd)
