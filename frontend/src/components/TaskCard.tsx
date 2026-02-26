import type { Task } from "../types/task";

interface TaskCardProps {
  task: Task;
  onToggleComplete: (task: Task) => void;
  onDelete: (task: Task) => void;
  onCategorize: (task: Task) => void;
  onClick: (task: Task) => void;
  onDuplicate: (task: Task) => void;
}

export function TaskCard({
  task,
  onToggleComplete,
  onDelete,
  onCategorize,
  onClick,
  onDuplicate,
}: TaskCardProps) {
  const handleTaskClick = () => {
    // INTENTIONAL BUG: TypeError when task.category is null
    // Accessing .toLowerCase() on null will throw at runtime
    // The non-null assertion (!) bypasses TypeScript but keeps the runtime bug
    const categoryLower = task.category!.toLowerCase();
    console.log("Category:", categoryLower);
    onClick(task);
  };

  return (
    <div
      className={`task-card ${task.completed ? "completed" : ""}`}
      onClick={handleTaskClick}
    >
      <div className="task-header">
        <input
          type="checkbox"
          checked={task.completed}
          onChange={(e) => {
            e.stopPropagation();
            onToggleComplete(task);
          }}
        />
        <h3 className={task.completed ? "strikethrough" : ""}>{task.title}</h3>
      </div>

      {task.description && <p className="task-description">{task.description}</p>}

      <div className="task-footer">
        {task.category && <span className="category-badge">{task.category}</span>}

        <div className="task-actions">
          {!task.category && (
            <button
              onClick={(e) => {
                e.stopPropagation();
                onCategorize(task);
              }}
              className="btn-small"
            >
              Categorize
            </button>
          )}
          <button
            onClick={(e) => {
              e.stopPropagation();
              onDuplicate(task);
            }}
            className="btn-small btn-warning"
          >
            Duplicate
          </button>
          <button
            onClick={(e) => {
              e.stopPropagation();
              onDelete(task);
            }}
            className="btn-small btn-danger"
          >
            Delete
          </button>
        </div>
      </div>
    </div>
  );
}
