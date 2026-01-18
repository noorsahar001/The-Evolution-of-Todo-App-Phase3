"use client";

import type { Task } from "@/types";
import { TaskItem } from "./TaskItem";

/**
 * Task list component.
 *
 * Per FR-026, US3, T079: Display task array or empty state.
 * Per T084: Show "No tasks yet" empty state.
 */
interface TaskListProps {
  tasks: Task[];
  onToggle: (id: number) => void;
  onEdit: (task: Task) => void;
  onDelete: (task: Task) => void;
  loadingTaskId?: number | null;
}

export function TaskList({
  tasks,
  onToggle,
  onEdit,
  onDelete,
  loadingTaskId,
}: TaskListProps) {
  if (tasks.length === 0) {
    return (
      <div className="animate-fade-in rounded-2xl border-2 border-dashed border-slate-700 bg-slate-800/30 p-16 text-center backdrop-blur-sm">
        <div className="mx-auto flex h-20 w-20 items-center justify-center rounded-full bg-gradient-to-br from-violet-500/20 to-fuchsia-500/20 shadow-lg shadow-violet-500/10">
          <svg
            className="h-10 w-10 text-violet-400"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={1.5}
              d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4"
            />
          </svg>
        </div>
        <h3 className="mt-6 text-xl font-semibold text-slate-200">No tasks yet</h3>
        <p className="mt-2 text-slate-400">
          Your todo list is empty. Add your first task to get started!
        </p>
        <div className="mt-6 flex items-center justify-center gap-2 text-sm text-violet-400">
          <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 10l7-7m0 0l7 7m-7-7v18" />
          </svg>
          Click the button above to add a task
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {tasks.map((task) => (
        <TaskItem
          key={task.id}
          task={task}
          onToggle={onToggle}
          onEdit={onEdit}
          onDelete={onDelete}
          isLoading={loadingTaskId === task.id}
        />
      ))}
    </div>
  );
}
