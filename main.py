from fastapi import FastAPI, HTTPException, Query, Path
from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum
from datetime import datetime

# 创建具有详细文档的 FastAPI 应用
app = FastAPI(
    title="任务管理系统 API",
    description="""
    这是一个任务管理系统的 API 服务。
    提供了完整的任务管理功能，包括：
    - 任务的创建、查询、更新和删除
    - 任务状态的管理
    - 任务优先级的设置
    - 批量操作功能
    
    该 API 文档完整展示了各个端点的功能，参数说明和返回值，可用于生成其他服务。
    """,
    version="1.0.0",
)


class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class TaskStatus(str, Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class TaskBase(BaseModel):
    title: str = Field(..., description="任务标题", example="完成项目报告")
    description: Optional[str] = Field(
        None, description="任务描述", example="编写第三季度项目进展报告"
    )
    priority: TaskPriority = Field(..., description="任务优先级")
    due_date: Optional[datetime] = Field(None, description="任务截止日期")


class TaskCreate(TaskBase):
    pass


class Task(TaskBase):
    id: int = Field(..., description="任务ID")
    status: TaskStatus = Field(..., description="任务状态")
    created_at: datetime = Field(..., description="创建时间")


# 模拟数据存储
tasks = []
task_id_counter = 1


@app.post(
    "/tasks/",
    response_model=Task,
    tags=["tasks"],
    summary="创建新任务",
    description="创建一个新的任务项，包含标题、描述、优先级等信息",
)
async def create_task(task: TaskCreate):
    """
    创建新任务，要求：
    - 必须提供任务标题
    - 可以设置任务优先级（低/中/高）
    - 可以设置任务截止日期
    """
    global task_id_counter
    new_task = Task(
        id=task_id_counter,
        status=TaskStatus.TODO,
        created_at=datetime.now(),
        **task.dict(),
    )
    tasks.append(new_task)
    task_id_counter += 1
    return new_task


@app.get(
    "/tasks/",
    response_model=List[Task],
    tags=["tasks"],
    summary="获取任务列表",
    description="获取所有任务的列表，支持通过状态和优先级过滤",
)
async def list_tasks(
    status: Optional[TaskStatus] = Query(None, description="按状态过滤"),
    priority: Optional[TaskPriority] = Query(None, description="按优先级过滤"),
):
    """
    获取任务列表，支持：
    - 可选的状态过滤
    - 可选的优先级过滤
    - 返回符合条件的所有任务
    """
    filtered_tasks = tasks
    if status:
        filtered_tasks = [t for t in filtered_tasks if t.status == status]
    if priority:
        filtered_tasks = [t for t in filtered_tasks if t.priority == priority]
    return filtered_tasks


@app.get(
    "/tasks/{task_id}",
    response_model=Task,
    tags=["tasks"],
    summary="获取任务详情",
    description="通过任务ID获取单个任务的详细信息",
)
async def get_task(task_id: int = Path(..., description="要获取的任务ID", ge=1)):
    """
    获取单个任务的详细信息：
    - 任务必须存在
    - 返回任务的完整信息
    """
    task = next((t for t in tasks if t.id == task_id), None)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.patch(
    "/tasks/{task_id}/status",
    response_model=Task,
    tags=["tasks"],
    summary="更新任务状态",
    description="更新指定任务的状态（待办/进行中/已完成）",
)
async def update_task_status(
    task_id: int = Path(..., description="要更新的任务ID", ge=1),
    status: TaskStatus = Query(..., description="新的任务状态"),
):
    """
    更新任务状态：
    - 任务必须存在
    - 新状态必须是有效的状态值
    - 返回更新后的任务信息
    """
    task = next((t for t in tasks if t.id == task_id), None)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    task.status = status
    return task


@app.delete(
    "/tasks/{task_id}", tags=["tasks"], summary="删除任务", description="删除指定的任务"
)
async def delete_task(task_id: int = Path(..., description="要删除的任务ID", ge=1)):
    """
    删除指定的任务：
    - 任务必须存在
    - 删除成功返回确认信息
    """
    task = next((t for t in tasks if t.id == task_id), None)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    tasks.remove(task)
    return {"message": "Task deleted successfully"}
