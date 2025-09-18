import datetime
from ui import TaskManagerApp
from core import TaskManager

# Define the path for the data file
DATA_FILE = "task_manager/tasks.json"

def main():
    """
    The main entry point for the application.
    Initializes the core logic and the UI, then starts the app.
    """
    task_manager = TaskManager()

    # Load tasks from the file at the beginning
    task_manager.load_from_file(DATA_FILE)

    # If no tasks were loaded (e.g., first run), add some sample data.
    # This will be saved on the first close.
    if not task_manager.get_all_tasks():
        task_manager.add_task(
            "Welcome! This is a sample task.",
            priority=1,
            deadline=datetime.date.today() + datetime.timedelta(days=7)
        )
        task_manager.add_task("Use the form below to add a new task", priority=2)
        task_manager.add_task("Select a task and click 'Delete' or 'Mark as Done'", priority=3)

    # Define what should happen when the app closes
    def on_close():
        task_manager.save_to_file(DATA_FILE)
        app.destroy()

    # Create the UI, passing the manager and the on_close callback
    app = TaskManagerApp(task_manager, on_close_callback=on_close)

    # Start the application's main loop
    app.mainloop()

if __name__ == "__main__":
    main()
