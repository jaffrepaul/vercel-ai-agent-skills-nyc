export interface Task {
  id: number;
  title: string;
  description: string | null;
  category: string | null;
  completed: boolean;
  created_at: string;
  updated_at: string;
}

export interface CreateTaskInput {
  title: string;
  description?: string;
}

export interface UpdateTaskInput {
  title?: string;
  description?: string;
  category?: string;
  completed?: boolean;
}
