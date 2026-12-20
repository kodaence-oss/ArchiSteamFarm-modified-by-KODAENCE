"""KODAENCE - simple control panel for ArchiSteamFarm.

ArchiSteamFarm is (c) JustArchiNET, Apache License 2.0 - https://github.com/JustArchiNET/ArchiSteamFarm
This control panel and the repository tooling are modifications by KODAENCE. Thank you to the original author.
Your Steam password is never stored: ASF asks for it (and your Steam Guard code) in its own window.
"""
import os, queue, sys, threading, time, tkinter as tk, webbrowser
from tkinter import filedialog, messagebox, ttk

import core

TITLE = "KODAENCE - ArchiSteamFarm control panel"
CREDIT = "ArchiSteamFarm by JustArchiNET (Apache 2.0) - modified by KODAENCE"


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(TITLE)
        self.geometry("760x640")
        self.minsize(680, 560)
        self.q = queue.Queue()
        self.idler = None
        s = core.load_settings()
        self.v = {
            "login": tk.StringVar(value=s["login"]),
            "hours": tk.IntVar(value=s["hours_until_card_drops"]),
            "boosters": tk.BooleanVar(value=s["auto_open_boosters"]),
            "games": tk.StringVar(value=s["games_file"]),
            "gmin": tk.IntVar(value=s["group_min"]), "gmax": tk.IntVar(value=s["group_max"]),
            "tmin": tk.DoubleVar(value=s["minutes_min"]), "tmax": tk.DoubleVar(value=s["minutes_max"]),
            "random": tk.BooleanVar(value=s["random_timers"]),
        }
        self.status = tk.StringVar(value="ASF: checking...")
        self._build_ui()
        self.after(100, self._pump)
        self.after(500, self._poll_status)
        self.protocol("WM_DELETE_WINDOW", self._close)

    # ---- layout -------------------------------------------------------------------------------
    def _build_ui(self):
        pad = {"padx": 10, "pady": 5}
        ttk.Label(self, text="KODAENCE", font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=10, pady=(10, 0))
        ttk.Label(self, text=CREDIT, foreground="#555").pack(anchor="w", padx=10)

        f1 = ttk.LabelFrame(self, text="1. Your account")
        f1.pack(fill="x", **pad)
        ttk.Label(f1, text="Steam login name:").grid(row=0, column=0, sticky="w", padx=8, pady=4)
        self.login_entry = ttk.Entry(f1, textvariable=self.v["login"], width=30)
        self.login_entry.grid(row=0, column=1, sticky="w", pady=4)
        ttk.Label(f1, text="Hours until card drops:").grid(row=0, column=2, sticky="e", padx=(20, 4))
        ttk.Spinbox(f1, from_=0, to=24, width=4, textvariable=self.v["hours"]).grid(row=0, column=3, sticky="w")
        ttk.Checkbutton(f1, text="Open booster packs automatically", variable=self.v["boosters"]).grid(
            row=1, column=0, columnspan=4, sticky="w", padx=8)
        ttk.Label(f1, foreground="#555", wraplength=700, text=(
            "Your password is NOT entered or saved here. When ASF starts it opens its own window and asks for your "
            "password and Steam Guard code - type them there. Set hours to 0 if your games drop cards in the first "
            "30 minutes.")).grid(row=2, column=0, columnspan=4, sticky="w", padx=8, pady=(2, 6))

        f2 = ttk.LabelFrame(self, text="2. Farm trading cards (ASF)")
        f2.pack(fill="x", **pad)
        self.start_btn = ttk.Button(f2, text="Start ASF", command=self.on_start_asf)
        self.start_btn.grid(row=0, column=0, padx=8, pady=6)
        self.stop_btn = ttk.Button(f2, text="Stop ASF", command=self.on_stop_asf)
        self.stop_btn.grid(row=0, column=1, padx=4)
        ttk.Label(f2, textvariable=self.status).grid(row=0, column=2, padx=14)

        f3 = ttk.LabelFrame(self, text="3. Random idler (needs ASF running and logged in)")
        f3.pack(fill="x", **pad)
        ttk.Label(f3, text="Game list:").grid(row=0, column=0, sticky="w", padx=8, pady=4)
        ttk.Entry(f3, textvariable=self.v["games"], width=52).grid(row=0, column=1, columnspan=3, sticky="we")
        ttk.Button(f3, text="Browse...", command=self.on_browse).grid(row=0, column=4, padx=4)
        ttk.Button(f3, text="Edit list", command=self.on_edit_list).grid(row=0, column=5, padx=4)
        ttk.Label(f3, text="Games at once (1-32):  from").grid(row=1, column=0, sticky="w", padx=8)
        ttk.Spinbox(f3, from_=1, to=32, width=4, textvariable=self.v["gmin"]).grid(row=1, column=1, sticky="w")
        ttk.Label(f3, text="to").grid(row=1, column=2)
        ttk.Spinbox(f3, from_=1, to=32, width=4, textvariable=self.v["gmax"]).grid(row=1, column=3, sticky="w")
        ttk.Label(f3, text="Minutes per round:  from").grid(row=2, column=0, sticky="w", padx=8, pady=4)
        ttk.Spinbox(f3, from_=0.1, to=600, increment=1, width=6, textvariable=self.v["tmin"]).grid(row=2, column=1, sticky="w")
        ttk.Label(f3, text="to").grid(row=2, column=2)
        ttk.Spinbox(f3, from_=0.1, to=600, increment=1, width=6, textvariable=self.v["tmax"]).grid(row=2, column=3, sticky="w")
        ttk.Checkbutton(f3, text="Random timer", variable=self.v["random"]).grid(row=2, column=4, columnspan=2)
        self.idle_start = ttk.Button(f3, text="Start idler", command=self.on_start_idler)
        self.idle_start.grid(row=3, column=0, padx=8, pady=6, sticky="w")
        self.idle_stop = ttk.Button(f3, text="Stop idler", command=self.on_stop_idler, state="disabled")
        self.idle_stop.grid(row=3, column=1, sticky="w")

        f4 = ttk.LabelFrame(self, text="Log")
        f4.pack(fill="both", expand=True, **pad)
        self.logbox = tk.Text(f4, height=8, wrap="word", state="disabled")
        sb = ttk.Scrollbar(f4, command=self.logbox.yview)
        self.logbox.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.logbox.pack(fill="both", expand=True)
        link = ttk.Label(self, text="Original project: github.com/JustArchiNET/ArchiSteamFarm", foreground="#0645ad", cursor="hand2")
        link.pack(anchor="w", padx=10, pady=(0, 8))
        link.bind("<Button-1>", lambda e: webbrowser.open("https://github.com/JustArchiNET/ArchiSteamFarm"))

    # ---- helpers ------------------------------------------------------------------------------
    def log(self, msg):
        self.q.put(str(msg))

    def _pump(self):
        try:
            while True:
                msg = self.q.get_nowait()
                self.logbox.configure(state="normal")
                self.logbox.insert("end", msg + "\n")
                self.logbox.see("end")
                self.logbox.configure(state="disabled")
        except queue.Empty:
            pass
        self.after(100, self._pump)

    def _poll_status(self):
        self.status.set("ASF: running" if core.asf_running() else "ASF: not running")
        if self.idler is not None and not self.idler.is_alive():
            self.idler = None
            self.idle_start.configure(state="normal")
            self.idle_stop.configure(state="disabled")
        self.after(2000, self._poll_status)

    def settings(self):
        g = self.v
        return {"login": g["login"].get().strip(), "hours_until_card_drops": g["hours"].get(),
                "auto_open_boosters": g["boosters"].get(), "games_file": g["games"].get(),
                "group_min": g["gmin"].get(), "group_max": g["gmax"].get(),
                "minutes_min": g["tmin"].get(), "minutes_max": g["tmax"].get(), "random_timers": g["random"].get()}

    def _guard(self, fn):
        try:
            fn()
        except Exception as e:
            messagebox.showerror("KODAENCE", str(e))

    # ---- actions ------------------------------------------------------------------------------
    def on_start_asf(self):
        self._guard(self._start_asf)

    def _start_asf(self):
        if core.asf_running():
            messagebox.showinfo("KODAENCE", "ASF is already running.")
            return
        s = self.settings()
        if not s["login"]:
            raise ValueError("Enter your Steam login name first.")
        core.save_settings(s)
        if not core.built() and not core.have_dotnet():
            if messagebox.askyesno("KODAENCE", "The .NET SDK is needed to build ASF and was not found.\n\nOpen the download page?"):
                webbrowser.open(core.DOTNET_URL)
            return
        self.start_btn.configure(state="disabled")

        def work():
            try:
                if not core.built() and not core.build_asf(self.log):
                    return
                core.write_configs(s)
                core.start_asf()
                self.log("ASF is starting in its own window. Type your Steam password and Steam Guard code THERE.")
            except Exception as e:
                self.log(f"Could not start ASF: {e}")
            finally:
                self.after(0, lambda: self.start_btn.configure(state="normal"))
        threading.Thread(target=work, daemon=True).start()

    def on_stop_asf(self):
        def work():
            try:
                self.log("Stopping ASF: " + core.stop_asf())
            except Exception as e:
                self.log(f"Could not reach ASF (is it running?): {e}")
        threading.Thread(target=work, daemon=True).start()

    def on_browse(self):
        p = filedialog.askopenfilename(title="Choose your app ID list", filetypes=[("Text or JSON", "*.txt *.json"), ("All", "*.*")])
        if p:
            self.v["games"].set(p)

    def on_edit_list(self):
        p = self.v["games"].get()
        if not os.path.exists(p):
            if messagebox.askyesno("KODAENCE", "That list doesn't exist yet. Create it (one Steam app ID per line)?"):
                with open(p, "w", encoding="utf-8") as f:
                    f.write("# One Steam app ID per line\n")
            else:
                return
        os.startfile(p) if core.WIN else webbrowser.open(p)

    def on_start_idler(self):
        self._guard(self._start_idler)

    def _start_idler(self):
        s = self.settings()
        ids = core.load_ids(s["games_file"]) if os.path.exists(s["games_file"]) else []
        if not ids:
            raise ValueError("The game list is empty or missing. Use 'Edit list' to add Steam app IDs (one per line).")
        tmin = float(s["minutes_min"])
        tmax = float(s["minutes_max"]) if s["random_timers"] else tmin
        self.idler = core.Idler(ids, int(s["group_min"]), int(s["group_max"]), tmin, tmax, self.log)
        core.save_settings(s)
        self.idler.start()
        self.idle_start.configure(state="disabled")
        self.idle_stop.configure(state="normal")

    def on_stop_idler(self):
        if self.idler:
            self.idler.stop()
        self.idle_stop.configure(state="disabled")

    def _close(self):
        if self.idler:
            self.idler.stop()
        self.destroy()


def selftest(out):
    app = App()
    app.update()
    ok = all([app.login_entry.winfo_exists(), app.start_btn.winfo_exists(), app.idle_start.winfo_exists(),
              app.logbox.winfo_exists(), "KODAENCE" in app.title(), app.winfo_width() > 300])
    app.log("selftest log line")
    for _ in range(15):          # the log box fills on a 100 ms timer
        app.update()
        time.sleep(0.05)
    shown = app.logbox.get("1.0", "end").strip() == "selftest log line"
    app.destroy()
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"widgets: {ok}\nlog box works: {shown}\nSELFTEST {'OK' if ok and shown else 'FAILED'}\n")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest(sys.argv[sys.argv.index("--selftest") + 1])
    else:
        try:
            App().mainloop()
        except Exception as e:
            messagebox.showerror("KODAENCE", f"Something went wrong:\n{e}")
