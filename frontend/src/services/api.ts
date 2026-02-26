import * as Sentry from "@sentry/react";
import type { Task, CreateTaskInput, UpdateTaskInput } from "../types/task";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function fetchApi<T>(
  endpoint: string,
  options?: RequestInit
): Promise<T> {
  const method = options?.method || "GET";
  Sentry.logger.info(Sentry.logger.fmt`API request: ${method} ${endpoint}`);

  const response = await fetch(`${API_URL}${endpoint}`, {
    headers: {
      "Content-Type": "application/json",
    },
    ...options,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    Sentry.logger.error(Sentry.logger.fmt`API error: ${method} ${endpoint}`, {
      status: response.status,
      error: error.detail,
    });
    throw new Error(error.detail || `API error: ${response.status}`);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return response.json();
}

export const tasksApi = {
  list: () => fetchApi<Task[]>("/tasks"),

  get: (id: number) => fetchApi<Task>(`/tasks/${id}`),

  create: (data: CreateTaskInput) =>
    fetchApi<Task>("/tasks", {
      method: "POST",
      body: JSON.stringify(data),
    }),

  update: (id: number, data: UpdateTaskInput) =>
    fetchApi<Task>(`/tasks/${id}`, {
      method: "PATCH",
      body: JSON.stringify(data),
    }),

  delete: (id: number) =>
    fetchApi<void>(`/tasks/${id}`, {
      method: "DELETE",
    }),

  duplicate: (id: number) =>
    fetchApi<Task>(`/tasks/${id}/duplicate`, {
      method: "POST",
    }),

  bulkDelete: (taskIds: number[]) =>
    fetchApi<{ deleted: number[]; failed: number[] }>("/tasks/bulk-delete", {
      method: "POST",
      body: JSON.stringify({ task_ids: taskIds }),
    }),
};

export const aiApi = {
  categorize: (taskId: number) =>
    fetchApi<{ task_id: number; category: string }>("/ai/categorize", {
      method: "POST",
      body: JSON.stringify({ task_id: taskId }),
    }),

  suggestions: (count: number = 3) =>
    fetchApi<{ suggestions: string[] }>("/ai/suggestions", {
      method: "POST",
      body: JSON.stringify({ count }),
    }),

  productivity: () =>
    fetchApi<{
      total_tasks: number;
      completed_tasks: number;
      completion_rate: string;
      tasks_by_category: Record<string, number>;
    }>("/ai/productivity"),

  report: (delay: number = 10) =>
    fetchApi<{
      report: string;
      generated_at: string;
      task_count: number;
      duration_ms: number;
    }>(`/ai/report?delay=${delay}`),

  autoGenerate: (count: number = 3) =>
    fetchApi<Array<{ title: string; description: string }>>("/ai/auto-generate", {
      method: "POST",
      body: JSON.stringify({ count }),
    }),
};
