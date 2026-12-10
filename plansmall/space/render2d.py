import argparse
import json
import os
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont

from tabletop_sim.api import generate, optimal_plan
from tabletop_sim.simulator import extract_plan, trace

W, H = 760, 480
BOXES = {"shelf": (270, 44, 490, 190), "left": (20, 200, 260, 400), "center": (270, 200, 490, 400), "right": (500, 200, 740, 400)}
GRIPPER = (20, 44, 260, 190)
STATUS = (500, 44, 740, 190)
RGB = {"red": (214, 48, 49), "blue": (9, 132, 227), "green": (0, 168, 107), "yellow": (241, 196, 15), "purple": (142, 68, 173), "orange": (230, 126, 34)}
INK = (40, 40, 40)
OK = (0, 150, 70)
BAD = (220, 30, 30)
GOAL_MISS = (150, 150, 150)
BLOCK = 40
STEP = (6, -28)


@lru_cache
def _font(size):
    return ImageFont.load_default(size=size)


def _fade(c):
    return tuple((v + 2 * 200) // 3 for v in c)


def _suffix(name):
    tail = name.rsplit("_", 1)[-1]
    return tail if tail.isdigit() else ""


def _layout(objs, held):
    tops = {}
    for i, (_, on, _, _) in enumerate(objs):
        if on != -1:
            tops[on] = i
    piles = {}
    for i, (_, on, _, _) in enumerate(objs):
        if i == held or on != -1:
            continue
        pile = [i]
        while pile[-1] in tops:
            pile.append(tops[pile[-1]])
        piles[i] = pile
    return piles


class _Painter:
    def __init__(self, scene, state, s):
        self.objs = scene.objects
        self.held, self.state = state
        self.piles = _layout(self.state, self.held)
        self.s = s
        self.img = Image.new("RGB", (W, H), "white")
        self.d = ImageDraw.Draw(self.img)

    def block(self, i, x, y, faded=False, size=None):
        o = self.objs[i]
        b = size or round(BLOCK * self.s)
        c = _fade(RGB[o.color]) if faded else RGB[o.color]
        edge = _fade(INK) if faded else INK
        if o.kind == "cube":
            self.d.rectangle((x, y, x + b, y + b), fill=c, outline=edge, width=2)
        else:
            self.d.ellipse((x, y, x + b, y + b), fill=c, outline=edge, width=2)
        tag = _suffix(o.name)
        if tag:
            self.d.text((x + b / 2, y + b / 2), tag, fill="white", font=_font(max(10, b // 3)), anchor="mm")

    def pile_size(self, i):
        b = round(BLOCK * self.s)
        n = len(self.piles[i]) - 1
        return b + n * STEP[0] * self.s, b - n * STEP[1] * self.s

    def pile(self, i, x, y, faded=False):
        n = len(self.piles[i]) - 1
        y += -n * STEP[1] * self.s
        for k, j in enumerate(self.piles[i]):
            self.block(j, x + k * STEP[0] * self.s, y + k * STEP[1] * self.s, faded)

    def contents(self, c):
        return [i for i in self.piles if self.state[i][2] == c and self.state[i][1] == -1]

    def label(self, c):
        o = self.objs[c]
        closed = o.kind == "drawer" and not self.state[c][3]
        return o.name.replace("_", " ") + (" (closed)" if closed else "")

    def container_size(self, c):
        pad = 10 * self.s
        inner = [self.pile_size(i) for i in self.contents(c)]
        w = sum(p[0] for p in inner) + pad * (len(inner) + 1)
        h = max([p[1] for p in inner], default=0) + 2 * pad
        return max(w, 100 * self.s, self.d.textlength(self.label(c), font=_font(11)) + 4), max(h, 64 * self.s)

    def container(self, c, x, y):
        o = self.objs[c]
        w, h = self.container_size(c)
        closed = o.kind == "drawer" and not self.state[c][3]
        if o.kind == "bowl":
            self.d.ellipse((x, y, x + w, y + h), fill=_fade(RGB[o.color]), outline=RGB[o.color], width=4)
        else:
            fill = (110, 110, 110) if closed else (245, 240, 230)
            self.d.rectangle((x, y, x + w, y + h), fill=fill, outline=RGB[o.color], width=5)
        pad = 10 * self.s
        cx = x + pad
        for i in self.contents(c):
            pw, ph = self.pile_size(i)
            self.pile(i, cx, y + h - pad - ph, faded=closed)
            cx += pw + pad
        self.d.text((x + w / 2, y + h + 2), self.label(c), fill=INK, font=_font(11), anchor="ma")

    def region(self, r):
        x0, y0, x1, y1 = BOXES[r]
        roots = [i for i in self.piles if self.state[i][0] == r and self.state[i][2] == -1]
        gap = 12 * self.s
        x, y, row = x0 + gap, y0 + 22, 0
        fits = True
        for i in roots:
            kind = self.objs[i].kind
            w, h = self.container_size(i) if kind in ("bowl", "drawer") else self.pile_size(i)
            h += 16 if kind in ("bowl", "drawer") else 0
            if x + w > x1 - gap and x > x0 + gap:
                x, y, row = x0 + gap, y + row + gap, 0
            fits = fits and y + h <= y1 and x + w <= x1
            if kind in ("bowl", "drawer"):
                self.container(i, x, y)
            else:
                self.pile(i, x, y)
            x += w + gap
            row = max(row, h)
        return fits

    def paint(self):
        for r, (x0, y0, x1, y1) in BOXES.items():
            self.d.rectangle((x0, y0, x1, y1), fill=(235, 222, 200) if r == "shelf" else (246, 243, 236), outline=(190, 180, 160), width=2)
            self.d.text((x0 + 8, y0 + 5), r, fill=(120, 110, 90), font=_font(13))
        x0, y0, x1, y1 = GRIPPER
        self.d.rectangle(GRIPPER, outline=(190, 180, 160), width=2)
        self.d.text((x0 + 8, y0 + 5), "gripper", fill=(120, 110, 90), font=_font(13))
        if self.held == -1:
            self.d.text(((x0 + x1) / 2, (y0 + y1) / 2 + 8), "empty", fill=GOAL_MISS, font=_font(14), anchor="mm")
        else:
            self.block(self.held, x0 + 20, y0 + 40, size=BLOCK)
            self.d.text((x0 + 72, y0 + 60), self.objs[self.held].name.replace("_", " "), fill=INK, font=_font(14), anchor="lm")
        return all([self.region(r) for r in BOXES])


def _fit(scene, states):
    for s in (1.0, 0.8, 0.62, 0.5):
        if all(_Painter(scene, st, s).paint() for st in states):
            return s
    return 0.42


def _step_text(step):
    args = ", ".join(f"{k}={v}" for k, v in step.items() if k != "op")
    return f"{step.get('op')}({args})"


def _wrap(d, text, font, width):
    lines, cur = [], ""
    for word in text.split():
        nxt = f"{cur} {word}".strip()
        if d.textlength(nxt, font=font) > width and cur:
            lines.append(cur)
            cur = word
        else:
            cur = nxt
    return lines + [cur]


def _frame(scene, s, state, caption, status, n, total, color=None):
    p = _Painter(scene, state, s)
    p.paint()
    d = p.d
    x0, y0, x1, y1 = STATUS
    d.rectangle(STATUS, outline=(190, 180, 160), width=2)
    d.text((x0 + 8, y0 + 5), f"step {n}/{total}", fill=(120, 110, 90), font=_font(13))
    if status:
        d.text(((x0 + x1) / 2, (y0 + y1) / 2 + 10), status, fill=color, font=_font(20), anchor="mm")
    if status == "SUCCESS":
        d.line([(x1 - 52, y0 + 28), (x1 - 40, y0 + 40), (x1 - 18, y0 + 14)], fill=OK, width=6)
    font = _font(14)
    for k, line in enumerate(_wrap(d, caption, font, W - 40)[:3]):
        d.text((20, 412 + 20 * k), line, fill=BAD if color == BAD else INK, font=font)
    if color:
        d.rectangle((0, 0, W - 1, H - 1), outline=color, width=10)
    d.text((W / 2, 12), f"seed {scene.seed}, {scene.difficulty}", fill=GOAL_MISS, font=_font(12), anchor="ma")
    return p.img


def render_frames(scene, plan_text):
    states, res = trace(scene, plan_text)
    s = _fit(scene, states)
    if not res.parsed:
        return [_frame(scene, s, states[0], f"output could not be parsed: {res.first_error}", "UNPARSEABLE", 0, 0, BAD)]
    plan = extract_plan(plan_text)
    total = len(plan)
    frames = [_frame(scene, s, states[0], f"Instruction: {scene.instruction}", "", 0, total)]
    for k in range(1, len(states)):
        frames.append(_frame(scene, s, states[k], f"{k}. {_step_text(plan[k - 1])}", "", k, total))
    if res.n_illegal:
        k = len(states)
        frames.append(_frame(scene, s, states[-1], f"{k}. {_step_text(plan[k - 1])}  ILLEGAL: {res.first_error}", "ILLEGAL", k, total, BAD))
    elif res.success:
        frames[-1] = _frame(scene, s, states[-1], f"{total}. {_step_text(plan[-1])}" if total else "empty plan", "SUCCESS", total, total, OK)
    else:
        frames.append(_frame(scene, s, states[-1], f"Instruction: {scene.instruction}", "GOAL NOT MET", total, total, GOAL_MISS))
    return frames


def save_gif(frames, path, ms=900):
    durations = [ms] * (len(frames) - 1) + [ms * 3]
    frames[0].save(path, format="GIF", save_all=True, append_images=frames[1:], duration=durations, loop=0)


def _demo_cases():
    cases = []
    for diff in ("easy", "medium", "hard", "heldout"):
        s = generate(0, diff)
        cases.append((f"{diff}_optimal", s, json.dumps({"plan": optimal_plan(s)})))
    s = generate(1, "hard")
    base = next(o.name for o in s.objects if o.on is None and any(p.on == o.name for p in s.objects))
    cases.append(("hard_illegal", s, json.dumps({"plan": [{"op": "grasp", "obj": base}]})))
    return cases


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    for name, scene, text in _demo_cases():
        path = os.path.join(args.out, f"{name}.gif")
        save_gif(render_frames(scene, text), path)
        print(path)
