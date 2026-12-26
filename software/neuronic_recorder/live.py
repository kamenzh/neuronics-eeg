"""Live view in its own window and its own process.

It uses tkinter, which comes with Python on Windows: nothing to install, and lines are all it has to draw.
The recorder only puts blocks into a short queue and never waits. If the window is slow, frozen or closed,
blocks are left out of the picture (and shown as a gap there), never out of the files.
"""

from __future__ import annotations

import multiprocessing
import queue

import numpy as np

from . import proto4 as p

WINDOW_S = 5
QUEUE_BLOCKS = 200
COLOURS = ("#4fc3f7", "#aed581", "#ffb74d", "#f06292", "#ba68c8", "#fff176")


class Picture:
    """What the window shows, without any drawing, so that it can be tested."""

    def __init__(self) -> None:
        self.key: tuple | None = None
        self.synthetic = False
        self.gaps = self.missing = 0
        self.index = np.empty(0, np.int64)
        self.uv = np.empty((0, 6))
        self.note = "waiting for samples"
        self.flagged = 0
        self.last_warning = ""
        self.alerts: list[int] = []

    def add(self, block: tuple) -> None:
        key, synthetic, index, uv, note, *extra = block
        if key != self.key:  # a new recording starts with an empty picture, nothing is joined
            self.key, self.gaps, self.missing = key, 0, 0
            self.index, self.uv = np.empty(0, np.int64), np.empty((0, uv.shape[1]))
            self.flagged, self.last_warning, self.alerts = 0, "", []
        self.synthetic, self.note = synthetic, note
        # Classify in the display process. The receive thread never waits for this.
        if extra and extra[0] is not None:
            status, limit = extra
            masks = p.status_faults(status, synthetic=synthetic)
            rail = (np.abs(uv) >= limit).any(axis=1)
            bad = masks.any(axis=1) | rail
            if bad.any():
                self.flagged += int(bad.sum())
                self.alerts.extend(index[bad].tolist())
                bits = int(np.bitwise_or.reduce(masks.ravel()))
                reasons = [name for flag, name in ((p.LOW_POWER, "GPIO2 power-good low"),
                                                   (p.BAD_SLOT, "wrong slot"), (p.BAD_PREFIX, "status prefix"))
                           if bits & flag]
                if rail.any():
                    reasons.append("near ADC rail")
                self.last_warning = f"#{self.alerts[-1]}: " + ", ".join(reasons)
        self.alerts = [at for at in self.alerts if at > index[-1] - WINDOW_S * p.SPS]
        joined = np.concatenate([self.index[-1:] if len(self.index) else [-1], index])
        jumps = np.diff(joined)
        self.gaps += int((jumps > 1).sum())
        self.missing += int((jumps[jumps > 1] - 1).sum())
        self.index = np.concatenate([self.index, index])
        self.uv = np.concatenate([self.uv, uv])
        keep = self.index > self.index[-1] - WINDOW_S * p.SPS
        self.index, self.uv = self.index[keep], self.uv[keep]

    @property
    def signs(self) -> list[str]:
        return ["BENCH ONLY - NO ELECTRODES ON PEOPLE"] + ["SYNTHETIC - NOT A MEASUREMENT"] * self.synthetic

    @property
    def warning(self) -> str:
        return (f"{self.flagged} flagged samples. Latest flagged block through {self.last_warning}. "
                "Check issues.csv before use.") if self.flagged else ""

    def pieces(self) -> list[slice]:
        """Stretches without a gap. Between them the line is broken."""
        breaks = np.flatnonzero(np.diff(self.index) != 1) + 1
        edges = [0, *breaks.tolist(), len(self.index)]
        return [slice(a, b) for a, b in zip(edges, edges[1:]) if b > a]

    def gap_spans(self) -> list[tuple[int, int]]:
        """(index before, index after) of every gap in the window."""
        breaks = np.flatnonzero(np.diff(self.index) != 1)
        return [(int(self.index[i]), int(self.index[i + 1])) for i in breaks]


def _window(blocks) -> None:
    import tkinter as tk

    root = tk.Tk()
    root.title("Neuronic live view - bench only")
    root.geometry("1100x720")
    signs = tk.Label(root, font=("Segoe UI", 20, "bold"), fg="white", bg="#b71c1c")
    signs.pack(fill="x")
    warning = tk.Label(root, anchor="w", font=("Segoe UI", 11, "bold"), fg="#a11c13")
    warning.pack(fill="x")
    bar = tk.Frame(root)
    bar.pack(fill="x")
    status = tk.Label(bar, anchor="w", font=("Segoe UI", 11))
    status.pack(side="left", fill="x", expand=True)
    scale = tk.IntVar(value=100)
    tk.Label(bar, text="+/- uV per channel:").pack(side="left")
    tk.OptionMenu(bar, scale, 10, 20, 50, 100, 200, 500, 1000, 5000).pack(side="left")
    canvas = tk.Canvas(root, bg="#101418", highlightthickness=0)
    canvas.pack(fill="both", expand=True)
    picture = Picture()

    def draw() -> None:
        try:
            for _ in range(QUEUE_BLOCKS):
                picture.add(blocks.get_nowait())
        except queue.Empty:
            pass
        except (EOFError, OSError):
            root.destroy()
            return
        signs.config(text="      ".join(picture.signs))
        warning.config(text=picture.warning)
        status.config(text=f"  {picture.note}    gaps: {picture.gaps}, missing samples: {picture.missing}",
                      fg="#b71c1c" if picture.gaps else "black")
        canvas.delete("all")
        width, height, channels = canvas.winfo_width() - 70, canvas.winfo_height(), picture.uv.shape[1]
        if len(picture.index):
            left = picture.index[-1] - WINDOW_S * p.SPS
            x = 70 + (picture.index - left) * width / (WINDOW_S * p.SPS)
            row = height / channels
            for before, after in picture.gap_spans():
                a, b = (70 + (i - left) * width / (WINDOW_S * p.SPS) for i in (before, after))
                canvas.create_rectangle(a, 0, max(b, a + 2), height, fill="#5d1515", outline="")
            for at in picture.alerts:
                xx = 70 + (at - left) * width / (WINDOW_S * p.SPS)
                canvas.create_line(xx, 0, xx, height, fill="#983a19", width=2)
            for c in range(channels):
                middle, offset = row * (c + 0.5), float(np.median(picture.uv[:, c]))
                y = middle - np.clip((picture.uv[:, c] - offset) / scale.get(), -1, 1) * row / 2
                canvas.create_text(6, middle, anchor="w", fill="white", text=f"ch {c + 1}\n{offset:.0f} uV")
                for piece in picture.pieces():
                    if piece.stop - piece.start > 1:
                        points = np.column_stack([x[piece], y[piece]]).ravel().tolist()
                        canvas.create_line(points, fill=COLOURS[c % 6])
        root.after(100, draw)

    draw()
    root.mainloop()


class LiveView:
    """The recorder's side. `show` returns at once, always."""

    def __init__(self, target=_window) -> None:
        context = multiprocessing.get_context("spawn")
        self._blocks = context.Queue(QUEUE_BLOCKS)
        self._blocks.cancel_join_thread()  # a full queue must not hold up the end of the program
        self._process = context.Process(target=target, args=(self._blocks,), daemon=True)
        self._process.start()
        self.left_out = 0

    def show(self, packet: p.Packet, content) -> None:
        if packet.kind != p.DATA:
            return
        note = (f"recording {packet.session}.{packet.epoch}, {p.MODES[content.mode]}, gain {content.gain}, "
                f"BIAS {'off' if content.bias == p.BIAS_OFF else content.bias}")
        try:
            self._blocks.put_nowait((packet.key, packet.synthetic, content.index.astype(np.int64),
                                     content.codes * p.uv_per_code(content.gain), note, content.status,
                                     (2**23 - 16) * p.uv_per_code(content.gain)))
        except (queue.Full, ValueError, OSError):
            self.left_out += 1

    @property
    def open(self) -> bool:
        return self._process.is_alive()

    def close(self) -> None:
        self._blocks.close()
        self._process.terminate()
        self._process.join(timeout=5)
