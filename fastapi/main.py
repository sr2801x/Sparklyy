from fastapi import FastAPI, HTTPException
from pydantic import BaseModel#for post,put
from typing import Optional #for patch
# astAPI library se FastAPI class import kar rahe hain. Isi class se hamari application banegi.
app=FastAPI()
# Yahan hum FastAPI class ka ek object bana rahe hain aur use app naam de rahe hain. Yeh app hamari poori application hai. Saare routes isi app se jude honge.
@app.get("/")
# Yeh ek decorator hai. Matlab: "Neeche wala function tab chalao jab koi client / path pe GET request bheje." Yahan "/" root path hai (yaani sirf http://127.0.0.1:8000/).
def home():#Ek normal Python function. Jab request aayegi, FastAPI isi function ko call karega. Function ka naam kuch bhi ho sakta hai.
    return {"message":"welcome to Employee Management API "}
    # Hum ek Python dictionary return kar rahe hain. FastAPI ise automatically JSON response mein convert karke client ko bhej deta hai.

class EmployeeCreate(BaseModel):
    name:str
    department:str
    salary:int

class EmployeeUpdate(BaseModel):
    name:Optional[str]=None
    department:Optional[str]=None
    salary:Optional[int]=None  

employees = [
    {"id": 1, "name": "sneha", "department": "engineering","salary":70000},
    {"id": 2, "name": "amisha", "department": "engineering","salary":70000},
    {"id": 3, "name": "john", "department": "hr","salary":50000}
]

@app.post("/employees", status_code=201)
def employeeCreate(employee: EmployeeCreate):
    if employees:
        new_id=employees[-1]["id"]+1
    else:
        new_id=1    
    new_employee={"id":new_id, "name":employee.name,"department":employee.department,"salary":employee.salary}
    employees.append(new_employee)
    return new_employee



@app.get("/employees")

def get_employees():
    return{"employees":employees}


@app.get("/employees/{employee_id}")

def get_employee(employee_id: int):
    for employee in employees:
        if employee["id"] == employee_id:
            return employee
    raise HTTPException(status_code=404, detail="Employee not found")

@app.put("/employees/{employee_id}")

def update_employee(employee_id: int, updated_employee: EmployeeCreate):
    for employee in employees:
        if employee["id"]== employee_id:
            employee["name"]=updated_employee.name
            employee["department"]=updated_employee.department
            employee["salary"]=updated_employee.salary
            return employee
    raise HTTPException(status_code=404, detail="Employee not found")

@app.patch("/employees/{employee_id}")  


def updatedfeild_employee(employee_id:int, updatedfeild_employee:EmployeeUpdate) :
    for employee in employees:
        if employee["id"]==employee_id:
            if updatedfeild_employee.name is not None:
                employee["name"]=updatedfeild_employee.name
            if updatedfeild_employee.department is not None:    
                employee["department"]=updatedfeild_employee.department
            if updatedfeild_employee.salary is not None:    
                employee["salary"]=updatedfeild_employee.salary
            return employee
    raise HTTPException(status_code=404, detail="Employee not found")     

@app.delete("/employees/{employee_id}",status_code=204)

def delete_employee(employee_id:int):
    for employee in employees:
        if employee["id"]==employee_id:
            employees.remove(employee)
            return 
    raise HTTPException(status_code=404, detail="Employee not found")
