#!/usr/bin/env python3
"""Turn finished decks into pages the site can play click by click.

    python3 tools/build_showcase.py SRC --covers            # the cover of every deck in showcase/catalog.json
    python3 tools/build_showcase.py SRC --deck stainedglass # one playable deck

SRC holds one folder per deck: SRC/<id>/deck.pptx and SRC/<id>/render/slideNN.png (the render of the finished pages).

A page is drawn once per animation step. Step 0 is stored whole; every later step only as the rectangle that changed,
with the effect, start time and duration PowerPoint has for it, so deck.html replays the page's own timing.
Every animation in these decks is an entrance of a whole object; anything else stops the script. The last step of each
page is compared with the finished render, so a page that would end up looking different is an error, not a surprise.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import fitz
import numpy as np
from PIL import Image
from pptx import Presentation

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "showcase"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
WIDTH = 2400                                                      # sharp on a high-density screen; pieces are cut on whole pixels
FROM = {"1": "top", "2": "right", "4": "bottom", "8": "left"}     # presetSubtype of an entrance: the side it comes from


def clicks(slide):
    """[[(start ms, duration ms, effect, side, {shape ids}), …] per click], in the order PowerPoint plays them."""
    seq = slide._element.find(".//" + P + "cTn[@nodeType='mainSeq']")
    if seq is None:
        return []
    out = []
    delay = lambda c: c.find(P + "stCondLst/" + P + "cond").get("delay")
    for click in seq.findall(P + "childTnLst/" + P + "par/" + P + "cTn"):
        assert delay(click) == "indefinite", "a build that starts without a click is not supported"
        steps = {}
        for group in click.findall(P + "childTnLst/" + P + "par/" + P + "cTn"):
            for fx in group.findall(P + "childTnLst/" + P + "par/" + P + "cTn"):
                assert fx.get("presetClass") == "entr", "only entrances are supported, not " + str(fx.get("presetClass"))
                assert fx.find(".//" + P + "txEl") is None, "a build of single paragraphs is not supported"
                start = int(delay(group)) + int(delay(fx))
                dur = max([int(c.get("dur")) for c in fx.iter(P + "cTn") if (c.get("dur") or "").isdigit()] or [1])
                kind = "wipe" if fx.get("presetID") == "22" else "fade"      # a move or a turn is shown as a fade
                key = (start, max(dur, 250), kind, FROM.get(fx.get("presetSubtype")) if kind == "wipe" else None)
                steps.setdefault(key, set()).update(t.get("spid") for t in fx.iter(P + "spTgt"))
        out.append([(*k, ids) for k, ids in sorted(steps.items(), key=lambda kv: (kv[0][0], kv[0][0] + kv[0][1]))])
    return out


def state(src, k, plan, folder, size):
    """A copy of the deck that holds only the pages with at least k steps, each as it looks after k steps."""
    prs = Presentation(src)
    ids = prs.slides._sldIdLst
    keep = []
    for i, slide in enumerate(prs.slides):
        steps = [s for click in plan[i] for s in click]
        if k > len(steps):
            continue
        keep.append(i)
        hidden = set().union(*[s[4] for s in steps[k:]], set())
        have = {str(x.shape_id): x for x in slide.shapes}
        assert hidden <= set(have), (i + 1, hidden - set(have))
        for h in hidden:
            have[h]._element.getparent().remove(have[h]._element)
        timing = slide._element.find(P + "timing")
        if timing is not None:
            slide._element.remove(timing)
    for i in reversed(range(len(ids))):
        if i not in keep:
            ids.remove(ids[i])
    f = folder / ("s%d.pptx" % k)
    prs.save(f)
    subprocess.run(["soffice", "-env:UserInstallation=file://%s/profile%d" % (folder, k), "--headless", "--convert-to", "pdf",
                    "--outdir", str(folder), str(f)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    pdf = fitz.open(folder / ("s%d.pdf" % k))
    assert len(pdf) == len(keep), "LibreOffice drew %d pages of %d" % (len(pdf), len(keep))
    out = {}
    big = (WIDTH, round(WIDTH * size[1] / size[0]))
    for i, page in zip(keep, pdf):
        out[i] = folder / ("s%d-%d.png" % (k, i))
        draw(page, big).save(out[i])
        if k == sum(map(len, plan[i])):             # the finished page once more, as large as its render, to compare the two
            draw(page, size).save(folder / ("end-%d.png" % i))
    return out


def draw(page, size):
    fitz.TOOLS.store_shrink(100)                    # else a picture decoded for one size is used again for the other
    pix = page.get_pixmap(matrix=fitz.Matrix(size[0] / page.rect.width, size[1] / page.rect.height), alpha=False)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples).resize(size)


def changed(a, b):
    """The rectangle where two drawings of a page differ, or None."""
    d = np.abs(a.astype(np.int16) - b.astype(np.int16)).max(2) > 6
    if not d.any():
        return None
    y, x = np.where(d.any(1))[0], np.where(d.any(0))[0]
    return [int(v) for v in (x[0] // 2 * 2, y[0] // 2 * 2, x[-1] + 1, y[-1] + 1)]      # even corners: WebP keeps colour per 2 pixels


def objects(shapes, n):
    for s in shapes:
        if s.shape_type == 6:
            objects(s.shapes, n)
        elif s.shape_type in (13, 16) or s._element.tag.endswith("}pic"):
            n["picture"] += 1
        elif getattr(s, "has_chart", False) and s.has_chart:
            n["chart"] += 1
        elif getattr(s, "has_table", False) and s.has_table:
            n["table"] += 1
        else:
            text = s.has_text_frame and s.text_frame.text.strip()
            n["text" if text else "shape"] += 1
    return n


def script(slide):
    """The speaker's words as [kind, text]. A line without one of the labels is something to say."""
    text = slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else ""
    out = []
    for line in filter(None, (x.strip() for x in re.split(r"[\n\v]", text))):
        m = re.match(r"(SAY|CLICK|ASK|DO|PLAY|TIME|FACT|SOURCE|NOTE|BEFORE|BRING): ?(.*)", line)
        out.append([m[1].lower(), m[2]] if m else ["say", line])
    return out


def deck(src, name, limit=3):
    folder = src / name
    prs = Presentation(folder / "deck.pptx")
    plan = [clicks(s) for s in prs.slides]
    final = sorted((folder / "render").glob("slide*.png"))
    assert len(final) == len(plan), "render/ holds %d pages, the deck %d" % (len(final), len(plan))
    size = Image.open(final[0]).size
    out = OUT / name
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        top = max(sum(map(len, p)) for p in plan)
        with ThreadPoolExecutor(limit) as pool:
            states = list(pool.map(lambda k: state(folder / "deck.pptx", k, plan, tmp, size), range(top + 1)))
        pages = []
        for i, slide in enumerate(prs.slides):
            before = np.asarray(Image.open(states[0][i]).convert("RGB"))
            H, W = before.shape[:2]
            first = "%02d.webp" % (i + 1)
            Image.fromarray(before).save(out / first, quality=80, method=5)
            page, k = {"img": first, "clicks": [], "script": script(slide),
                       "objects": objects(slide.shapes, dict(text=0, shape=0, picture=0, chart=0, table=0))}, 0
            for click in plan[i]:
                steps = []
                for start, dur, kind, side, _ in click:
                    k += 1
                    now = np.asarray(Image.open(states[k][i]).convert("RGB"))
                    box = changed(before, now)
                    before = now
                    if box is None:                 # an object that is covered by a later one: nothing to show
                        continue
                    x0, y0, x1, y1 = box
                    f = "%02d-%d.webp" % (i + 1, k)
                    Image.fromarray(now[y0:y1, x0:x1]).save(out / f, quality=80, method=5)
                    steps.append(dict(img=f, box=[x0, y0, x1 - x0, y1 - y0],
                                      at=start, dur=dur, fx=kind, **({"side": side} if side else {})))
                page["clicks"].append(steps)
            done = np.asarray(Image.open(final[i]).convert("RGB"), np.int16)
            off = np.abs(done - np.asarray(Image.open(tmp / ("end-%d.png" % i)), np.int16)).mean()
            assert off < 1, "page %d ends %.1f levels away from the finished render" % (i + 1, off)
            page["off"] = round(float(off), 2)
            pages.append(page)
    print(name, len(pages), "pages", sum(len(p["clicks"]) for p in pages), "clicks", top, "steps at most; worst page",
          max(p.pop("off") for p in pages), "levels from the render")
    for i, f in enumerate(final):
        Image.open(f).convert("RGB").resize((400, round(400 * H / W)), Image.LANCZOS).save(out / ("t%02d.webp" % (i + 1)), quality=78, method=6)
    file = out / (name + ".pptx")
    public_copy(folder / "deck.pptx", file)
    (out / "play.json").write_text(json.dumps(dict(w=W, h=H, bytes=file.stat().st_size, pages=pages), ensure_ascii=False,
                                              separators=(",", ":")), encoding="utf-8")


def public_copy(src, dst):
    """The deck byte for byte, except that it names no last editor: the empty deck python-pptx starts from carries one."""
    with zipfile.ZipFile(src) as a, zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as b:
        for i in a.infolist():
            data = a.read(i)
            if i.filename == "docProps/core.xml":
                data = re.sub(rb"(<cp:lastModifiedBy>)[^<]*", rb"\1", data)
            b.writestr(i, data)


def covers(src):
    (OUT / "covers").mkdir(parents=True, exist_ok=True)
    for d in json.loads((OUT / "catalog.json").read_text(encoding="utf-8"))["decks"]:
        f = sorted((src / d["id"] / "render").glob("slide*.png"))
        assert len(f) == d["pages"], "%s has %d pages, the catalog says %d" % (d["id"], len(f), d["pages"])
        im = Image.open(f[0]).convert("RGB")
        im.resize((960, round(960 * im.height / im.width)), Image.LANCZOS).save(OUT / "covers" / (d["id"] + ".webp"), quality=86, method=6)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("src", type=Path)
    ap.add_argument("--covers", action="store_true")
    ap.add_argument("--deck", action="append", default=[])
    a = ap.parse_args()
    if a.covers:
        covers(a.src)
    for n in a.deck:
        deck(a.src, n)
    if not (a.covers or a.deck):
        sys.exit("nothing to do: give --covers or --deck")
