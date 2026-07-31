#!/usr/bin/env python3
"""Verity 5.7.3 简体中文本地生成器。"""

import hashlib
import os
import queue
import shutil
import ssl
import sys
import tempfile
import threading
import urllib.request
from pathlib import Path
from tkinter import BOTH, DISABLED, END, LEFT, NORMAL, RIGHT, X, BooleanVar, StringVar, Tk
from tkinter import filedialog, messagebox, ttk

from patch_verity_zh import patch_jar

try:
    import certifi
except ImportError:  # 源码直接运行时仍可回退到系统证书库
    certifi = None


APP_NAME = "Verity 中文安装器"
OFFICIAL_URL = (
    "https://cdn.modrinth.com/data/on1Y0osD/versions/yAt0wv1Z/verity-5.7.3.jar"
)
OFFICIAL_SIZE = 246_481_139
OFFICIAL_SHA512 = (
    "15cd8d895788f4859ecf442b7a970c8bca3b30db99aa170639b5f003a18b0f0"
    "255bdf5b042eb95a686ac51ecec80afbfeb766654c3471f5cc890664982cd9c81"
)
OUTPUT_SHA256 = "c0e26a1c548d7b869fc5dd8dbb5015db137f065809a6d9abc47fdeefbcc2b51f"
OUTPUT_NAME = "Verity-5.7.3-Forge-1.20.1-完整简体中文-MiMo茉莉.jar"


def resource_path(relative: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1]))
    return base / relative


def sha_file(path: Path, algorithm: str, callback=None) -> str:
    digest = hashlib.new(algorithm)
    total = path.stat().st_size
    done = 0
    with path.open("rb") as stream:
        while chunk := stream.read(4 * 1024 * 1024):
            digest.update(chunk)
            done += len(chunk)
            if callback:
                callback(done, total)
    return digest.hexdigest()


class Installer:
    def __init__(self, root: Tk):
        self.root = root
        self.events = queue.Queue()
        self.running = False
        self.status = StringVar(value="准备就绪")
        self.destination = StringVar(value=str(Path.home() / "Desktop"))
        self.accepted = BooleanVar(value=False)

        root.title(APP_NAME)
        root.geometry("650x470")
        root.minsize(600, 430)
        root.protocol("WM_DELETE_WINDOW", self.close)

        frame = ttk.Frame(root, padding=18)
        frame.pack(fill=BOTH, expand=True)
        ttk.Label(frame, text="Verity 5.7.3 简体中文安装器", font=("Microsoft YaHei UI", 16, "bold")).pack(anchor="w")
        ttk.Label(
            frame,
            text="从 Modrinth 官方 CDN 下载原版，校验 SHA-512 后在本机生成中文版。",
            wraplength=610,
        ).pack(anchor="w", pady=(6, 14))

        notice = (
            "许可说明：Verity JE 为 All Rights Reserved。本工具不包含、不托管也不转售官方 JAR；"
            "生成文件仅供你在获得官方副本后本地使用，请勿再次公开分发。"
        )
        ttk.Label(frame, text=notice, wraplength=610, foreground="#8a3b12").pack(anchor="w", pady=(0, 14))

        row = ttk.Frame(frame)
        row.pack(fill=X)
        ttk.Label(row, text="输出目录：").pack(side=LEFT)
        self.path_entry = ttk.Entry(row, textvariable=self.destination)
        self.path_entry.pack(side=LEFT, fill=X, expand=True, padx=8)
        ttk.Button(row, text="选择…", command=self.choose_destination).pack(side=RIGHT)

        ttk.Checkbutton(
            frame,
            text="我已阅读许可说明，并仅将生成文件用于个人本地使用",
            variable=self.accepted,
            command=self.refresh_button,
        ).pack(anchor="w", pady=(16, 8))

        self.progress = ttk.Progressbar(frame, mode="determinate", maximum=100)
        self.progress.pack(fill=X, pady=(8, 4))
        ttk.Label(frame, textvariable=self.status).pack(anchor="w")

        self.log = __import__("tkinter").Text(frame, height=10, state=DISABLED, wrap="word")
        self.log.pack(fill=BOTH, expand=True, pady=(10, 12))

        actions = ttk.Frame(frame)
        actions.pack(fill=X)
        self.start_button = ttk.Button(actions, text="下载并生成中文版", command=self.start, state=DISABLED)
        self.start_button.pack(side=RIGHT)
        ttk.Button(actions, text="退出", command=self.close).pack(side=RIGHT, padx=(0, 8))
        self.root.after(100, self.poll_events)

    def choose_destination(self):
        selected = filedialog.askdirectory(initialdir=self.destination.get())
        if selected:
            self.destination.set(selected)

    def refresh_button(self):
        self.start_button.configure(state=NORMAL if self.accepted.get() and not self.running else DISABLED)

    def emit(self, kind, *values):
        self.events.put((kind, values))

    def append_log(self, text):
        self.log.configure(state=NORMAL)
        self.log.insert(END, text + "\n")
        self.log.see(END)
        self.log.configure(state=DISABLED)

    def poll_events(self):
        try:
            while True:
                kind, values = self.events.get_nowait()
                if kind == "status":
                    self.status.set(values[0])
                    self.append_log(values[0])
                elif kind == "progress":
                    self.progress.configure(mode="determinate")
                    self.progress["value"] = values[0]
                elif kind == "busy":
                    self.progress.configure(mode="indeterminate")
                    self.progress.start(12)
                elif kind == "done":
                    self.progress.stop()
                    self.progress.configure(mode="determinate")
                    self.progress["value"] = 100
                    self.running = False
                    self.refresh_button()
                    messagebox.showinfo(APP_NAME, f"生成完成：\n{values[0]}")
                elif kind == "error":
                    self.progress.stop()
                    self.running = False
                    self.refresh_button()
                    self.status.set("生成失败")
                    self.append_log("错误：" + values[0])
                    messagebox.showerror(APP_NAME, values[0])
        except queue.Empty:
            pass
        self.root.after(100, self.poll_events)

    def start(self):
        destination = Path(self.destination.get()).expanduser()
        if not destination.is_dir():
            messagebox.showerror(APP_NAME, "请选择已存在的输出目录。")
            return
        self.running = True
        self.refresh_button()
        self.progress["value"] = 0
        threading.Thread(target=self.run, args=(destination,), daemon=True).start()

    def download(self, target: Path):
        request = urllib.request.Request(OFFICIAL_URL, headers={"User-Agent": "Verity-ZH-Installer/1.0.1"})
        context = ssl.create_default_context(cafile=certifi.where()) if certifi else ssl.create_default_context()
        with urllib.request.urlopen(request, timeout=60, context=context) as response, target.open("wb") as output:
            total = int(response.headers.get("Content-Length", OFFICIAL_SIZE))
            done = 0
            while chunk := response.read(1024 * 1024):
                output.write(chunk)
                done += len(chunk)
                self.emit("progress", min(done * 70 / total, 70))

    def run(self, destination: Path):
        try:
            cache_dir = Path(os.environ.get("LOCALAPPDATA", tempfile.gettempdir())) / "VerityZHInstaller" / "cache"
            cache_dir.mkdir(parents=True, exist_ok=True)
            official = cache_dir / "verity-5.7.3.jar"
            if official.exists() and official.stat().st_size == OFFICIAL_SIZE:
                self.emit("status", "发现缓存，正在校验官方 JAR…")
            else:
                self.emit("status", "正在从 Modrinth 官方 CDN 下载 Verity 5.7.3…")
                partial = official.with_suffix(".jar.part")
                partial.unlink(missing_ok=True)
                self.download(partial)
                partial.replace(official)

            actual_source = sha_file(official, "sha512")
            if actual_source != OFFICIAL_SHA512:
                official.unlink(missing_ok=True)
                raise RuntimeError("官方 JAR 的 SHA-512 校验失败，缓存已删除。请重试。")

            self.emit("busy")
            self.emit("status", "官方文件校验通过，正在应用简体中文补丁…")
            output = destination / OUTPUT_NAME
            temporary = destination / (OUTPUT_NAME + ".tmp")
            temporary.unlink(missing_ok=True)
            patch_jar(official, temporary, resource_path("assets/verity/lang/zh_cn.json"))

            self.emit("status", "补丁完成，正在校验最终文件…")
            actual_output = sha_file(temporary, "sha256")
            if actual_output != OUTPUT_SHA256:
                temporary.unlink(missing_ok=True)
                raise RuntimeError(f"生成文件校验失败：{actual_output}")
            if output.exists():
                backup = output.with_suffix(output.suffix + ".bak")
                shutil.copy2(output, backup)
            temporary.replace(output)
            self.emit("done", str(output))
        except Exception as exc:
            self.emit("error", str(exc))

    def close(self):
        if self.running and not messagebox.askyesno(APP_NAME, "任务仍在运行，确定退出吗？"):
            return
        self.root.destroy()


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "--patch-local":
        source = Path(sys.argv[2])
        output = Path(sys.argv[3])
        if sha_file(source, "sha512") != OFFICIAL_SHA512:
            raise RuntimeError("本地测试输入不是已验证的官方 Verity 5.7.3 JAR")
        patch_jar(source, output, resource_path("assets/verity/lang/zh_cn.json"))
        if sha_file(output, "sha256") != OUTPUT_SHA256:
            output.unlink(missing_ok=True)
            raise RuntimeError("本地测试生成结果哈希不匹配")
        return

    root = Tk()
    try:
        root.call("tk", "scaling", 1.25)
    except Exception:
        pass
    Installer(root)
    root.mainloop()


if __name__ == "__main__":
    main()
