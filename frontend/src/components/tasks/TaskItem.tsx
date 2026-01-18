"use client";

import type { Task } from "@/types";

/**
 * Single task item component.
 *
 * Per FR-027: Display task with toggle, edit, delete actions.
 * Per US3, T085: Visual distinction for completed tasks.
 * Per US7, T090: Toggle completion handler.
 */
interface TaskItemProps {
  task: Task;
  onToggle: (id: number) => void;
  onEdit: (task: Task) => void;
  onDelete: (task: Task) => void;
  isLoading?: boolean;
}

export function TaskItem({
  task,
  onToggle,
  onEdit,
  onDelete,
  isLoading,
}: TaskItemProps) {
  return (
    <div
      className={`card-hover animate-fade-in group rounded-xl border p-5 shadow-lg shadow-black/10 backdrop-blur-sm ${
        task.is_completed
          ? "border-slate-700/50 bg-slate-800/40"
          : "border-slate-700/50 bg-slate-800/60 hover:border-violet-500/50 hover:bg-slate-800/80 hover:shadow-violet-500/10"
      } ${isLoading ? "pointer-events-none animate-subtle-pulse" : ""}`}
    >
      <div className="flex items-start gap-4">
        {/* Custom Checkbox for toggle */}
        <button
          onClick={() => onToggle(task.id)}
          disabled={isLoading}
          className={`mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-full border-2 transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-violet-500 focus:ring-offset-2 focus:ring-offset-slate-900 ${
            task.is_completed
              ? "border-violet-500 bg-gradient-to-br from-violet-500 to-fuchsia-500 shadow-md shadow-violet-500/30"
              : "border-slate-500 hover:border-violet-400 hover:bg-violet-500/10"
          }`}
          aria-label={task.is_completed ? "Mark as incomplete" : "Mark as complete"}
        >
          {task.is_completed && (
            <svg
              className="h-3.5 w-3.5 animate-checkmark text-white"
              fill="none"
              stroke="currentColor"
              strokeWidth={3}
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="M5 13l4 4L19 7"
              />
            </svg>
          )}
        </button>

        {/* Task content */}
        <div className="min-w-0 flex-1">
          <h3
            className={`text-base font-semibold transition-all duration-200 ${
              task.is_completed
                ? "text-slate-500 line-through decoration-slate-600"
                : "text-slate-100"
            }`}
          >
            {task.title}
          </h3>
          {task.description && (
            <p
              className={`mt-1.5 text-sm leading-relaxed transition-all duration-200 ${
                task.is_completed ? "text-slate-600" : "text-slate-400"
              }`}
            >
              {task.description}
            </p>
          )}
        </div>

        {/* Action buttons */}
        <div className="flex shrink-0 gap-1 opacity-0 transition-opacity duration-200 group-hover:opacity-100">
          <button
            onClick={() => onEdit(task)}
            disabled={isLoading}
            className="rounded-lg p-2 text-slate-500 transition-all duration-200 hover:bg-violet-500/20 hover:text-violet-400 focus:outline-none focus:ring-2 focus:ring-violet-500"
            aria-label="Edit task"
          >
            <svg
              className="h-4 w-4"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"
              />
            </svg>
          </button>
          <button
            onClick={() => onDelete(task)}
            disabled={isLoading}
            className="rounded-lg p-2 text-slate-500 transition-all duration-200 hover:bg-red-500/20 hover:text-red-400 focus:outline-none focus:ring-2 focus:ring-red-500"
            aria-label="Delete task"
          >
            <svg
              className="h-4 w-4"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"
              />
            </svg>
          </button>
        </div>
      </div>
    </div>
  );
}
