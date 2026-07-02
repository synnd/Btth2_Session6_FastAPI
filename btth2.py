from fastapi import FastAPI, HTTPException, status, Query
from pydantic import BaseModel, Field
from typing import Optional

class Student(BaseModel):
    code: str = Field(..., min_length=1, description="Mã học viên, không được rỗng")
    name: str = Field(..., min_length=1, description="Tên học viên, không được rỗng")
    email: str = Field(..., min_length=1, description="Email học viên, không được rỗng")
    age: int = Field(..., gt=0, description="Tuổi phải lớn hơn 0") 

app = FastAPI()

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]

@app.get('/students', status_code=status.HTTP_200_OK)
def get_students(
    keyword: Optional[str] = Query(None, description="Tìm theo name, code hoặc email"),
    min_age: Optional[int] = Query(None, description="Tuổi từ mức này trở lên"),
    max_age: Optional[int] = Query(None, description="Tuổi nhỏ hơn hoặc bằng mức này")
):
    filtered_students = students.copy()
    
    if keyword:
        keyword_lower = keyword.lower()
        filtered_students = [
            s for s in filtered_students 
            if keyword_lower in s['name'].lower() 
            or keyword_lower in s['code'].lower()
            or keyword_lower in s['email'].lower()
        ]
        
    # Lọc theo min_age
    if min_age is not None:
        filtered_students = [s for s in filtered_students if s['age'] >= min_age]
        
    # Lọc theo max_age
    if max_age is not None:
        filtered_students = [s for s in filtered_students if s['age'] <= max_age]
        
    return {
        'message': 'Lấy danh sách học viên thành công',
        'data': filtered_students
    }

# 2. Thêm mới học viên
@app.post('/students', status_code=status.HTTP_201_CREATED)
def post_students(student: Student):
    # Kiểm tra code không được trùng
    if any(s['code'].lower() == student.code.lower() for s in students):
        raise HTTPException(status_code=400, detail="Mã học viên (code) đã tồn tại")
    
    next_id = max((s['id'] for s in students), default=0) + 1
    new_student = {
        'id': next_id,
        'code': student.code,
        'name': student.name,
        'email': student.email,
        'age': student.age
    }
    students.append(new_student)
    return {
        "message": "Thêm học viên thành công",
        "data": new_student
    }

# 3. Lấy chi tiết học viên
@app.get('/students/{student_id}')
def get_student_by_id(student_id: int):
    found_student = next((s for s in students if s['id'] == student_id), None)
    if found_student:
        return {
            'message': f"Thông tin học viên {found_student['id']}",
            'data': found_student
        }
    else:
        raise HTTPException(status_code=404, detail="Student not found")

# 4. Cập nhật học viên
@app.put('/students/{student_id}')
def update_student(student_id: int, updated_student: Student):
    found_student = next((s for s in students if s['id'] == student_id), None)
    
    if not found_student:
        raise HTTPException(status_code=404, detail="Student not found")
        
    if any(s['code'].lower() == updated_student.code.lower() and s['id'] != student_id for s in students):
        raise HTTPException(status_code=400, detail="Mã học viên (code) đã bị trùng lặp")

    found_student['code'] = updated_student.code
    found_student['name'] = updated_student.name
    found_student['email'] = updated_student.email
    found_student['age'] = updated_student.age
    
    return {
        'message': 'Cập nhật thông tin học viên thành công',
        'data': found_student
    }

# 5. Xóa học viên
@app.delete('/students/{student_id}')
def delete_student(student_id: int):
    found_student = next((s for s in students if s['id'] == student_id), None)
    if found_student:
        students.remove(found_student)
        return {
            'message': 'Xóa học viên thành công!',
            'data': found_student
        }
    else: 
        raise HTTPException(status_code=404, detail="Student not found")