import tkinter as tk
from tkinter import ttk, messagebox
import datetime
from core import TaskManager, Task

class TaskManagerApp(tk.Tk):
    """The main application window for the Task Manager."""
    def __init__(self, manager: TaskManager, on_close_callback):
        super().__init__()

        self.task_manager = manager
        self.protocol("WM_DELETE_WINDOW", on_close_callback)
        self.tree_item_map = {}  # Maps treeview item ID to Task object

        self.title("Task Manager")
        self.geometry("800x600")

        # --- Main Layout ---
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- Task List Display ---
        list_frame = ttk.Frame(main_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        ttk.Label(list_frame, text="Tasks", font=("-size", 12, "bold")).pack(anchor="w")

        self.task_list = ttk.Treeview(
            list_frame,
            columns=("priority", "deadline", "status"),
            show="headings"
        )
        self.task_list.heading("#0", text="Description")
        self.task_list.column("#0", width=350, anchor="w")
        self.task_list.heading("priority", text="Priority")
        self.task_list.column("priority", width=100, anchor="center")
        self.task_list.heading("deadline", text="Deadline")
        self.task_list.column("deadline", width=120, anchor="center")
        self.task_list.heading("status", text="Status")
        self.task_list.column("status", width=100, anchor="center")

        self.task_list.pack(fill=tk.BOTH, expand=True)
        self._populate_task_list()

        # --- Controls ---
        controls_frame = ttk.Frame(main_frame)
        controls_frame.pack(fill=tk.X, pady=5)

        ttk.Button(controls_frame, text="Mark as Done", command=self._mark_task_done).pack(side=tk.LEFT)
        ttk.Button(controls_frame, text="Delete Selected", command=self._delete_task).pack(side=tk.LEFT, padx=5)

        # --- Add New Task Form ---
        add_task_frame = ttk.LabelFrame(main_frame, text="Add New Task", padding="10")
        add_task_frame.pack(fill=tk.X, pady=10)

        ttk.Label(add_task_frame, text="Description:").grid(row=0, column=0, sticky="w", pady=2)
        self.task_description_entry = ttk.Entry(add_task_frame, width=40)
        self.task_description_entry.grid(row=0, column=1, columnspan=3, sticky="we", padx=5)

        ttk.Label(add_task_frame, text="Priority:").grid(row=1, column=0, sticky="w", pady=2)
        self.priority_var = tk.StringVar(value="3 (Low)")
        self.priority_options = ttk.Combobox(add_task_frame, textvariable=self.priority_var, values=["1 (High)", "2 (Medium)", "3 (Low)"])
        self.priority_options.grid(row=1, column=1, sticky="w", padx=5)

        ttk.Label(add_task_frame, text="Deadline (YYYY-MM-DD):").grid(row=1, column=2, sticky="w", padx=(10, 2))
        self.deadline_entry = ttk.Entry(add_task_frame)
        self.deadline_entry.grid(row=1, column=3, sticky="w")

        ttk.Button(add_task_frame, text="Add Task", command=self._add_task).grid(row=2, column=0, columnspan=4, pady=10)
        add_task_frame.columnconfigure(1, weight=1)

    def _populate_task_list(self):
        """Clears and repopulates the task list view."""
        for item in self.task_list.get_children():
            self.task_list.delete(item)
        self.tree_item_map.clear()

        tasks = self.task_manager.get_all_tasks()
        priority_map = {1: "High", 2: "Medium", 3: "Low"}

        for task in tasks:
            status = "Done" if task.done else "To Do"
            priority_text = priority_map.get(task.priority, "Unknown")
            deadline_text = task.deadline.strftime("%Y-%m-%d") if task.deadline else "N/A"

            item_id = self.task_list.insert(
                "", tk.END, text=f" {task.description}", # Add space for padding
                values=(priority_text, deadline_text, status)
            )
            self.tree_item_map[item_id] = task

    def _add_task(self):
        """Handles the 'Add Task' button click."""
        description = self.task_description_entry.get()
        if not description:
            messagebox.showerror("Error", "Description cannot be empty.")
            return

        priority_str = self.priority_var.get().split(" ")[0]
        priority = int(priority_str)

        deadline_str = self.deadline_entry.get()
        deadline = None
        if deadline_str:
            try:
                deadline = datetime.datetime.strptime(deadline_str, "%Y-%m-%d").date()
            except ValueError:
                messagebox.showerror("Error", "Invalid deadline format. Please use YYYY-MM-DD.")
                return

        self.task_manager.add_task(description, priority, deadline)
        self._populate_task_list()

        # Clear input fields
        self.task_description_entry.delete(0, tk.END)
        self.deadline_entry.delete(0, tk.END)
        self.priority_var.set("3 (Low)")

    def _get_selected_task(self) -> Optional[Task]:
        """Returns the Task object for the selected item in the treeview."""
        selected_items = self.task_list.selection()
        if not selected_items:
            messagebox.showinfo("Info", "Please select a task first.")
            return None

        item_id = selected_items[0]
        return self.tree_item_map.get(item_id)

    def _delete_task(self):
        """Handles the 'Delete Selected' button click."""
        task = self._get_selected_task()
        if task:
            self.task_manager.delete_task(task)
            self._populate_task_list()

    def _mark_task_done(self):
        """Handles the 'Mark as Done' button click."""
        task = self._get_selected_task()
        if task:
            self.task_manager.mark_task_as_done(task)
            self._populate_task_list()
