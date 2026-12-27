#!/usr/bin/env python3
"""Build gallery covers, static player manifests and thumbnails from the existing bilingual example decks.

Run python3 tools/build_examples.py from the site. Requires cwebp and the
dependencies of build_showcase.py. Full-size pages stay with their source PPTX.
"""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image
from pptx import Presentation

from build_showcase import P, objects, scripts

ROOT = Path(__file__).resolve().parent.parent
SLUGS = (
    "transformer-talk", "quarterly-review", "product-launch", "startup-pitch",
    "corporate-training", "kids-ai-explainer", "chengdu", "michael-jackson-king-of-pop",
)


def webp(job):
    source, target, width, quality = job
    subprocess.run(["cwebp", "-quiet", "-resize", str(width), "0", "-q", str(quality), "-m", "6",
                    str(source), "-o", str(target)], check=True)


def build(lang, slug, pool):
    source = ROOT / "templates" / "decks" / lang / slug
    out = ROOT / "showcase" / "examples" / lang / slug
    pptx = source / "template.pptx"
    prs = Presentation(pptx)
    images = [source / "render" / f"slide{i:02d}.png" for i in range(1, len(prs.slides) + 1)]
    if not images or sorted((source / "render").glob("slide*.png")) != images:
        raise ValueError(f"{source}: slide renders do not match the source slides")
    with Image.open(images[0]) as im:
        width, height = im.size
    if abs(width - height * prs.slide_width / prs.slide_height) > 1:
        raise ValueError(f"{source}: slide and render aspect ratios differ")

    cover = ROOT / "showcase" / "covers" / "examples" / lang / f"{slug}.webp"
    cover.parent.mkdir(parents=True, exist_ok=True)
    pages, jobs = [], [(images[0], cover, 960, 86)]
    for i, (slide, image, notes) in enumerate(zip(prs.slides, images, scripts(prs)), 1):
        if slide._element.find(P + "timing") is not None:
            raise ValueError(f"{source}, slide {i}: static playback cannot reproduce timed builds")
        with Image.open(image) as im:
            if im.size != (width, height):
                raise ValueError(f"{image}: inconsistent render size")
        counts = objects(slide.shapes, dict(text=0, shape=0, picture=0, chart=0, table=0))
        pages.append(dict(img=image.relative_to(source).as_posix(), clicks=[], script=notes, objects=counts))
        jobs.append((image, out / f"t{i:02d}.webp", 400, 78))

    out.mkdir(parents=True, exist_ok=True)
    list(pool.map(webp, jobs))
    play = dict(w=width, h=height, bytes=pptx.stat().st_size, pages=pages)
    (out / "play.json").write_text(json.dumps(play, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{lang}/{slug}: {len(pages)} pages, {sum(bool(p['script']) for p in pages)} with notes")


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=4) as workers:
        for language in ("zh", "en"):
            for name in SLUGS:
                build(language, name, workers)
