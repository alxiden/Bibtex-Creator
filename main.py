import tkinter as tk
from tkinter import ttk, messagebox, filedialog, font

ENTRY_FIELDS = {
    "article": ["author", "title", "journal", "year", "volume", "number", "pages", "month", "note", "doi", "url"],
    "book": ["author", "editor", "title", "publisher", "year", "volume", "series", "address", "edition", "month", "note", "isbn", "url"],
    "inproceedings": ["author", "title", "booktitle", "year", "editor", "pages", "organization", "publisher", "address", "month", "note", "doi", "url"],
    "misc": ["author", "title", "howpublished", "month", "year", "note", "url"],
    "techreport": ["author", "title", "institution", "year", "number", "type", "address", "month", "note", "url"],
    "phdthesis": ["author", "title", "school", "year", "type", "address", "month", "note", "url"]
}

class BibtexCreator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("BibTeX Creator")
        self.geometry("800x600")
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        top = ttk.Frame(self)
        top.grid(row=0, column=0, sticky="ew", padx=8, pady=8)
        top.columnconfigure(3, weight=1)

        ttk.Label(top, text="Entry type:").grid(row=0, column=0, sticky="w")
        self.type_var = tk.StringVar(value="article")
        type_cb = ttk.Combobox(top, textvariable=self.type_var, values=list(ENTRY_FIELDS.keys()), state="readonly", width=18)
        type_cb.grid(row=0, column=1, sticky="w", padx=4)
        type_cb.bind("<<ComboboxSelected>>", lambda e: self.build_fields())

        ttk.Label(top, text="Citation key:").grid(row=0, column=2, sticky="w", padx=(12,0))
        self.key_var = tk.StringVar()
        ttk.Entry(top, textvariable=self.key_var, width=24).grid(row=0, column=3, sticky="ew", padx=4)

        btn_frame = ttk.Frame(top)
        btn_frame.grid(row=0, column=4, sticky="e")
        ttk.Button(btn_frame, text="Generate", command=self.generate).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Copy", command=self.copy_to_clipboard).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Save to .bib", command=self.save_to_file).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Clear", command=self.clear_all).pack(side="left", padx=4)

        main = ttk.Panedwindow(self, orient="horizontal")
        main.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0,8))
        main.columnconfigure(0, weight=1)

        left = ttk.Frame(main, width=320)
        right = ttk.Frame(main)
        main.add(left, weight=1)
        main.add(right, weight=2)

        self.fields_frame = ttk.Frame(left)
        self.fields_frame.pack(fill="both", expand=True, padx=4, pady=4)
        self.entries = {}
        self.build_fields()

        preview_label = ttk.Label(right, text="BibTeX entry:")
        preview_label.pack(anchor="w", padx=4, pady=(4,0))
        self.preview = tk.Text(right, wrap="none", padx=6, pady=6, undo=True)
        monospace = font.nametofont("TkFixedFont")
        self.preview.configure(font=monospace)
        self.preview.pack(fill="both", expand=True, padx=4, pady=4)

    def build_fields(self):
        for child in self.fields_frame.winfo_children():
            child.destroy()
        self.entries.clear()
        typ = self.type_var.get()
        fields = ENTRY_FIELDS.get(typ, [])
        # citation key placed above; show required/optional label
        for i, fname in enumerate(fields):
            lbl = ttk.Label(self.fields_frame, text=fname + ":")
            lbl.grid(row=i, column=0, sticky="w", padx=2, pady=2)
            var = tk.StringVar()
            ent = ttk.Entry(self.fields_frame, textvariable=var, width=36)
            ent.grid(row=i, column=1, sticky="w", padx=2, pady=2)
            self.entries[fname] = var

        # help label
        help_lbl = ttk.Label(self.fields_frame, text="For multiple authors separate with ' and ' or ';'")
        help_lbl.grid(row=len(fields), column=0, columnspan=2, sticky="w", padx=2, pady=(8,2))

    def escape_value(self, v: str) -> str:
        v = v.strip()
        if not v:
            return ""
        # basic escaping: remove leading/trailing newlines, collapse multiple spaces
        v = " ".join(v.split())
        # wrap in braces; leave internal braces as-is
        return "{" + v + "}"

    def generate(self):
        typ = self.type_var.get().strip()
        key = self.key_var.get().strip()
        if not typ:
            messagebox.showerror("Error", "Select an entry type.")
            return
        if not key:
            messagebox.showerror("Error", "Provide a citation key.")
            return
        lines = [f"@{typ}{{{key},"]
        for fname in ENTRY_FIELDS.get(typ, []):
            val = self.entries.get(fname).get().strip() if fname in self.entries else ""
            if val:
                ev = self.escape_value(val)
                lines.append(f"  {fname} = {ev},")
        # remove trailing comma on last field
        if len(lines) > 1:
            lines[-1] = lines[-1].rstrip(",")
        lines.append("}")
        bib = "\n".join(lines)
        self.preview.delete("1.0", "end")
        self.preview.insert("1.0", bib)
        return bib

    def copy_to_clipboard(self):
        bib = self.preview.get("1.0", "end").strip()
        if not bib:
            messagebox.showinfo("Info", "Nothing to copy. Generate an entry first.")
            return
        self.clipboard_clear()
        self.clipboard_append(bib)
        messagebox.showinfo("Copied", "BibTeX entry copied to clipboard.")

    def save_to_file(self):
        bib = self.preview.get("1.0", "end").strip()
        if not bib:
            messagebox.showinfo("Info", "Nothing to save. Generate an entry first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".bib", filetypes=[("BibTeX files", "*.bib"), ("All files", "*.*")])
        if not path:
            return
        try:
            with open(path, "a", encoding="utf-8") as f:
                f.write(bib + "\n\n")
            messagebox.showinfo("Saved", f"Appended entry to {path}")
        except Exception as e:
            messagebox.showerror("Error", f"Could not write file: {e}")

    def clear_all(self):
        self.key_var.set("")
        for v in self.entries.values():
            v.set("")
        self.preview.delete("1.0", "end")

if __name__ == "__main__":
    app = BibtexCreator()
    app.mainloop()