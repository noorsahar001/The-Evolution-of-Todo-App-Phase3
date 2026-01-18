"use client";

import { useState, useEffect, useCallback } from "react";
import { useRouter } from "next/navigation";
import type { Task, TaskCreate, TaskUpdate } from "@/types";
import {
  getTasks,
  createTask,
  updateTask,
  deleteTask,
  toggleTask,
  ApiError,
} from "@/lib/api";
import { TaskList } from "@/components/tasks/TaskList";
import { TaskForm } from "@/components/tasks/TaskForm";
import { DeleteConfirm } from "@/components/tasks/DeleteConfirm";
import { TASK_REFRESH_EVENT } from "@/components/chat/ChatbotWidget";

/**
 * Dashboard page for task management.
 *
 * Per FR-026, US3, T073: Task dashboard page.
 * Per T083: Fetch and display tasks on load.
 * Per T086, T088, T089: Create, edit, delete task flows.
 * Per T091: Loading states during API calls.
 * Per T092: Handle and display API errors.
 */
export default function DashboardPage() {
  const router = useRouter();

  // State
  const [tasks, setTasks] = useState<Task[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Form state
  const [showForm, setShowForm] = useState(false);
  const [editingTask, setEditingTask] = useState<Task | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Delete state
  const [deletingTask, setDeletingTask] = useState<Task | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);

  // Loading state for individual task operations
  const [loadingTaskId, setLoadingTaskId] = useState<number | null>(null);

  // Fetch tasks
  const fetchTasks = useCallback(async () => {
    try {
      setError(null);
      const data = await getTasks();
      setTasks(data);
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        // Redirect to login if unauthorized
        router.push("/login");
        return;
      }
      setError(err instanceof Error ? err.message : "Failed to load tasks");
    } finally {
      setIsLoading(false);
    }
  }, [router]);

  // Load tasks on mount
  useEffect(() => {
    fetchTasks();
  }, [fetchTasks]);

  // Listen for task refresh events from chatbot
  useEffect(() => {
    const handleTaskRefresh = () => {
      fetchTasks();
    };

    window.addEventListener(TASK_REFRESH_EVENT, handleTaskRefresh);

    return () => {
      window.removeEventListener(TASK_REFRESH_EVENT, handleTaskRefresh);
    };
  }, [fetchTasks]);

  // Handle create task
  const handleCreate = async (data: TaskCreate | TaskUpdate) => {
    setIsSubmitting(true);
    try {
      const newTask = await createTask(data as TaskCreate);
      setTasks((prev) => [newTask, ...prev]);
      setShowForm(false);
    } catch (err) {
      throw err; // Let the form handle the error
    } finally {
      setIsSubmitting(false);
    }
  };

  // Handle update task
  const handleUpdate = async (data: TaskCreate | TaskUpdate) => {
    if (!editingTask) return;

    setIsSubmitting(true);
    try {
      const updatedTask = await updateTask(editingTask.id, data as TaskUpdate);
      setTasks((prev) =>
        prev.map((t) => (t.id === updatedTask.id ? updatedTask : t))
      );
      setEditingTask(null);
    } catch (err) {
      throw err; // Let the form handle the error
    } finally {
      setIsSubmitting(false);
    }
  };

  // Handle toggle task
  const handleToggle = async (id: number) => {
    setLoadingTaskId(id);
    try {
      const updatedTask = await toggleTask(id);
      setTasks((prev) =>
        prev.map((t) => (t.id === updatedTask.id ? updatedTask : t))
      );
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        router.push("/login");
        return;
      }
      setError(err instanceof Error ? err.message : "Failed to toggle task");
    } finally {
      setLoadingTaskId(null);
    }
  };

  // Handle delete task
  const handleDelete = async () => {
    if (!deletingTask) return;

    setIsDeleting(true);
    try {
      await deleteTask(deletingTask.id);
      setTasks((prev) => prev.filter((t) => t.id !== deletingTask.id));
      setDeletingTask(null);
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        router.push("/login");
        return;
      }
      setError(err instanceof Error ? err.message : "Failed to delete task");
    } finally {
      setIsDeleting(false);
    }
  };

  // Cancel form
  const handleCancel = () => {
    setShowForm(false);
    setEditingTask(null);
  };

  // Open edit form
  const handleEdit = (task: Task) => {
    setEditingTask(task);
    setShowForm(false);
  };

  // Open delete confirm
  const handleDeleteClick = (task: Task) => {
    setDeletingTask(task);
  };

  // Loading state
  if (isLoading) {
    return (
      <div className="flex flex-col items-center justify-center py-16">
        <div className="relative">
          <div className="h-12 w-12 animate-spin rounded-full border-4 border-slate-700 border-t-violet-500" />
          <div className="absolute inset-0 flex items-center justify-center">
            <div className="h-6 w-6 rounded-full bg-gradient-to-br from-violet-500 to-fuchsia-500 animate-pulse shadow-lg shadow-violet-500/30" />
          </div>
        </div>
        <p className="mt-4 text-sm font-medium text-slate-400">Loading your tasks...</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Error display */}
      {error && (
        <div className="animate-fade-in rounded-xl bg-red-500/10 p-4 border border-red-500/30 shadow-lg shadow-red-500/5">
          <div className="flex items-center">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-red-500/20">
              <svg
                className="h-5 w-5 text-red-400"
                viewBox="0 0 20 20"
                fill="currentColor"
              >
                <path
                  fillRule="evenodd"
                  d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
                  clipRule="evenodd"
                />
              </svg>
            </div>
            <div className="ml-4 flex-1">
              <p className="text-sm font-medium text-red-400">{error}</p>
            </div>
            <button
              onClick={() => setError(null)}
              className="ml-4 rounded-lg p-2 text-red-400/70 hover:bg-red-500/20 hover:text-red-400 focus:outline-none focus:ring-2 focus:ring-red-500 transition-all duration-200"
            >
              <span className="sr-only">Dismiss</span>
              <svg className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                <path
                  fillRule="evenodd"
                  d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z"
                  clipRule="evenodd"
                />
              </svg>
            </button>
          </div>
        </div>
      )}

      {/* Create task button or form */}
      {!showForm && !editingTask && (
        <button
          onClick={() => setShowForm(true)}
          className="group btn-scale flex w-full items-center justify-center gap-3 rounded-xl border-2 border-dashed border-slate-700 bg-slate-800/30 p-5 text-slate-400 shadow-lg shadow-black/10 transition-all duration-200 hover:border-violet-500/50 hover:bg-slate-800/60 hover:text-violet-400 hover:shadow-violet-500/10 focus:outline-none focus:ring-2 focus:ring-violet-500 focus:ring-offset-2 focus:ring-offset-slate-900"
        >
          <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-slate-700/50 transition-all duration-200 group-hover:bg-gradient-to-br group-hover:from-violet-500 group-hover:to-fuchsia-500 group-hover:shadow-lg group-hover:shadow-violet-500/25">
            <svg
              className="h-5 w-5 text-slate-400 transition-all duration-200 group-hover:text-white"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M12 4v16m8-8H4"
              />
            </svg>
          </div>
          <span className="text-base font-semibold">Add New Task</span>
        </button>
      )}

      {/* Create form */}
      {showForm && (
        <TaskForm
          onSubmit={handleCreate}
          onCancel={handleCancel}
          isLoading={isSubmitting}
        />
      )}

      {/* Edit form */}
      {editingTask && (
        <TaskForm
          task={editingTask}
          onSubmit={handleUpdate}
          onCancel={handleCancel}
          isLoading={isSubmitting}
        />
      )}

      {/* Task list */}
      <TaskList
        tasks={tasks}
        onToggle={handleToggle}
        onEdit={handleEdit}
        onDelete={handleDeleteClick}
        loadingTaskId={loadingTaskId}
      />

      {/* Delete confirmation modal */}
      {deletingTask && (
        <DeleteConfirm
          task={deletingTask}
          onConfirm={handleDelete}
          onCancel={() => setDeletingTask(null)}
          isLoading={isDeleting}
        />
      )}
    </div>
  );
}
