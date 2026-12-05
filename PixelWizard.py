"""PixelWizard desktop image upscaler."""
from pathlib import Path
from queue import Queue, Empty
from threading import Thread
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import time
from output_paths import reserve_output

def main():
    import torch
    from PIL import Image, ImageOps
    from RealESRGAN import RealESRGAN
    import psutil

    root = tk.Tk()
    root.title("PixelWizard")
    root.geometry("660x440")
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    paths = []
    events = Queue()
    busy = False
    model_cache = {}
    scale = tk.StringVar(value="4")
    output = tk.StringVar(value=str(Path.cwd() / "output"))
    status = tk.StringVar(value="Select images to begin.")
    resources = tk.StringVar()
    panel = ttk.Frame(root, padding=16)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="PixelWizard | AI Image Upscaler", font=("TkDefaultFont", 16)).pack(anchor="w")
    listing = tk.Listbox(panel, height=8)
    listing.pack(fill="both", expand=True, pady=10)

    def add():
        for path in filedialog.askopenfilenames(filetypes=[("Images", "*.png *.jpg *.jpeg *.webp")]):
            if path not in paths:
                paths.append(path)
                listing.insert(tk.END, path)

    def clear():
        paths.clear()
        listing.delete(0, tk.END)

    def choose():
        directory = filedialog.askdirectory()
        if directory:
            output.set(directory)

    controls = ttk.Frame(panel)
    controls.pack(fill="x")
    add_button = ttk.Button(controls, text="Add images", command=add)
    add_button.pack(side="left")
    clear_button = ttk.Button(controls, text="Clear", command=clear)
    clear_button.pack(side="left")
    ttk.Label(controls, text="Scale:").pack(side="left", padx=8)
    scale_box = ttk.Combobox(controls, textvariable=scale, values=("2", "4", "8"), state="readonly", width=5)
    scale_box.pack(side="left")
    choose_button = ttk.Button(panel, text="Output folder", command=choose)
    choose_button.pack(anchor="w", pady=6)
    ttk.Label(panel, textvariable=output, wraplength=600).pack(anchor="w")
    progress = ttk.Progressbar(panel, mode="determinate")
    progress.pack(fill="x", pady=8)
    ttk.Label(panel, textvariable=status, wraplength=600).pack(anchor="w")
    ttk.Label(panel, textvariable=resources).pack(anchor="w")

    def worker(inputs, factor, directory):
        started = time.monotonic()
        failures = []
        completed = 0
        try:
            directory.mkdir(parents=True, exist_ok=True)
            if factor not in model_cache:
                model_cache.clear()
                model = RealESRGAN(device, scale=factor)
                weights = Path(__file__).resolve().parent / "weights" / f"RealESRGAN_x{factor}.pth"
                model.load_weights(str(weights), download=True)
                model_cache[factor] = model
            model = model_cache[factor]
            for i, source in enumerate(inputs, 1):
                target = None
                try:
                    with Image.open(source) as image:
                        rgb = ImageOps.exif_transpose(image).convert("RGB")
                        with torch.inference_mode():
                            result = model.predict(rgb)
                    target = reserve_output(directory, Path(source).stem, factor)
                    result.save(target, format="PNG")
                    completed += 1
                except Exception as exc:
                    if target is not None:
                        target.unlink(missing_ok=True)
                    failures.append(f"{Path(source).name}: {exc}")
                eta = (time.monotonic() - started) / i * (len(inputs) - i)
                events.put(("progress", (i, len(inputs), eta)))
        except Exception as exc:
            failures.append(str(exc))
        finally:
            events.put(("done", (completed, failures)))

    def start():
        nonlocal busy
        if busy:
            return
        if not paths:
            messagebox.showwarning("PixelWizard", "Select at least one image.")
            return
        busy = True
        for widget in (add_button, clear_button, choose_button, scale_box, start_button):
            widget.configure(state="disabled")
        progress["value"] = 0
        status.set("Loading model / processing images...")
        Thread(target=worker, args=(tuple(paths), int(scale.get()), Path(output.get())), daemon=True).start()

    def poll():
        nonlocal busy
        try:
            while True:
                kind, data = events.get_nowait()
                if kind == "progress":
                    i, total, eta = data
                    progress["value"] = 100 * i / total
                    status.set(f"{i}/{total} processed | ETA {eta:.0f}s")
                else:
                    completed, failures = data
                    busy = False
                    for widget in (add_button, clear_button, choose_button, start_button):
                        widget.configure(state="normal")
                    scale_box.configure(state="readonly")
                    status.set(f"Saved {completed} image(s); {len(failures)} error(s).")
                    if failures:
                        messagebox.showwarning("Processing errors", "\n".join(failures[:5]))
        except Empty:
            pass
        root.after(100, poll)

    def monitor():
        resources.set(f"{device.type.upper()} | CPU {psutil.cpu_percent():.0f}% | RAM {psutil.virtual_memory().percent:.0f}%")
        root.after(1000, monitor)

    def close():
        if not busy or messagebox.askyesno("PixelWizard", "Processing is active. Exit anyway?"):
            root.destroy()

    start_button = ttk.Button(panel, text="Start upscaling", command=start)
    start_button.pack(anchor="e", pady=8)
    root.protocol("WM_DELETE_WINDOW", close)
    poll()
    monitor()
    root.mainloop()

if __name__ == "__main__":
    main()
