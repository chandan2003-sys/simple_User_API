from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List
from uuid import uuid4

app = FastAPI(title="Teacher-Student LMS API")

# -------------------- In-memory DB (for now) --------------------
teachers = {}
students = {}
classes = {}
assignments = {}
submissions = {}

# -------------------- Schemas --------------------

class TeacherCreate(BaseModel):
    name: str = Field(..., min_length=2)
    subject: str

class StudentCreate(BaseModel):
    name: str = Field(..., min_length=2)
    grade: int = Field(..., ge=1, le=12)

class ClassCreate(BaseModel):
    name: str
    teacher_id: str

class AssignmentCreate(BaseModel):
    title: str
    description: str

class SubmissionCreate(BaseModel):
    student_id: str
    content: str

# -------------------- Teacher APIs --------------------

@app.post("/teachers")
def create_teacher(data: TeacherCreate):
    teacher_id = str(uuid4())
    teachers[teacher_id] = data.dict()
    return {"id": teacher_id, **data.dict()}

@app.get("/teachers/{teacher_id}")
def get_teacher(teacher_id: str):
    if teacher_id not in teachers:
        raise HTTPException(status_code=404, detail="Teacher not found")
    return {"id": teacher_id, **teachers[teacher_id]}

# -------------------- Student APIs --------------------

@app.post("/students")
def create_student(data: StudentCreate):
    student_id = str(uuid4())
    students[student_id] = data.dict()
    return {"id": student_id, **data.dict()}

@app.get("/students/{student_id}")
def get_student(student_id: str):
    if student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found")
    return {"id": student_id, **students[student_id]}

# -------------------- Class APIs --------------------

@app.post("/classes")
def create_class(data: ClassCreate):
    if data.teacher_id not in teachers:
        raise HTTPException(status_code=400, detail="Invalid teacher_id")

    class_id = str(uuid4())
    classes[class_id] = {
        "name": data.name,
        "teacher_id": data.teacher_id,
        "students": []
    }
    return {"id": class_id, **classes[class_id]}

@app.get("/classes/{class_id}")
def get_class(class_id: str):
    if class_id not in classes:
        raise HTTPException(status_code=404, detail="Class not found")
    return {"id": class_id, **classes[class_id]}

@app.post("/classes/{class_id}/join")
def join_class(class_id: str, student_id: str):
    if class_id not in classes:
        raise HTTPException(status_code=404, detail="Class not found")
    if student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found")

    classes[class_id]["students"].append(student_id)
    return {"message": "Student joined class"}

# -------------------- Assignment APIs --------------------

@app.post("/classes/{class_id}/assignments")
def create_assignment(class_id: str, data: AssignmentCreate):
    if class_id not in classes:
        raise HTTPException(status_code=404, detail="Class not found")

    assignment_id = str(uuid4())
    assignments[assignment_id] = {
        "class_id": class_id,
        **data.dict()
    }
    return {"id": assignment_id, **assignments[assignment_id]}

@app.get("/classes/{class_id}/assignments")
def get_assignments(class_id: str):
    return [
        {"id": aid, **adata}
        for aid, adata in assignments.items()
        if adata["class_id"] == class_id
    ]

# -------------------- Submission APIs --------------------

@app.post("/assignments/{assignment_id}/submit")
def submit_assignment(assignment_id: str, data: SubmissionCreate):
    if assignment_id not in assignments:
        raise HTTPException(status_code=404, detail="Assignment not found")
    if data.student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found")

    submission_id = str(uuid4())
    submissions[submission_id] = {
        "assignment_id": assignment_id,
        **data.dict()
    }
    return {"id": submission_id, "message": "Submission successful"}

@app.get("/assignments/{assignment_id}/submissions")
def get_submissions(assignment_id: str):
    return [
        {"id": sid, **sdata}
        for sid, sdata in submissions.items()
        if sdata["assignment_id"] == assignment_id
    ]
