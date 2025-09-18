import datetime
import json
from typing import List, Optional

class Task:
    """Represents a single task."""
    def __init__(self, description: str, priority: int = 3, deadline: Optional[datetime.date] = None, done: bool = False):
        self.description = description
        self.priority = priority  # 1: High, 2: Medium, 3: Low
        self.deadline = deadline
        self.done = done

    def __repr__(self) -> str:
        return (
            f"Task(description='{self.description}', priority={self.priority}, "
            f"deadline={self.deadline}, done={self.done})"
        )

class TaskManager:
    """Manages a collection of tasks."""
    def __init__(self):
        self._tasks: List[Task] = []

    def add_task(self, description: str, priority: int = 3, deadline: Optional[datetime.date] = None) -> Task:
        """Adds a new task to the list."""
        task = Task(description, priority=priority, deadline=deadline)
        self._tasks.append(task)
        return task

    def get_all_tasks(self) -> List[Task]:
        """Returns all tasks, sorted by priority and then deadline."""
        return sorted(self._tasks, key=lambda t: (t.priority, t.deadline or datetime.date.max, t.description))

    def mark_task_as_done(self, task: Task):
        """Marks a task as completed."""
        task.done = True

    def delete_task(self, task: Task):
        """Deletes a task."""
        try:
            self._tasks.remove(task)
        except ValueError:
            print(f"Warning: Task not found for deletion: {task}")

    def save_to_file(self, filepath: str):
        """Saves the current tasks to a JSON file."""
        tasks_as_dicts = [
            {
                'description': task.description,
                'priority': task.priority,
                'deadline': task.deadline.isoformat() if task.deadline else None,
                'done': task.done
            }
            for task in self._tasks
        ]
        with open(filepath, 'w') as f:
            json.dump(tasks_as_dicts, f, indent=4)

    def load_from_file(self, filepath: str):
        """Loads tasks from a JSON file."""
        try:
            with open(filepath, 'r') as f:
                tasks_data = json.load(f)
                self._tasks = []
                for data in tasks_data:
                    deadline = datetime.datetime.strptime(data['deadline'], '%Y-%m-%d').date() if data['deadline'] else None
                    self._tasks.append(
                        Task(
                            description=data['description'],
                            priority=data['priority'],
                            deadline=deadline,
                            done=data['done']
                        )
                    )
        except FileNotFoundError:
            self._tasks = [] # Normal on first run
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Warning: Could not load tasks from {filepath}. Starting fresh. Error: {e}")
            self._tasks = []
