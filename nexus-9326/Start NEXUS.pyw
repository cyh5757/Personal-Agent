"""Source launcher for systems with Python 3.11+, Tk and requirements.txt installed."""
import os
import sys
from pathlib import Path
from threading import Thread
import tkinter as tk
from tkinter import messagebox
import webbrowser

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
for k in list(os.environ):
    if k.upper().startswith(("OPENAI_", "LANGCHAIN_", "LANGSMITH_", "OTEL_")):
        del os.environ[k]


def main():
    window = tk.Tk()
    window.title("NEXUS · 논문 연구실")
    window.configure(bg="#111521", padx=28, pady=24)
    try:
        from nexus_resume.wiki_web import Server, Studio, ACTIVE
        server = Server(0, Studio())
    except Exception:
        window.withdraw()
        messagebox.showerror("NEXUS", "실행 환경을 확인하세요. Windows x64에서는 압축 해제 후 Start NEXUS.exe를 엽니다. "
                             "다른 운영체제는 QUICKSTART.md를 참조하세요.")
        return
    link = f"http://{server.host}/"

    def close():
        if server.studio.snapshot()["status"] in ACTIVE and not messagebox.askyesno(
                "연구 중지", "진행 중인 분석을 중지하고 연구실을 종료할까요?"):
            return
        server.studio.stop()
        server.shutdown()
        server.server_close()
        window.destroy()

    tk.Label(window, text="NEXUS   |   논문 연구실", bg="#111521", fg="#8debd3", font=("", 15, "bold")).pack()
    tk.Label(window, text="이 창을 닫으면 연구실이 종료됩니다.\n" + link, bg="#111521", fg="white", pady=16).pack()
    tk.Button(window, text="브라우저에서 열기", command=lambda: webbrowser.open(link)).pack(fill="x")
    window.protocol("WM_DELETE_WINDOW", close)
    Thread(target=server.serve_forever, daemon=True).start()
    window.after(150, lambda: webbrowser.open(link))
    window.mainloop()


if __name__ == "__main__":
    main()
