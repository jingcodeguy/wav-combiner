#!/usr/bin/env python3
"""Combine uncompressed PCM WAV files, with native file drop support via tkinterdnd2."""
import os
import sys
import queue
import tempfile
import threading
import wave
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinterdnd2 import DND_FILES, TkinterDnD


def combine_wav(files, output, progress=lambda n: None):
    """Validate formats, stream samples, and publish without overwriting."""
    files = [Path(p) for p in files]
    output = Path(output)
    if len(files) < 2:
        raise ValueError('Select at least two WAV files.')
    if output.exists() or output.is_symlink():
        raise FileExistsError(f'Output already exists: {output}')
    expected = None
    total = 0
    for path in files:
        with wave.open(str(path), 'rb') as src:
            fmt = (src.getnchannels(), src.getsampwidth(), src.getframerate(), src.getcomptype())
            if expected is None:
                expected = fmt
            elif fmt != expected:
                raise ValueError(f'Audio format does not match: {path.name}\nAll files must have the same channels, bit depth and sample rate.')
            total += src.getnframes()
    if total * expected[0] * expected[1] > 0xFFFFFFFF - 36:
        raise ValueError('Output exceeds the standard WAV 4 GB limit.')
    fd, temp = tempfile.mkstemp(prefix='.wav-combine-', suffix='.tmp', dir=output.parent)
    os.close(fd)
    try:
        done = 0
        with wave.open(temp, 'wb') as dst:
            dst.setnchannels(expected[0])
            dst.setsampwidth(expected[1])
            dst.setframerate(expected[2])
            dst.setcomptype('NONE', 'not compressed')
            dst.setnframes(total)
            for path in files:
                with wave.open(str(path), 'rb') as src:
                    fmt = (src.getnchannels(), src.getsampwidth(), src.getframerate(), src.getcomptype())
                    if fmt != expected:
                        raise ValueError(f'File format changed: {path.name}')
                    remaining = src.getnframes()
                    frame_size = expected[0] * expected[1]
                    while remaining:
                        chunk = src.readframes(min(65536, remaining))
                        if not chunk or len(chunk) % frame_size:
                            raise ValueError(f'Incomplete audio data: {path.name}')
                        n = len(chunk) // frame_size
                        dst.writeframesraw(chunk)
                        remaining -= n
                        done += n
                        progress(done / max(total, 1) * 100)
            if done != total:
                raise ValueError('Input length changed during processing.')
        # Atomic publication, refusing to overwrite even if another process created the output.
        os.link(temp, output)
    finally:
        os.unlink(temp)


class App:
    def __init__(self, root):
        self.root = root
        self.files = []
        self.busy = False
        self.events = queue.Queue()
        root.title('WAV Combiner')
        root.geometry('700x460')
        root.minsize(540, 360)
        root.protocol('WM_DELETE_WINDOW', self.close)
        frame = ttk.Frame(root, padding=16)
        frame.pack(fill='both', expand=True)
        ttk.Label(frame, text='WAV Combiner', font=('TkDefaultFont', 19, 'bold')).pack(anchor='w')
        ttk.Label(frame, text='Drop WAV files or folders into the list, or use Add Files.').pack(anchor='w', pady=(4, 12))
        bar = ttk.Frame(frame)
        bar.pack(fill='x', pady=(0, 8))
        self.buttons = []
        for text, cmd in [('Add Files', self.add_files), ('Add Folder', self.add_folder), ('Move Up', lambda: self.move(-1)), ('Move Down', lambda: self.move(1)), ('Remove', self.remove), ('Clear', self.clear)]:
            b = ttk.Button(bar, text=text, command=cmd)
            b.pack(side='left', padx=(0, 4))
            self.buttons.append(b)
        table = ttk.Frame(frame)
        table.pack(fill='both', expand=True)
        self.listbox = tk.Listbox(table, selectmode='extended', exportselection=False, activestyle='none')
        self.listbox.pack(side='left', fill='both', expand=True)
        scroll = ttk.Scrollbar(table, orient='vertical', command=self.listbox.yview)
        scroll.pack(side='right', fill='y')
        self.listbox.configure(yscrollcommand=scroll.set)
        self.listbox.drop_target_register(DND_FILES)
        self.listbox.dnd_bind('<<Drop>>', self.drop_files)
        self.status = tk.StringVar(value='No files selected')
        ttk.Label(frame, textvariable=self.status, wraplength=650).pack(anchor='w', pady=(8, 4))
        self.progress = ttk.Progressbar(frame, maximum=100, mode='determinate')
        self.progress.pack(fill='x', pady=(0, 8))
        self.combine_button = ttk.Button(frame, text='Combine WAV Files…', command=self.start)
        self.combine_button.pack(anchor='e')
        self.buttons.append(self.combine_button)
        root.after(80, self.poll)

    def refresh(self, selected=()):
        self.listbox.delete(0, 'end')
        for i, p in enumerate(self.files):
            self.listbox.insert('end', f'{i+1:02d}.  {p.name}   —   {p.parent}')
        for i in selected:
            self.listbox.selection_set(i)
        self.status.set(f'{len(self.files)} file(s) — combined in the order shown')
        self.progress['value'] = 0

    def add(self, paths):
        for p in paths:
            path = Path(p).resolve()
            if path.is_file() and path not in self.files:
                self.files.append(path)
        self.refresh()

    def drop_files(self, event):
        if self.busy:
            return "refuse_drop"
        paths = []
        for item in self.root.tk.splitlist(event.data):
            path = Path(item).expanduser()
            if path.is_dir():
                paths.extend(sorted(
                    (p for p in path.iterdir() if p.is_file() and p.suffix.lower() == ".wav"),
                    key=lambda p: p.name.casefold(),
                ))
            elif path.is_file() and path.suffix.lower() == ".wav":
                paths.append(path)
        if paths:
            self.add(paths)
            return "copy"
        return "refuse_drop"

    def add_files(self):
        paths = filedialog.askopenfilenames(title='Select WAV files', filetypes=[('WAV audio', '*.wav *.WAV'), ('All files', '*')])
        if paths:
            self.add(paths)

    def add_folder(self):
        folder = filedialog.askdirectory(title='Select a folder containing WAV files')
        if folder:
            paths = sorted((p for p in Path(folder).iterdir() if p.is_file() and p.suffix.lower() == '.wav'), key=lambda p: p.name.casefold())
            if not paths:
                messagebox.showinfo('No WAV files', 'The selected folder contains no WAV files.')
            else:
                self.add(paths)

    def move(self, direction):
        selected = set(self.listbox.curselection())
        order = sorted(selected, reverse=direction > 0)
        for i in order:
            j = i + direction
            if 0 <= j < len(self.files) and j not in selected:
                self.files[i], self.files[j] = self.files[j], self.files[i]
                selected.remove(i)
                selected.add(j)
        self.refresh(sorted(selected))

    def remove(self):
        for i in reversed(self.listbox.curselection()):
            del self.files[i]
        self.refresh()

    def clear(self):
        self.files.clear()
        self.refresh()

    def start(self):
        if len(self.files) < 2:
            messagebox.showwarning('Select files', 'Please add at least two WAV files.')
            return
        output = filedialog.asksaveasfilename(title='Save combined WAV', initialdir=str(self.files[0].parent), initialfile='combined.wav', defaultextension='.wav', filetypes=[('WAV audio', '*.wav')])
        if not output:
            return
        if Path(output).suffix.lower() != '.wav':
            output += '.wav'
        if Path(output).exists() or Path(output).is_symlink():
            messagebox.showerror('Output exists', 'Choose a new filename. Existing files will not be overwritten.')
            return
        self.busy = True
        for b in self.buttons:
            b.configure(state='disabled')
        self.status.set('Combining WAV files…')
        self.progress['value'] = 0
        files = self.files.copy()
        def worker():
            try:
                combine_wav(files, output, lambda n: self.events.put(('progress', n)))
                self.events.put(('done', output))
            except Exception as exc:
                self.events.put(('error', str(exc)))
        threading.Thread(target=worker, daemon=True).start()

    def poll(self):
        try:
            while True:
                kind, value = self.events.get_nowait()
                if kind == 'progress':
                    self.progress['value'] = value
                else:
                    self.busy = False
                    for b in self.buttons:
                        b.configure(state='normal')
                    if kind == 'done':
                        self.progress['value'] = 100
                        self.status.set(f'Saved: {value}')
                        messagebox.showinfo('Completed', f'Combined WAV saved to:\n{value}')
                    else:
                        self.status.set('Combine failed. Original files unchanged.')
                        messagebox.showerror('Combine failed', value)
        except queue.Empty:
            pass
        self.root.after(80, self.poll)

    def close(self):
        if self.busy:
            messagebox.showinfo('Combining', 'Please wait for the current operation to finish.')
        else:
            self.root.destroy()


if __name__ == '__main__':
    root = TkinterDnD.Tk()
    app = App(root)
    paths = []
    for arg in sys.argv[1:]:
        path = Path(arg).expanduser()
        if path.is_dir():
            paths.extend(sorted(
                (p for p in path.iterdir() if p.is_file() and p.suffix.lower() == '.wav'),
                key=lambda p: p.name.casefold(),
            ))
        elif path.is_file() and path.suffix.lower() == '.wav':
            paths.append(path)
    if paths:
        app.add(paths)
    root.mainloop()
