import { useState, useEffect } from "react";
import * as Sentry from "@sentry/react";
import type { Task } from "./types/task";
import { tasksApi, aiApi } from "./services/api";
import { TaskForm } from "./components/TaskForm";
import { TaskList } from "./components/TaskList";
import { AIAssistant } from "./components/AIAssistant";
import "./App.css";

function App() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchTasks = async () => {
    try {
      const data = await tasksApi.list();
      setTasks(data);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to fetch tasks");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTasks();
  }, []);

  const handleCreateTask = async (data: { title: string; description?: string }) => {
    Sentry.logger.info("User creating task", { title: data.title });
    try {
      const newTask = await tasksApi.create(data);
      setTasks((prev) => [...prev, newTask]);
      Sentry.metrics.count("ui.task.created", 1);
      Sentry.logger.info("Task created successfully", { taskId: newTask.id });
    } catch (err) {
      Sentry.metrics.count("ui.task.create_error", 1);
      Sentry.logger.error("Failed to create task", { error: err instanceof Error ? err.message : "Unknown error" });
      setError(err instanceof Error ? err.message : "Failed to create task");
    }
  };

  const handleToggleComplete = async (task: Task) => {
    try {
      const updated = await tasksApi.update(task.id, {
        completed: !task.completed,
      });
      setTasks((prev) => prev.map((t) => (t.id === task.id ? updated : t)));
      Sentry.metrics.count("ui.task.toggled", 1, { attributes: { completed: String(!task.completed) } });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to update task");
    }
  };

  const handleDelete = async (task: Task) => {
    Sentry.logger.info("User deleting task", { taskId: task.id, title: task.title });
    try {
      await tasksApi.delete(task.id);
      setTasks((prev) => prev.filter((t) => t.id !== task.id));
      Sentry.metrics.count("ui.task.deleted", 1);
      Sentry.logger.info("Task deleted successfully", { taskId: task.id });
    } catch (err) {
      Sentry.metrics.count("ui.task.delete_error", 1);
      Sentry.logger.error("Failed to delete task", { taskId: task.id, error: err instanceof Error ? err.message : "Unknown error" });
      setError(err instanceof Error ? err.message : "Failed to delete task");
    }
  };

  const handleCategorize = async (task: Task) => {
    Sentry.logger.info("User requesting AI categorization", { taskId: task.id, title: task.title });
    const startTime = performance.now();
    try {
      const result = await aiApi.categorize(task.id);
      setTasks((prev) =>
        prev.map((t) => (t.id === task.id ? { ...t, category: result.category } : t))
      );
      Sentry.metrics.count("ui.ai.categorize", 1, { attributes: { category: result.category } });
      Sentry.metrics.distribution("ui.ai.categorize.duration", performance.now() - startTime, { unit: "millisecond" });
      Sentry.logger.info("Task categorized by AI", { taskId: task.id, category: result.category });
    } catch (err) {
      Sentry.metrics.count("ui.ai.categorize_error", 1);
      Sentry.logger.error("AI categorization failed", { taskId: task.id, error: err instanceof Error ? err.message : "Unknown error" });
      setError(err instanceof Error ? err.message : "Failed to categorize task");
    }
  };

  const handleTaskClick = (task: Task) => {
    console.log("Task clicked:", task);
  };

  const handleSuggestionSelect = (suggestion: string) => {
    handleCreateTask({ title: suggestion });
  };

  const handleDuplicate = async (task: Task) => {
    Sentry.logger.info("User duplicating task", { taskId: task.id, title: task.title });
    try {
      // INTENTIONAL BUG: This will trigger IntegrityError due to unique constraint
      const duplicate = await tasksApi.duplicate(task.id);
      setTasks((prev) => [...prev, duplicate]);
      Sentry.metrics.count("ui.task.duplicated", 1);
      Sentry.logger.info("Task duplicated successfully", { originalId: task.id, newId: duplicate.id });
    } catch (err) {
      Sentry.metrics.count("ui.task.duplicate_error", 1);
      Sentry.logger.error("Failed to duplicate task (IntegrityError expected)", { taskId: task.id, error: err instanceof Error ? err.message : "Unknown error" });
      setError(err instanceof Error ? err.message : "Failed to duplicate task");
    }
  };

  const handleBulkDelete = async () => {
    Sentry.logger.info("User initiating bulk delete");
    const taskIds = tasks.map((t) => t.id);

    // INTENTIONAL BUG: Add a non-existent ID to trigger partial failure
    const idsWithBug = [...taskIds, 99999];

    // INTENTIONAL BUG: Fire concurrent deletes WITHOUT proper error handling
    // This demonstrates unhandled promise rejections
    const deletePromises = idsWithBug.map((id) => {
      // Intentionally NOT catching errors on individual promises
      return tasksApi.delete(id);
    });

    // INTENTIONAL BUG: Promise.all will reject on first error, leaving other promises unhandled
    Promise.all(deletePromises).then(() => {
      setTasks([]);
      Sentry.metrics.count("ui.task.bulk_deleted", taskIds.length);
      Sentry.logger.info("Bulk delete completed", { count: taskIds.length });
    });
    // INTENTIONAL: No .catch() - this creates unhandled promise rejection
  };

  const handleAutoGeneratedTasks = async (generatedTasks: Array<{ title: string; description: string }>) => {
    Sentry.logger.info("Adding auto-generated tasks", { count: generatedTasks.length });
    for (const taskData of generatedTasks) {
      await handleCreateTask(taskData);
    }
  };

  if (loading) {
    return <div className="loading">Loading tasks...</div>;
  }

  return (
    <div className="app">
      <header>
        <h1>AI Task Manager</h1>
        <p>Powered by OpenAI + Sentry</p>
      </header>

      {error && (
        <div className="error-banner">
          {error}
          <button onClick={() => setError(null)}>Dismiss</button>
        </div>
      )}

      <main>
        <section className="tasks-section">
          <h2>Tasks</h2>
          <TaskForm onSubmit={handleCreateTask} isLoading={false} />
          {tasks.length > 0 && (
            <div className="bulk-actions">
              <button onClick={handleBulkDelete} className="btn-danger">
                Bulk Delete All
              </button>
            </div>
          )}
          <TaskList
            tasks={tasks}
            onToggleComplete={handleToggleComplete}
            onDelete={handleDelete}
            onCategorize={handleCategorize}
            onTaskClick={handleTaskClick}
            onDuplicate={handleDuplicate}
          />
        </section>

        <aside className="ai-section">
          <AIAssistant
            onSuggestionSelect={handleSuggestionSelect}
            onAutoGeneratedTasks={handleAutoGeneratedTasks}
          />
        </aside>
      </main>
    </div>
  );
}

export default App;
