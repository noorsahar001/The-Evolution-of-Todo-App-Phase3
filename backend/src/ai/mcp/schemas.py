"""MCP Tool schemas for input/output validation.

Per FR-012: Agents operate exclusively through MCP tools.
Per contracts/mcp-tools.md: Tool input/output specifications.
"""

from pydantic import BaseModel, Field
from typing import Optional


# ============================================================================
# ADD TASK TOOL
# ============================================================================

class AddTaskInput(BaseModel):
    """Input schema for add_task tool."""
    user_id: int = Field(..., description="Authenticated user ID")
    title: str = Field(..., min_length=1, max_length=200, description="Task title")
    description: Optional[str] = Field(None, max_length=2000, description="Optional task description")


class AddTaskResult(BaseModel):
    """Output schema for add_task tool."""
    success: bool
    task_id: Optional[int] = None
    title: Optional[str] = None
    error: Optional[str] = None
    message: Optional[str] = None


# ============================================================================
# LIST TASKS TOOL
# ============================================================================

class ListTasksInput(BaseModel):
    """Input schema for list_tasks tool."""
    user_id: int = Field(..., description="Authenticated user ID")
    filter: Optional[str] = Field("all", description="Filter: 'all', 'pending', or 'completed'")


class TaskInfo(BaseModel):
    """Task information for list results."""
    id: int
    title: str
    description: Optional[str]
    is_completed: bool
    created_at: str


class ListTasksResult(BaseModel):
    """Output schema for list_tasks tool."""
    success: bool
    tasks: list[TaskInfo] = []
    count: int = 0
    filter: str = "all"
    error: Optional[str] = None
    message: Optional[str] = None


# ============================================================================
# COMPLETE TASK TOOL
# ============================================================================

class CompleteTaskInput(BaseModel):
    """Input schema for complete_task tool."""
    user_id: int = Field(..., description="Authenticated user ID")
    task_id: int = Field(..., description="Task ID to complete")


class CompleteTaskResult(BaseModel):
    """Output schema for complete_task tool."""
    success: bool
    task_id: Optional[int] = None
    title: Optional[str] = None
    error: Optional[str] = None
    message: Optional[str] = None


# ============================================================================
# UPDATE TASK TOOL
# ============================================================================

class UpdateTaskInput(BaseModel):
    """Input schema for update_task tool."""
    user_id: int = Field(..., description="Authenticated user ID")
    task_id: int = Field(..., description="Task ID to update")
    title: Optional[str] = Field(None, min_length=1, max_length=200, description="New title")
    description: Optional[str] = Field(None, max_length=2000, description="New description")


class UpdateTaskResult(BaseModel):
    """Output schema for update_task tool."""
    success: bool
    task_id: Optional[int] = None
    title: Optional[str] = None
    error: Optional[str] = None
    message: Optional[str] = None


# ============================================================================
# DELETE TASK TOOL
# ============================================================================

class DeleteTaskInput(BaseModel):
    """Input schema for delete_task tool."""
    user_id: int = Field(..., description="Authenticated user ID")
    task_id: int = Field(..., description="Task ID to delete")


class DeleteTaskResult(BaseModel):
    """Output schema for delete_task tool."""
    success: bool
    task_id: Optional[int] = None
    title: Optional[str] = None
    error: Optional[str] = None
    message: Optional[str] = None
