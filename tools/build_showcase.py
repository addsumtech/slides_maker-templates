#!/usr/bin/env python3
"""Turn finished decks into pages the site can play click by click.

    python3 tools/build_showcase.py SRC --covers            # the cover of every deck in showcase/catalog.json
    python3 tools/build_showcase.py SRC --deck stainedglass # one playable deck

SRC holds one folder per deck: SRC/<id>/deck.pptx and SRC/<id>/render/slideNN.png (the render of the finished pages).

A page is drawn once per animation step. Step 0 is stored whole; every later step only as the rectangle that changed,
with the effect, start time and duration PowerPoint has for it, so deck.html replays the page's own timing.
Every animation in these decks is an entrance of a whole object, its way along a path, or the start of a recording;
anything else stops the script. An object on its way is stored once, cut out with its own edges. The last step of each page is compared with the finished render, so a page that would end up looking different is
an error, not a surprise.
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
from pptx.dml.color import RGBColor

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "showcase"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
WIDTH = 2400                                                      # sharp on a high-density screen; pieces are cut on whole pixels
MEDIA = "{http://schemas.microsoft.com/office/powerpoint/2010/main}media"
FROM = {"1": "top", "2": "right", "4": "bottom", "8": "left"}     # presetSubtype of an entrance: the side it comes from


def clicks(slide):
    """[[(start ms, duration ms, effect, side, {shape ids}), …] per click], in the order PowerPoint plays them.
    The effect "move" has (paths, turns, ms of its fade in or 0) in the place of the side, see motion()."""
    seq = slide._element.find(".//" + P + "cTn[@nodeType='mainSeq']")
    if seq is None:
        return []
    out = []
    delay = lambda c: c.find(P + "stCondLst/" + P + "cond").get("delay")
    for click in seq.findall(P + "childTnLst/" + P + "par/" + P + "cTn"):
        assert delay(click) == "indefinite", "a build that starts without a click is not supported"
        steps, moves = {}, {}
        for fx in click.iter(P + "cTn"):
            if fx.get("presetClass") == "path":
                fade = [e for e in click.iter(P + "cTn") if e.get("presetClass") == "entr" and spids(e) == spids(fx)]
                enter = max([int(c.get("dur")) for e in fade for c in e.iter(P + "cTn") if (c.get("dur") or "").isdigit()] or [0])
            elif fx.get("presetClass") == "entr" and motion(fx)[1:] != ((), ()):         # it is there at once, or fades in on its way
                enter = max([int(c.get("dur")) for e in fx.iter(P + "animEffect") for c in e.iter(P + "cTn")] or [1])
            else:
                continue
            for i in spids(fx):
                dur, paths, turns = motion(fx)
                moves[i] = dur, (paths, turns, enter), fx
        for group in click.findall(P + "childTnLst/" + P + "par/" + P + "cTn"):
            for fx in group.findall(P + "childTnLst/" + P + "par/" + P + "cTn"):
                if fx.get("presetClass") == "mediacall":                      # nothing new to see; sound() stores the recording
                    steps[(0, 0, "sound", None)] = set()
                    continue
                start = int(delay(group)) + int(delay(fx))
                if spids(fx) & set(moves):
                    for i in spids(fx):
                        if moves[i][2] is fx:                                 # else its fade in, which is part of the move
                            steps.setdefault((start, moves[i][0], "move", moves[i][1]), set()).add(i)
                    continue
                assert fx.get("presetClass") == "entr", "only entrances are supported, not " + str(fx.get("presetClass"))
                assert fx.find(".//" + P + "txEl") is None, "a build of single paragraphs is not supported"
                dur = max([int(c.get("dur")) for c in fx.iter(P + "cTn") if (c.get("dur") or "").isdigit()] or [1])
                shown = {re.sub(r"\(.*", "", e.get("filter")) for e in fx.iter(P + "animEffect")} or {"fade"}      # one that appears: a short fade
                assert len(shown) == 1 and shown <= {"fade", "wipe", "wheel"}, "this entrance is not supported: %s" % shown
                kind = shown.pop()
                key = (start, max(dur, 250), kind, FROM.get(fx.get("presetSubtype")) if kind == "wipe" else None)
                steps.setdefault(key, set()).update(spids(fx))
        out.append([(*k, ids) for k, ids in sorted(steps.items(), key=lambda kv: (kv[0][0], kv[0][0] + kv[0][1]))])
    return out


def spids(fx):
    return {t.get("spid") for t in fx.iter(P + "spTgt")}


def motion(fx):
    """(ms, paths, turns) of an effect: the paths it follows and the changes of its angle, width and height.
    A path is (path, start, ms, acceleration, deceleration, times), a change (what, from, the same five)."""
    paths, turns = [], []
    for m in [*fx.iter(P + "animMotion"), *fx.iter(P + "anim")]:
        c = m.find(P + "cBhvr/" + P + "cTn")
        assert not c.get("autoRev") and c.get("repeatCount") != "indefinite", "a motion without an end is not supported"
        wait = c.find(P + "stCondLst/" + P + "cond")
        when = (int(wait.get("delay")) if wait is not None else 0, int(c.get("dur")), int(c.get("accel") or 0) / 1e5, int(c.get("decel") or 0) / 1e5,
                int(c.get("repeatCount") or 1000) // 1000)
        if m.tag == P + "animMotion":
            paths.append((m.get("path"), *when))
            continue
        what, (a, b) = m.findtext(".//" + P + "attrName"), [t.find(P + "val")[0].get("val") for t in m.iter(P + "tav")]
        assert (what, b) in (("style.rotation", "0"), ("ppt_w", "#ppt_w"), ("ppt_h", "#ppt_h")), "this change is not supported: " + what
        turns.append((what, float(a), *when))
    return max([m[-5] + m[-4] * m[-1] for m in paths + turns] or [0]), tuple(paths), tuple(turns)


def eased(t, start, dur, accel, decel, times):
    """How much of a motion is done at the time t: its speed grows evenly, stays the same and falls evenly to nothing."""
    t = np.clip((t - start) / dur, 0, times)
    t = np.where(t == times, 1, t % 1)
    up, down = np.minimum(t, accel), np.maximum(0, t - (1 - decel))
    return (t - up + (up * up / (2 * accel) if accel else 0) - (down * down / (2 * decel) if decel else 0)) / (1 - accel / 2 - decel / 2)


def track(move, dur, w, h, n=120):
    """The way of a move, one entry for each equal part of its time: [right, down] in pixels, and [degrees, part of its size] if it turns."""
    n *= max(m[-1] for m in move[0] + move[1])
    t = np.linspace(0, dur, n + 1)
    out = np.zeros((n + 1, 4)) + [0, 0, 0, 1]
    for path, *when in sorted(move[0], key=lambda m: m[1]):                   # one after the other: the last that has begun counts
        begun = t >= when[0] if when[0] else t >= 0
        out[begun, :2] = along(path, eased(t, *when), w, h)[begun]
    for what, a, *when in move[1]:
        out[:, 2 if what == "style.rotation" else 3] = a + ((0 if what == "style.rotation" else 1) - a) * eased(t, *when)
    return [[round(float(v), 3 if j == 3 else 1) for j, v in enumerate(p)] for p in out[:, :4 if move[1] else 2]]


def along(path, done, w, h):
    """The places on a path, in pixels, where a part of its length is done."""
    words, at, pts = re.findall(r"[MLCE]|-?[\d.]+", path), None, []
    while words:
        c = words.pop(0)
        if c == "E":
            break
        p = [(float(words.pop(0)) * w, float(words.pop(0)) * h) for _ in range({"M": 1, "L": 1, "C": 3}[c])]
        if c == "M":
            pts.append(p[0])
        else:
            q = [at, *p] if c == "C" else [at, at, p[0], p[0]]
            for t in np.linspace(0, 1, 200)[1:]:
                pts.append(tuple(sum(b * v[a] for b, v in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), q)) for a in (0, 1)))
        at = p[-1]
    pts = np.array(pts)
    far = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
    return np.stack([np.interp(done * far[-1], far, pts[:, a]) for a in (0, 1)], 1)


def above(slide, plan, k, w, h):
    """The objects in sight that lie over the way of step k (counted from 0), a move."""
    steps = [s for click in plan for s in click]
    same = next(c for c in plan if any(s is steps[k] for s in c))             # what moves at the same click lies on no other
    gone = set().union(*[s[4] for s in steps[k + 1:] if s[2] != "move" or s[3][2]], *[s[4] for s in same if s[2] == "move"])
    way, out, mine = track(steps[k][3], steps[k][1], w, h), set(), []
    for x in slide.shapes:
        if str(x.shape_id) in steps[k][4]:
            mine.append(x)
        elif str(x.shape_id) not in gone and any(m.left + p[0] < x.left + x.width and x.left < m.left + p[0] + m.width and
                                                 m.top + p[1] < x.top + x.height and x.top < m.top + p[1] + m.height for m in mine for p in way):
            out.add(str(x.shape_id))
    return out


def pdf_of(prs, folder, name):
    f = folder / (name + ".pptx")
    prs.save(f)
    subprocess.run(["soffice", "-env:UserInstallation=file://%s/profile-%s" % (folder, name), "--headless", "--convert-to", "pdf",
                    "--outdir", str(folder), str(f)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return fitz.open(folder / (name + ".pdf"))


def alone(src, i, ids, folder, big):
    """Objects of a page cut out with their soft edges: drawn on white and on black, the difference is what shines through."""
    seen = []
    for name, colour in (("white", "FFFFFF"), ("black", "000000")):
        prs = Presentation(src)
        slide, all_ids = prs.slides[i], prs.slides._sldIdLst
        for x in list(slide.shapes):
            if str(x.shape_id) not in ids:
                x._element.getparent().remove(x._element)
        timing = slide._element.find(P + "timing")
        slide._element.remove(timing)
        slide._element.set("showMasterSp", "0")
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = RGBColor.from_string(colour)
        for j in reversed(range(len(all_ids))):
            if j != i:
                all_ids.remove(all_ids[j])
        seen.append(np.asarray(draw(pdf_of(prs, folder, "%s-%d-%s" % (name, i, min(ids)))[0], big), float))
    clear = (seen[0] - seen[1]).mean(2) / 255
    a = np.clip(1 - clear, 0, 1)
    colour = np.clip(seen[1] / np.maximum(a, 1e-3)[..., None], 0, 255)
    return Image.fromarray(np.dstack([colour, a * 255]).round().astype(np.uint8), "RGBA")


def state(src, k, plan, folder, size, only=None, drop=frozenset()):
    """The pages with at least k steps (or one page only), each as it looks after k steps (or without some objects)."""
    prs = Presentation(src)
    ids = prs.slides._sldIdLst
    keep = []
    for i, slide in enumerate(prs.slides):
        steps = [s for click in plan[i] for s in click]
        if k > len(steps) or only not in (None, i):
            continue
        keep.append(i)
        hidden = drop.union(*[s[4] for s in steps[k:] if s[2] != "move" or s[3][2]])
        have = {str(x.shape_id): x for x in slide.shapes}
        assert hidden <= set(have), (i + 1, hidden - set(have))
        for s in steps[:k]:
            if s[2] == "move":                      # it stays where its way ends
                dx, dy = track(s[3], s[1], prs.slide_width, prs.slide_height)[-1][:2]
                for h in s[4]:
                    have[h].left, have[h].top = have[h].left + round(dx), have[h].top + round(dy)
        for h in hidden:
            have[h]._element.getparent().remove(have[h]._element)
        timing = slide._element.find(P + "timing")
        if timing is not None:
            slide._element.remove(timing)
    for i in reversed(range(len(ids))):
        if i not in keep:
            ids.remove(ids[i])
    pdf = pdf_of(prs, folder, "s%d" % k if only is None else "s%d-%d" % (k, only))
    assert len(pdf) == len(keep), "LibreOffice drew %d pages of %d" % (len(pdf), len(keep))
    out = {}
    big = (WIDTH, round(WIDTH * size[1] / size[0]))
    for i, page in zip(keep, pdf):
        out[i] = folder / (("s%d-%d.png" if only is None else "without-%d-%d.png") % (k, i))
        draw(page, big).save(out[i])
        if only is None and k == sum(map(len, plan[i])):             # the finished page once more, as large as its render, to compare the two
            draw(page, size).save(folder / ("end-%d.png" % i))
    return out


def draw(page, size):
    fitz.TOOLS.store_shrink(100)                    # else a picture decoded for one size is used again for the other
    pix = page.get_pixmap(matrix=fitz.Matrix(size[0] / page.rect.width, size[1] / page.rect.height), alpha=False)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples).resize(size)


def unlike(a, b, n=12):
    """The largest difference between the mean colours of two drawings in blocks of n x n pixels. The grain that a second
    scaling leaves in a picture averages out (whole pages: up to 19), a missing page number does not (33 and more)."""
    h, w = (v // n * n for v in a.shape[:2])
    mean = lambda x: x[:h, :w].reshape(h // n, n, w // n, n, 3).mean((1, 3))
    return float(np.abs(mean(a) - mean(b)).max())


def changed(a, b):
    """The rectangle where two drawings of a page differ, or None."""
    d = np.abs(a.astype(np.int16) - b.astype(np.int16)).max(2) > 6
    if not d.any():
        return None
    y, x = np.where(d.any(1))[0], np.where(d.any(0))[0]
    return [int(v) for v in (x[0] // 2 * 2, y[0] // 2 * 2, x[-1] + 1, y[-1] + 1)]      # even corners: WebP keeps colour per 2 pixels


def sound(slide, plan, out, stem, size):
    """The recording on the page: its file, the click that starts it and the place of its button (0 to 1), or None."""
    pics = [s for s in slide.shapes if s._element.find(".//" + MEDIA) is not None]
    if not pics:
        return None
    assert len(pics) == 1, "one recording on a page is supported"
    s, link = pics[0], pics[0]._element.find(".//" + MEDIA)
    part = slide.part.related_part(link.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"))
    f = stem + "." + part.partname.ext
    (out / f).write_bytes(part.blob)
    return dict(file=f, click=1 + [any(x[2] == "sound" for x in c) for c in plan].index(True),
                box=[round(v, 4) for v in (s.left / size[0], s.top / size[1], s.width / size[0], s.height / size[1])])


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


def scripts(prs):
    """The script of every page. A length of time is turned into seconds (a bare number is seconds in a deck that has only
    large ones, else minutes), a time of day stays as it is, and words behind a time become a note of their own."""
    pages = [script(s) for s in prs.slides]
    bare = [int(m[1]) for p in pages for kind, text in p if kind == "time" and (m := re.match(r"(\d+)(?!\d|:| min)", text))]
    unit = 1 if bare and min(bare) >= 20 else 60
    for p in pages:
        for i, (kind, text) in enumerate(p):
            if kind != "time" or re.fullmatch(r"\d+:\d\d", text):
                continue
            m = re.match(r"(half a|one|\d+)( minutes?)?(?: (\d+) seconds)?[,. ]*(.*)", text)
            n = {"half a": .5, "one": 1}.get(m[1]) or int(m[1]) if m else 0
            rest = m[4] if m else text
            p[i] = ["time", round(n * (60 if m[2] else unit) + int(m[3] or 0))] if m else None
            if rest:
                p.append(["note", rest[0].upper() + rest[1:]])
    return [[x for x in p if x] for p in pages]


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
        pages, said = [], scripts(prs)
        for i, slide in enumerate(prs.slides):
            before = np.asarray(Image.open(states[0][i]).convert("RGB"))
            H, W = before.shape[:2]
            first = "%02d.webp" % (i + 1)
            Image.fromarray(before).save(out / first, quality=80, method=5)
            page, k = {"img": first, "clicks": [], "script": said[i],
                       "objects": objects(slide.shapes, dict(text=0, shape=0, picture=0, chart=0, table=0))}, 0
            heard = sound(slide, plan[i], out, "%02d" % (i + 1), (prs.slide_width, prs.slide_height))
            if heard:
                page["sound"] = heard
            for click in plan[i]:
                steps = []
                for start, dur, kind, side, ids in click:
                    k += 1
                    move = {}
                    if kind == "move":
                        cut = alone(folder / "deck.pptx", i, ids, tmp, (W, H))
                        x0, y0, x1, y1 = cut.getchannel("A").point(lambda v: 255 * (v > 2)).getbbox()
                        move = dict(sprite="%02d-%dm.webp" % (i + 1, k), home=[x0, y0], way=track(side, dur, W, H), enter=side[2])
                        if side[1]:                 # it turns or grows around its own middle
                            assert len(ids) == 1, "objects that turn together are not supported"
                            x = next(x for x in slide.shapes if str(x.shape_id) in ids)
                            move["mid"] = [round((x.left + x.width / 2) / prs.slide_width * W), round((x.top + x.height / 2) / prs.slide_height * H)]
                        cut.crop((x0, y0, x1, y1)).save(out / move["sprite"], quality=88, method=5)
                        lid = above(slide, plan[i], k - 1, prs.slide_width, prs.slide_height)
                        if lid:
                            cut = alone(folder / "deck.pptx", i, lid, tmp, (W, H))
                            x0, y0, x1, y1 = cut.getchannel("A").point(lambda v: 255 * (v > 2)).getbbox()
                            move.update(over="%02d-%do.webp" % (i + 1, k), obox=[x0, y0, x1 - x0, y1 - y0])
                            cut.crop((x0, y0, x1, y1)).save(out / move["over"], quality=88, method=5)
                        if not side[2]:             # it was on the page already: what lies under it
                            bare = np.asarray(Image.open(state(folder / "deck.pptx", k - 1, plan, tmp, size, i, frozenset(ids))[i]).convert("RGB"))
                            x0, y0, x1, y1 = changed(before, bare)
                            move.update(under="%02d-%du.webp" % (i + 1, k), ubox=[x0, y0, x1 - x0, y1 - y0])
                            Image.fromarray(bare[y0:y1, x0:x1]).save(out / move["under"], quality=80, method=5)
                    now = np.asarray(Image.open(states[k][i]).convert("RGB"))
                    box = changed(before, now)
                    before = now
                    if box:
                        x0, y0, x1, y1 = box
                        move.update(img="%02d-%d.webp" % (i + 1, k), box=[x0, y0, x1 - x0, y1 - y0])
                        Image.fromarray(now[y0:y1, x0:x1]).save(out / move["img"], quality=80, method=5)
                    if move:                        # else an object that is covered by a later one: nothing to show
                        steps.append(dict(move, at=start, dur=dur, fx=kind, **({"side": side} if kind == "wipe" else {})))
                page["clicks"].append(steps)
            done, mine = (np.array(Image.open(f).convert("RGB")) for f in (final[i], tmp / ("end-%d.png" % i)))
            have = {str(x.shape_id): x for x in slide.shapes}
            for s in (s for click in plan[i] for s in click if s[2] == "move"):
                dx, dy = track(s[3], s[1], size[0], size[1])[-1][:2]
                for x in (have[h] for h in s[4] if abs(dx) + abs(dy) > 1):      # the render shows it before it left
                    l, t, w, h = (v / prs.slide_width * size[0] for v in (x.left, x.top, x.width, x.height))
                    for l, t in ((l, t), (l + dx, t + dy)):
                        done[int(t) - 4:int(t + h) + 5, int(l) - 4:int(l + w) + 5] = mine[int(t) - 4:int(t + h) + 5, int(l) - 4:int(l + w) + 5] = 0
            off = unlike(done, mine)
            assert off < 26, "page %d does not end like the finished render (%.0f)" % (i + 1, off)
            page["off"] = round(off)
            pages.append(page)
    print(name, len(pages), "pages", sum(len(p["clicks"]) for p in pages), "clicks", top, "steps at most; largest difference from the render",
          max(p.pop("off") for p in pages), "of 26")
    for i, f in enumerate(final):
        Image.open(f).convert("RGB").resize((400, round(400 * H / W)), Image.LANCZOS).save(out / ("t%02d.webp" % (i + 1)), quality=78, method=6)
    entry = next(d for d in json.loads((OUT / "catalog.json").read_text(encoding="utf-8"))["decks"] if d["id"] == name)
    for f in entry.get("extra", []):                # a program or a sheet that the talk uses
        shutil.copyfile(folder / f["file"], out / f["file"])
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
