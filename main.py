from fastapi import FastAPI, HTTPException
from models import Task
from schemas import TaskCreate, TaskUpdate, TaskResponse
from dataclasses import asdict
import uvicorn

app = FastAPI()

tasks: dict[int, Task] = {}

@app.post("/tasks/", response_model=TaskResponse)
def create_task(task_data: TaskCreate):
    task_dict = task_data.model_dump()
    task_id = max(tasks.keys(), default=0) + 1

    task_dict['task_id'] = task_id
    new_task = Task(**task_dict)
    tasks[task_id] = new_task
    response_dict = asdict(new_task)
    return TaskResponse(**response_dict)

@app.get("/tasks", response_model=list[TaskResponse])
def get_tasks():
    result = []
    for task in tasks.values():
        task_dict = asdict(task)
        task_response = TaskResponse(**task_dict)
        result.append(task_response)
    return result


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )
    del tasks[task_id]
    return {"message": "Task deleted successfully"}


@app.patch("/tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, update_data: TaskUpdate):
    if task_id not in tasks:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    existing_task = tasks[task_id]
    existing_dict = asdict(existing_task)
    update_dict = update_data.model_dump(
        exclude_unset=True,
        exclude_none=True
    )
    updated_dict = {**existing_dict, **update_dict}
    updated_task = Task(**updated_dict)
    tasks[task_id] = updated_task

    return TaskResponse(**asdict(updated_task))

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)

#http://127.0.0.1:8000/docs