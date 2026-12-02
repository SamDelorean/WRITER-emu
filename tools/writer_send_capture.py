#!/usr/bin/env python3
"""Writer Send capture -> TXT (Send to Computer, 9E) / PDF (Send to Printer, 8E).

Input: a WRITER_SEND_EDGES file (RTS0 edges from the emulator) or an already-decoded .bin.
Output: <prefix>.txt (always) and <prefix>.pdf (monospace, one PDF page per form feed / page overflow).
No external dependencies (minimal PDF writer, Courier).
Usage: writer_send_capture.py INPUT [--bin] [--out PREFIX]
"""
import argparse, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

def decode_edges(path):
    from send_edges_lib import load, bursts
    PER = 52083; T = 32.2 * PER
    b = bursts(load(path)); out = []; i = 0
    starts = [x[0] for x in b]
    import bisect
    def on(t):
        k = bisect.bisect_right(starts, t + 0.3 * T) - 1
        while k >= 0 and starts[k] > t - 12 * T:
            s, e, c = b[k]
            if s - 0.3 * T <= t <= e + PER + 0.3 * T: return True
            k -= 1
        return False
    while i < len(b):
        s = b[i][0]
        bits = [0 if on(s + (k + 0.5) * T) else 1 for k in range(11)]
        out.append(sum(bits[1 + k] << k for k in range(8)))
        nxt = s + 10.5 * T
        while i < len(b) and b[i][0] < nxt: i += 1
    pairs = len(out) // 2
    good = sum(1 for k in range(pairs) if out[2 * k] ^ out[2 * k + 1] == 0xAA)
    data = bytes(out[0:2 * pairs:2])
    return data, pairs, good

def to_pages(data, cols=80, rows=66):
    text = data.decode('latin-1').replace('\r\n', '\n').replace('\r', '\n')
    pages = []; cur = []
    for ch_line in text.split('\f'):
        lines = ch_line.split('\n')
        if lines and lines[-1] == '': lines.pop()
        for ln in lines:
            cur.append(ln.rstrip())
            if len(cur) >= rows: pages.append(cur); cur = []
        if cur: pages.append(cur); cur = []   # form feed (or end) closes the page
    return [p for p in pages if any(l for l in p)] or [[]]

def esc(s): return s.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')

def write_pdf(path, pages, font=9.0, lead=11.0):
    W, H, M = 612, 792, 36
    objs = []
    def add(b): objs.append(b); return len(objs)
    cat = add(b''); pgs = add(b''); font_id = add(b'<< /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding /WinAnsiEncoding >>')
    kids = []
    for p in pages:
        y = H - M - font
        ops = [f'BT /F1 {font} Tf {lead} TL {M} {y} Td']
        for ln in p: ops.append(f'({esc(ln)}) Tj T*')
        ops.append('ET')
        stream = '\n'.join(ops).encode('latin-1', 'replace')
        c = add(b'<< /Length %d >>\nstream\n' % len(stream) + stream + b'\nendstream')
        pg = add(f'<< /Type /Page /Parent {pgs} 0 R /MediaBox [0 0 {W} {H}] /Resources << /Font << /F1 {font_id} 0 R >> >> /Contents {c} 0 R >>'.encode())
        kids.append(pg)
    objs[cat - 1] = f'<< /Type /Catalog /Pages {pgs} 0 R >>'.encode()
    objs[pgs - 1] = f'<< /Type /Pages /Kids [{" ".join(f"{k} 0 R" for k in kids)}] /Count {len(kids)} >>'.encode()
    out = bytearray(b'%PDF-1.4\n'); offs = []
    for n, o in enumerate(objs, 1):
        offs.append(len(out)); out += f'{n} 0 obj\n'.encode() + o + b'\nendobj\n'
    x = len(out)
    out += f'xref\n0 {len(objs)+1}\n0000000000 65535 f \n'.encode()
    for o in offs: out += f'{o:010d} 00000 n \n'.encode()
    out += f'trailer\n<< /Size {len(objs)+1} /Root {cat} 0 R >>\nstartxref\n{x}\n%%EOF\n'.encode()
    open(path, 'wb').write(out)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('input'); ap.add_argument('--bin', action='store_true')
    ap.add_argument('--out', default=None)
    a = ap.parse_args()
    pre = a.out or os.path.splitext(a.input)[0]
    if a.bin: data = open(a.input, 'rb').read(); pairs = good = None
    else:
        data, pairs, good = decode_edges(a.input)
        print(f'pairs {pairs} valid {good}')
        if good != pairs: print('WARNING: invalid pairs, capture incomplete/corrupt', file=sys.stderr)
    txt = data.decode('latin-1').replace('\r\n', '\n').replace('\r', '\n').replace('\f', '\n')
    open(pre + '.txt', 'w', encoding='utf-8').write(txt)
    pages = to_pages(data)
    write_pdf(pre + '.pdf', pages)
    print(f'bytes {len(data)} pages {len(pages)} -> {pre}.txt {pre}.pdf')

if __name__ == '__main__': main()
