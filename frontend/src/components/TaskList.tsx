import type { Task } from "../types/task";
import { TaskCard } from "./TaskCard";

interface TaskListProps {
  tasks: Task[];
  onToggleComplete: (task: Task) => void;
  onDelete: (task: Task) => void;
  onCategorize: (task: Task) => void;
  onTaskClick: (task: Task) => void;
  onDuplicate: (task: Task) => void;
}

export function TaskList({
  tasks,
  onToggleComplete,
  onDelete,
  onCategorize,
  onTaskClick,
  onDuplicate,
}: TaskListProps) {
  if (tasks.length === 0) {
    return (
      <div className="empty-state">
        <p>No tasks yet. Add one above!</p>
      </div>
    );
  }

  return (
    <div className="task-list">
      {tasks.map((task) => (
        <TaskCard
          key={task.id}
          task={task}
          onToggleComplete={onToggleComplete}
          onDelete={onDelete}
          onCategorize={onCategorize}
          onClick={onTaskClick}
          onDuplicate={onDuplicate}
        />
      ))}
    </div>
  );
}
