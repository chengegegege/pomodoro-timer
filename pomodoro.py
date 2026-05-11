import tkinter as tk
from tkinter import messagebox
import time


class PomodoroTimer:
    WORK_SECONDS = 25 * 60
    BREAK_SECONDS = 5 * 60

    BG = "#1a1a2e"
    BG_RING = "#2a2a4a"
    WORK_ACCENT = "#e94560"
    BREAK_ACCENT = "#0f9b8e"
    TEXT = "#ffffff"
    TEXT_DIM = "#8888aa"
    BTN_WORK = "#e94560"
    BTN_WORK_HOVER = "#c73a52"
    BTN_PAUSE = "#f5a623"
    BTN_PAUSE_HOVER = "#d4901e"
    BTN_RESET = "#3a3a5c"
    BTN_RESET_HOVER = "#4a4a6c"

    CANVAS_SIZE = 260
    RING_WIDTH = 8

    def __init__(self, root):
        self.root = root
        self.root.title("番茄钟")
        self.root.geometry("400x500")
        self.root.resizable(False, False)
        self.root.configure(bg=self.BG)

        self.is_running = False
        self.is_work = True
        self.end_time = None
        self.paused_remaining = None
        self.pomodoro_count = 0
        self._last_displayed = -1

        self._build_ui()
        self._apply_mode_theme()
        self._update_display()

    @property
    def _mode_seconds(self):
        return self.WORK_SECONDS if self.is_work else self.BREAK_SECONDS

    @property
    def _accent(self):
        return self.WORK_ACCENT if self.is_work else self.BREAK_ACCENT

    def _build_ui(self):
        self.mode_label = tk.Label(
            self.root, text="专注", font=("Microsoft YaHei", 18),
            fg=self.WORK_ACCENT, bg=self.BG
        )
        self.mode_label.pack(pady=(35, 0))

        cx = cy = self.CANVAS_SIZE / 2
        ring_r = (self.CANVAS_SIZE - self.RING_WIDTH) / 2
        self._ring_bbox = (cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r)

        self.canvas = tk.Canvas(
            self.root, width=self.CANVAS_SIZE, height=self.CANVAS_SIZE,
            bg=self.BG, highlightthickness=0
        )
        self.canvas.pack(pady=(15, 0))

        self.canvas.create_oval(
            *self._ring_bbox,
            outline=self.BG_RING, width=self.RING_WIDTH
        )
        self.progress_arc = self.canvas.create_arc(
            *self._ring_bbox,
            start=90, extent=360,
            outline=self.WORK_ACCENT, width=self.RING_WIDTH, style="arc"
        )
        self.time_label = self.canvas.create_text(
            cx, cy - 10,
            text="25:00", font=("Consolas", 48, "bold"), fill=self.TEXT
        )
        self.sub_label = self.canvas.create_text(
            cx, cy + 30,
            text="", font=("Microsoft YaHei", 10), fill=self.TEXT_DIM
        )

        btn_frame = tk.Frame(self.root, bg=self.BG)
        btn_frame.pack(pady=(30, 0))

        btn_base = dict(
            font=("Microsoft YaHei", 12), fg="white", activeforeground="white",
            relief="flat", cursor="hand2", width=10, padx=10, pady=5
        )
        self.start_btn = tk.Button(
            btn_frame, text="开始", bg=self.BTN_WORK,
            activebackground=self.BTN_WORK_HOVER,
            command=self._toggle, **btn_base
        )
        self.start_btn.grid(row=0, column=0, padx=8)

        self.reset_btn = tk.Button(
            btn_frame, text="重置", bg=self.BTN_RESET,
            activebackground=self.BTN_RESET_HOVER,
            command=self._reset, **btn_base
        )
        self.reset_btn.grid(row=0, column=1, padx=8)

        self.count_label = tk.Label(
            self.root, text="0", font=("Consolas", 22, "bold"),
            fg=self.WORK_ACCENT, bg=self.BG
        )
        self.count_label.pack(pady=(25, 0))

        self.count_sub = tk.Label(
            self.root, text="已完成番茄", font=("Microsoft YaHei", 10),
            fg=self.TEXT_DIM, bg=self.BG
        )
        self.count_sub.pack()

    def _apply_mode_theme(self):
        accent = self._accent
        label = "专注" if self.is_work else "休息"
        self.mode_label.config(text=label, fg=accent)
        self.count_label.config(fg=accent)
        self.canvas.itemconfig(self.progress_arc, outline=accent)
        total_mins = self._mode_seconds // 60
        self.canvas.itemconfig(
            self.sub_label, text=f"{label} {total_mins} 分钟"
        )

    def _set_start_btn_idle(self):
        self.start_btn.config(
            text="开始", bg=self.BTN_WORK, activebackground=self.BTN_WORK_HOVER
        )

    def _toggle(self):
        if self.is_running:
            self._pause()
        else:
            self._start()

    def _start(self):
        self.is_running = True
        self.start_btn.config(
            text="暂停", bg=self.BTN_PAUSE, activebackground=self.BTN_PAUSE_HOVER
        )
        remaining = self.paused_remaining if self.paused_remaining is not None else self._mode_seconds
        self.paused_remaining = None
        self.end_time = time.monotonic() + remaining
        self._last_displayed = -1
        self._tick()

    def _pause(self):
        self.is_running = False
        self._set_start_btn_idle()
        self.paused_remaining = max(0, round(self.end_time - time.monotonic()))
        self.end_time = None
        self._last_displayed = -1
        self._update_display()

    def _reset(self):
        self.is_running = False
        self.is_work = True
        self.paused_remaining = None
        self.end_time = None
        self._last_displayed = -1
        self._set_start_btn_idle()
        self._apply_mode_theme()
        self._update_display()

    def _tick(self):
        if not self.is_running:
            return
        remaining = max(0, round(self.end_time - time.monotonic()))
        if remaining != self._last_displayed:
            self._last_displayed = remaining
            self._update_remaining(remaining)
        if remaining <= 0:
            self._on_complete()
            return
        self.root.after(200, self._tick)

    def _on_complete(self):
        self.is_running = False
        if self.is_work:
            self.pomodoro_count += 1
            self.count_label.config(text=str(self.pomodoro_count))
        self.is_work = not self.is_work
        self.paused_remaining = self._mode_seconds
        self.end_time = None
        self._last_displayed = -1
        self._set_start_btn_idle()
        self._apply_mode_theme()
        self._update_display()
        msg = "专注结束！休息 5 分钟吧" if not self.is_work else "休息结束！开始下一个番茄吧"
        messagebox.showinfo("番茄钟", msg)

    def _update_remaining(self, remaining):
        mins, secs = divmod(remaining, 60)
        self.canvas.itemconfig(self.time_label, text=f"{mins:02d}:{secs:02d}")
        extent = 360 * remaining / self._mode_seconds
        self.canvas.itemconfig(self.progress_arc, extent=extent)

    def _update_display(self):
        remaining = self.paused_remaining if self.end_time is None else max(0, round(self.end_time - time.monotonic()))
        if remaining is None:
            remaining = self._mode_seconds
        self._last_displayed = remaining
        self._update_remaining(remaining)


if __name__ == "__main__":
    root = tk.Tk()
    app = PomodoroTimer(root)
    root.mainloop()
