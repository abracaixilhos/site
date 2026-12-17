#!/usr/bin/env python3
"""
Enquadramentos dos carrosséis: recorta cada foto à volta da janela/porta
(caixa em frações da imagem: x0, y0, x1, y1), com margem, no formato do carrossel.
Gera assets/img/obras/<nome>--<carrossel>.webp (+ -sm). O build.py usa-os automaticamente.

Correr:  python3 _dev/crops.py   e depois   python3 _dev/build.py
Para ajustar uma foto: altere a caixa e volte a correr.
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OBRAS = ROOT / "assets/img/obras"
MARGEM = 0.06  # 6% de folga à volta da janela

# formato (largura/altura) de cada carrossel
FORMATO = {"corte-termico": 16 / 10, "pvc": 4 / 3.2}

CAIXAS = {
    "corte-termico": {
        "alu-corte-sala":   (0.00, 0.38, 0.93, 0.73),
        "alu-corte-sala-2": (0.12, 0.37, 0.97, 0.67),
        "janela-pvc":       (0.04, 0.31, 0.97, 0.70),
        "janela-exterior":  (0.18, 0.29, 0.93, 0.59),
    },
    "pvc": {
        "pvc-porta-janela":    (0.28, 0.32, 0.82, 0.84),
        "pvc-cozinha":         (0.05, 0.33, 0.98, 0.63),
        "pvc-sala":            (0.28, 0.32, 0.77, 0.85),
        "pvc-preto":           (0.05, 0.26, 0.97, 0.65),
        "pvc-cozinha-estores": (0.15, 0.08, 0.82, 0.65),
        "pvc-quarto":          (0.10, 0.28, 0.74, 0.64),
        "pvc-extra-1":         (0.17, 0.29, 0.81, 0.72),
        "pvc-extra-2":         (0.05, 0.29, 0.96, 0.70),
        "pvc-extra-3":         (0.17, 0.32, 0.82, 0.79),
        "pvc-extra-4":         (0.23, 0.36, 0.82, 0.74),
        "pvc-extra-5":         (0.27, 0.29, 0.77, 0.86),
        "pvc-extra-6":         (0.30, 0.26, 0.80, 0.80),
        "pvc-extra-7":         (0.08, 0.26, 0.96, 0.66),
        "pvc-extra-8":         (0.10, 0.26, 0.90, 0.71),
        "pvc-extra-9":         (0.00, 0.33, 0.95, 0.74),
        "pvc-extra-10":        (0.03, 0.23, 0.82, 0.68),
        "pvc-extra-11":        (0.25, 0.38, 0.77, 0.73),
        "pvc-extra-12":        (0.25, 0.27, 0.84, 0.66),
    },
}


def enquadrar(W, H, caixa, ar, margem=MARGEM):
    x0, y0, x1, y1 = caixa
    bw, bh = (x1 - x0) * W, (y1 - y0) * H
    cx, cy = (x0 + x1) / 2 * W, (y0 + y1) / 2 * H
    bw, bh = bw * (1 + 2 * margem), bh * (1 + 2 * margem)
    # alargar a dimensão em falta para o formato do carrossel
    if bw / bh < ar:
        cw, ch = bh * ar, bh
    else:
        cw, ch = bw, bw / ar
    # não pode ser maior do que a foto
    if cw > W:
        cw, ch = W, W / ar
    if ch > H:
        ch, cw = H, H * ar
    left = min(max(cx - cw / 2, 0), W - cw)
    top = min(max(cy - ch / 2, 0), H - ch)
    # a janela ficou inteira?
    ok = (left <= x0 * W + 1 and top <= y0 * H + 1 and left + cw >= x1 * W - 1 and top + ch >= y1 * H - 1)
    return (round(left), round(top), round(left + cw), round(top + ch)), ok


if __name__ == "__main__":
    for chave, fotos in CAIXAS.items():
        ar = FORMATO[chave]
        for nome, caixa in fotos.items():
            im = Image.open(OBRAS / f"{nome}.webp").convert("RGB")
            for margem in (MARGEM, 0.03, 0.0):  # tenta margens menores antes de desistir
                box, ok = enquadrar(im.width, im.height, caixa, ar, margem)
                if ok:
                    break
            destino = OBRAS / f"{nome}--{chave}.webp"
            if not ok:
                print(f"! {chave}/{nome}: não cabe sem cortar — fica inteira (sem recorte)")
                for f in (destino, OBRAS / f"{nome}--{chave}-sm.webp"):
                    f.unlink(missing_ok=True)
                continue
            c = im.crop(box)
            big = c.copy(); big.thumbnail((1600, 1600)); big.save(destino, "WEBP", quality=82)
            sm = c.copy(); sm.thumbnail((800, 800)); sm.save(OBRAS / f"{nome}--{chave}-sm.webp", "WEBP", quality=80)
            zoom = im.width / c.width
            print(f"✓ {chave}/{nome}: ampliação x{zoom:.2f} (margem {margem:.0%})")
