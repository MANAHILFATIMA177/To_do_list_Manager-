"""
╔══════════════════════════════════════════════════════════════════╗
║         PRODUCTIVITY TO-DO LIST — SINGLE FILE PROJECT           ║
║  MODULE 1 : OOP Class — Task                                     ║
║  MODULE 2 : OOP Class — TaskManager                              ║
║  MODULE 3 : File Handling — JSON                                 ║
║  MODULE 4 : Tkinter GUI — Checkboxes, Dark Theme, Filters        ║
║  EXE      : pyinstaller --onefile --windowed --name TodoList todo_list.py ║
╚══════════════════════════════════════════════════════════════════╝
"""

import json
import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from typing import List, Optional


# ══════════════════════════════════════════════════════════════════
# MODULE 1 — OOP CLASS : Task
# ══════════════════════════════════════════════════════════════════

class Task:
    def __init__(self, title, description="", priority="Medium",
                 category="General", due_date="", completed=False,
                 task_id=None, created_at=None):
        self.task_id     = task_id
        self.title       = title
        self.description = description
        self.priority    = priority
        self.category    = category
        self.due_date    = due_date
        self.completed   = completed
        self.created_at  = created_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def to_dict(self):
        return {
            "task_id": self.task_id, "title": self.title,
            "description": self.description, "priority": self.priority,
            "category": self.category, "due_date": self.due_date,
            "completed": self.completed, "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            task_id=data.get("task_id"), title=data.get("title", "Untitled"),
            description=data.get("description", ""), priority=data.get("priority", "Medium"),
            category=data.get("category", "General"), due_date=data.get("due_date", ""),
            completed=data.get("completed", False), created_at=data.get("created_at"),
        )

    def toggle(self):
        self.completed = not self.completed

    def __repr__(self):
        return f"[{'✓' if self.completed else '○'}] ({self.priority}) {self.title}"


# ══════════════════════════════════════════════════════════════════
# MODULE 2 — OOP CLASS : TaskManager
# MODULE 3 — FILE HANDLING : JSON
# ══════════════════════════════════════════════════════════════════

class TaskManager:
    DEFAULT_FILE = "tasks.json"

    def __init__(self, filepath=DEFAULT_FILE):
        self.filepath = filepath
        self._tasks: List[Task] = []
        self._next_id = 1
        self.load_from_json()

    def load_from_json(self):
        if not os.path.exists(self.filepath):
            self._tasks, self._next_id = [], 1
            return
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            self._tasks   = [Task.from_dict(t) for t in data.get("tasks", [])]
            self._next_id = data.get("next_id", 1)
        except (json.JSONDecodeError, KeyError):
            self._tasks, self._next_id = [], 1

    def save_to_json(self):
        data = {"next_id": self._next_id, "tasks": [t.to_dict() for t in self._tasks]}
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def add_task(self, title, description="", priority="Medium", category="General", due_date=""):
        task = Task(task_id=self._next_id, title=title, description=description,
                    priority=priority, category=category, due_date=due_date)
        self._tasks.append(task)
        self._next_id += 1
        self.save_to_json()
        return task

    def delete_task(self, task_id):
        for i, t in enumerate(self._tasks):
            if t.task_id == task_id:
                self._tasks.pop(i)
                self.save_to_json()
                return True
        return False

    def update_task(self, task_id, **kwargs):
        task = self.get_task(task_id)
        if task is None:
            return None
        for key, value in kwargs.items():
            if hasattr(task, key):
                setattr(task, key, value)
        self.save_to_json()
        return task

    def toggle_complete(self, task_id):
        task = self.get_task(task_id)
        if task:
            task.toggle()
            self.save_to_json()

    def get_task(self, task_id):
        return next((t for t in self._tasks if t.task_id == task_id), None)

    def get_all(self):       return list(self._tasks)
    def get_pending(self):   return [t for t in self._tasks if not t.completed]
    def get_completed(self): return [t for t in self._tasks if t.completed]

    def get_by_priority(self, p):
        return [t for t in self._tasks if t.priority == p]

    def search(self, query):
        q = query.lower()
        return [t for t in self._tasks if q in t.title.lower() or q in t.description.lower()]

    def delete_all_completed(self):
        self._tasks = [t for t in self._tasks if not t.completed]
        self.save_to_json()

    def stats(self):
        total     = len(self._tasks)
        completed = sum(1 for t in self._tasks if t.completed)
        return {"total": total, "completed": completed,
                "pending": total - completed,
                "percent": round((completed / total * 100) if total else 0, 1)}


# ══════════════════════════════════════════════════════════════════
# MODULE 4 — TKINTER GUI
# ══════════════════════════════════════════════════════════════════

THEME = {
    "bg": "#1e1e2e", "sidebar": "#181825", "card": "#313244",
    "accent": "#cba6f7", "accent2": "#89b4fa", "text": "#cdd6f4",
    "subtext": "#a6adc8", "green": "#a6e3a1", "red": "#f38ba8",
    "yellow": "#f9e2af", "border": "#45475a",
}
PRIORITY_COLORS = {"High": THEME["red"], "Medium": THEME["yellow"], "Low": THEME["green"]}


class TaskDialog(tk.Toplevel):
    def __init__(self, parent, task=None):
        super().__init__(parent)
        self.result = None
        self.title("Edit Task" if task else "➕  New Task")
        self.configure(bg=THEME["bg"])
        self.resizable(False, False)
        self.grab_set()

        pad = {"padx": 14, "pady": 7}

        def lbl(text):
            return tk.Label(self, text=text, bg=THEME["bg"],
                            fg=THEME["subtext"], font=("Segoe UI", 10))

        def styled_entry(width=36):
            return tk.Entry(self, width=width, bg=THEME["card"], fg=THEME["text"],
                            insertbackground=THEME["text"], relief="flat",
                            font=("Segoe UI", 10), highlightthickness=1,
                            highlightbackground=THEME["border"],
                            highlightcolor=THEME["accent"])

        lbl("Title  *").grid(row=0, column=0, sticky="w", **pad)
        self.e_title = styled_entry()
        self.e_title.grid(row=0, column=1, **pad)

        lbl("Description").grid(row=1, column=0, sticky="nw", **pad)
        self.e_desc = tk.Text(self, width=36, height=3, bg=THEME["card"],
                              fg=THEME["text"], insertbackground=THEME["text"],
                              relief="flat", font=("Segoe UI", 10),
                              highlightthickness=1, highlightbackground=THEME["border"])
        self.e_desc.grid(row=1, column=1, **pad)

        lbl("Priority").grid(row=2, column=0, sticky="w", **pad)
        self.v_priority = tk.StringVar(value="Medium")
        ttk.Combobox(self, textvariable=self.v_priority, values=["High", "Medium", "Low"],
                     state="readonly", width=34).grid(row=2, column=1, **pad)

        lbl("Category").grid(row=3, column=0, sticky="w", **pad)
        self.e_category = styled_entry()
        self.e_category.insert(0, "General")
        self.e_category.grid(row=3, column=1, **pad)

        lbl("Due Date\n(YYYY-MM-DD)").grid(row=4, column=0, sticky="w", **pad)
        self.e_due = styled_entry()
        self.e_due.grid(row=4, column=1, **pad)

        if task:
            self.e_title.insert(0, task.title)
            self.e_desc.insert("1.0", task.description)
            self.v_priority.set(task.priority)
            self.e_category.delete(0, tk.END)
            self.e_category.insert(0, task.category)
            self.e_due.insert(0, task.due_date)

        bf = tk.Frame(self, bg=THEME["bg"])
        bf.grid(row=5, column=0, columnspan=2, pady=12)

        def save():
            t = self.e_title.get().strip()
            if not t:
                messagebox.showwarning("Required", "Title cannot be empty!", parent=self)
                return
            self.result = {
                "title": t, "description": self.e_desc.get("1.0", tk.END).strip(),
                "priority": self.v_priority.get(),
                "category": self.e_category.get().strip() or "General",
                "due_date": self.e_due.get().strip(),
            }
            self.destroy()

        tk.Button(bf, text="  💾 Save  ", command=save,
                  bg=THEME["accent"], fg=THEME["bg"], relief="flat",
                  font=("Segoe UI", 10, "bold"), padx=10, pady=5).pack(side="left", padx=8)
        tk.Button(bf, text="  Cancel  ", command=self.destroy,
                  bg=THEME["card"], fg=THEME["text"], relief="flat",
                  font=("Segoe UI", 10), padx=10, pady=5).pack(side="left", padx=8)

        self.e_title.focus_set()
        self.wait_window()


class TodoApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("✅  Productivity To-Do List")
        self.geometry("920x640")
        self.minsize(800, 500)
        self.configure(bg=THEME["bg"])

        base = os.path.dirname(sys.executable if getattr(sys, "frozen", False)
                               else os.path.abspath(__file__))
        self.manager = TaskManager(filepath=os.path.join(base, "tasks.json"))
        self._check_vars = {}
        self._filter = "All"

        self._apply_styles()
        self._build_ui()
        self.refresh()

    def _apply_styles(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("TCombobox", fieldbackground=THEME["card"], background=THEME["card"],
                    foreground=THEME["text"])
        s.configure("Horizontal.TProgressbar", troughcolor=THEME["card"],
                    background=THEME["accent"], thickness=10)

    def _build_ui(self):
        # Top bar
        top = tk.Frame(self, bg=THEME["sidebar"], height=58)
        top.pack(fill="x")
        top.pack_propagate(False)

        tk.Label(top, text="✅  Productivity To-Do", bg=THEME["sidebar"],
                 fg=THEME["accent"], font=("Segoe UI", 16, "bold")).pack(side="left", padx=18)

        sf = tk.Frame(top, bg=THEME["card"], highlightthickness=1,
                      highlightbackground=THEME["border"])
        sf.pack(side="left", padx=20, pady=10)
        tk.Label(sf, text="🔍", bg=THEME["card"], fg=THEME["subtext"]).pack(side="left", padx=(6,0))
        self.v_search = tk.StringVar()
        self.v_search.trace_add("write", lambda *_: self.refresh())
        tk.Entry(sf, textvariable=self.v_search, bg=THEME["card"], fg=THEME["text"],
                 insertbackground=THEME["text"], relief="flat", width=24,
                 font=("Segoe UI", 10)).pack(side="left", padx=4, pady=5)

        tk.Button(top, text="➕  Add Task", command=self.add_task,
                  bg=THEME["accent"], fg=THEME["bg"], relief="flat",
                  font=("Segoe UI", 10, "bold"), padx=14, pady=6).pack(side="right", padx=18, pady=10)

        # Body
        body = tk.Frame(self, bg=THEME["bg"])
        body.pack(fill="both", expand=True)
        self._build_sidebar(body)

        right = tk.Frame(body, bg=THEME["bg"])
        right.pack(fill="both", expand=True, padx=(0, 14), pady=12)

        stats_row = tk.Frame(right, bg=THEME["sidebar"], pady=8)
        stats_row.pack(fill="x", pady=(0, 10))
        self.lbl_stats = tk.Label(stats_row, text="", bg=THEME["sidebar"],
                                  fg=THEME["subtext"], font=("Segoe UI", 9))
        self.lbl_stats.pack(side="left", padx=14)
        self.lbl_pct = tk.Label(stats_row, text="0%", bg=THEME["sidebar"],
                                fg=THEME["accent"], font=("Segoe UI", 9, "bold"))
        self.lbl_pct.pack(side="right", padx=6)
        self.progress = ttk.Progressbar(stats_row, style="Horizontal.TProgressbar",
                                        length=220, mode="determinate")
        self.progress.pack(side="right", padx=10)

        cf = tk.Frame(right, bg=THEME["bg"])
        cf.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(cf, bg=THEME["bg"], highlightthickness=0)
        sb = ttk.Scrollbar(cf, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.task_frame = tk.Frame(self.canvas, bg=THEME["bg"])
        self._win_id = self.canvas.create_window((0, 0), window=self.task_frame, anchor="nw")
        self.task_frame.bind("<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>",
            lambda e: self.canvas.itemconfig(self._win_id, width=e.width))
        self.canvas.bind_all("<MouseWheel>",
            lambda e: self.canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

        bot = tk.Frame(self, bg=THEME["sidebar"], height=44)
        bot.pack(fill="x", side="bottom")
        bot.pack_propagate(False)
        tk.Button(bot, text="🗑  Clear Completed", command=self.clear_completed,
                  bg=THEME["card"], fg=THEME["red"], relief="flat",
                  font=("Segoe UI", 9), padx=10).pack(side="right", padx=14, pady=8)
        tk.Label(bot, text="💾 Auto-saved to tasks.json", bg=THEME["sidebar"],
                 fg=THEME["border"], font=("Segoe UI", 8)).pack(side="left", padx=14)

    def _build_sidebar(self, parent):
        sb = tk.Frame(parent, bg=THEME["sidebar"], width=148)
        sb.pack(fill="y", side="left", padx=(12, 0), pady=12)
        sb.pack_propagate(False)
        tk.Label(sb, text="FILTER BY", bg=THEME["sidebar"], fg=THEME["subtext"],
                 font=("Segoe UI", 8, "bold")).pack(pady=(14, 8))
        self._filter_btns = {}
        for label, icon in [("All","🗂"),("Pending","⏳"),("Completed","✅"),
                             ("High","🔴"),("Medium","🟡"),("Low","🟢")]:
            b = tk.Button(sb, text=f"  {icon}  {label}", relief="flat",
                          bg=THEME["sidebar"], fg=THEME["text"], font=("Segoe UI", 10),
                          anchor="w", padx=8, pady=6,
                          command=lambda l=label: self._set_filter(l))
            b.pack(fill="x", padx=6, pady=2)
            self._filter_btns[label] = b
        self._highlight_filter_btn()

    def _set_filter(self, label):
        self._filter = label
        self._highlight_filter_btn()
        self.refresh()

    def _highlight_filter_btn(self):
        for label, btn in self._filter_btns.items():
            if label == self._filter:
                btn.configure(bg=THEME["accent"], fg=THEME["bg"], font=("Segoe UI", 10, "bold"))
            else:
                btn.configure(bg=THEME["sidebar"], fg=THEME["text"], font=("Segoe UI", 10))

    def refresh(self):
        q = self.v_search.get().strip()
        if q:                                    tasks = self.manager.search(q)
        elif self._filter == "Pending":          tasks = self.manager.get_pending()
        elif self._filter == "Completed":        tasks = self.manager.get_completed()
        elif self._filter in ("High","Medium","Low"): tasks = self.manager.get_by_priority(self._filter)
        else:                                    tasks = self.manager.get_all()

        for w in self.task_frame.winfo_children():
            w.destroy()
        self._check_vars.clear()

        if not tasks:
            tk.Label(self.task_frame, text="No tasks here  🎉", bg=THEME["bg"],
                     fg=THEME["subtext"], font=("Segoe UI", 14)).pack(pady=50)
        else:
            for task in tasks:
                self._render_card(task)

        s = self.manager.stats()
        self.lbl_stats.config(
            text=f"Total: {s['total']}   Pending: {s['pending']}   Done: {s['completed']}")
        self.progress["value"] = s["percent"]
        self.lbl_pct.config(text=f"{s['percent']}%")

    def _render_card(self, task):
        card = tk.Frame(self.task_frame, bg=THEME["card"],
                        highlightthickness=1, highlightbackground=THEME["border"])
        card.pack(fill="x", padx=4, pady=4)
        tk.Frame(card, width=6,
                 bg=PRIORITY_COLORS.get(task.priority, THEME["subtext"])).pack(side="left", fill="y")

        inner = tk.Frame(card, bg=THEME["card"])
        inner.pack(fill="both", expand=True, padx=10, pady=8)

        r1 = tk.Frame(inner, bg=THEME["card"])
        r1.pack(fill="x")

        # CHECKBOX
        var = tk.BooleanVar(value=task.completed)
        self._check_vars[task.task_id] = var
        tk.Checkbutton(r1, variable=var,
                       command=lambda tid=task.task_id: (
                           self.manager.toggle_complete(tid), self.refresh()),
                       bg=THEME["card"], activebackground=THEME["card"],
                       selectcolor=THEME["accent"], relief="flat", bd=0).pack(side="left")

        tk.Label(r1, text=task.title, bg=THEME["card"],
                 fg=THEME["subtext"] if task.completed else THEME["text"],
                 font=("Segoe UI", 11, "bold"), anchor="w").pack(side="left", padx=(4, 8))

        tk.Label(r1, text=f" {task.priority} ",
                 bg=PRIORITY_COLORS.get(task.priority, THEME["subtext"]),
                 fg=THEME["bg"], font=("Segoe UI", 8, "bold")).pack(side="left")

        btns = tk.Frame(r1, bg=THEME["card"])
        btns.pack(side="right")
        tk.Button(btns, text="✏", command=lambda t=task: self.edit_task(t),
                  bg=THEME["card"], fg=THEME["accent2"], relief="flat",
                  font=("Segoe UI", 12), padx=4).pack(side="left")
        tk.Button(btns, text="🗑", command=lambda tid=task.task_id: self.delete_task(tid),
                  bg=THEME["card"], fg=THEME["red"], relief="flat",
                  font=("Segoe UI", 12), padx=4).pack(side="left")

        r2 = tk.Frame(inner, bg=THEME["card"])
        r2.pack(fill="x", pady=(2, 0))
        meta = [f"📁 {task.category}"]
        if task.due_date:    meta.append(f"📅 {task.due_date}")
        if task.description: meta.append(f"📝 {task.description[:70]}{'…' if len(task.description)>70 else ''}")
        tk.Label(r2, text="    ".join(meta), bg=THEME["card"], fg=THEME["subtext"],
                 font=("Segoe UI", 8)).pack(side="left", padx=(26, 0))

    def add_task(self):
        dlg = TaskDialog(self)
        if dlg.result:
            self.manager.add_task(**dlg.result)
            self.refresh()

    def edit_task(self, task):
        dlg = TaskDialog(self, task=task)
        if dlg.result:
            self.manager.update_task(task.task_id, **dlg.result)
            self.refresh()

    def delete_task(self, task_id):
        if messagebox.askyesno("Delete Task", "Delete this task permanently?", parent=self):
            self.manager.delete_task(task_id)
            self.refresh()

    def clear_completed(self):
        count = len(self.manager.get_completed())
        if count == 0:
            messagebox.showinfo("Nothing to Clear", "No completed tasks.", parent=self)
            return
        if messagebox.askyesno("Clear Completed", f"Remove all {count} completed task(s)?", parent=self):
            self.manager.delete_all_completed()
            self.refresh()


# ══════════════════════════════════════════════════════════════════
# ENTRY POINT
# ══════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    app = TodoApp()
    app.mainloop()

# To build EXE:
# pip install pyinstaller
# pyinstaller --onefile --windowed --name TodoList todo_list.py