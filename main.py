from fastapi import FastAPI
from pydantic import BaseModel
# lets use status code for professional api
from fastapi import status
app=FastAPI()

todos=[]

class Todo(BaseModel):
    id:int
    title:str
    completed:bool

@app.post("/todos")
def create_todo(todo:Todo):
    todos.append(todo)
    return {"message":"ToDo added","data":todo}

@app.get("/todos")
def get_todos():
    return todos

# lets read one id
@app.get("/todos/{todo_id}")
def get_todo(todo_id:int):
    for todo in todos:
        if todo.id == todo_id:
            return todo
    return {"error:todo not found"}  

# update data
@app.put("/todos/{todo_id}")
def update_todo(todo_id:int,updated_todo:Todo):
    for index,todo in enumerate(todos):
        if todo.id == todo_id:
            todos[index]=updated_todo
            return {
                "message":"Data Updated",
                "data":updated_todo
            }
    return {"error":"todo not found"}    

@app.delete("/todos/{todo_id}")
def delete_todo(todo_id:int):
    for index,todo in enumerate(todos):
        if todo.id==todo_id:
            todos.pop(index)
            return {
                "message":"todo deleted"
            }     
    return {"error": "todo not found"}    


# response model - hide sensitive information
class User(BaseModel):
    name:str
    age:int
    password:str

class UserResponse(BaseModel):
    name:str
    age:int

@app.get("/user",response_model=UserResponse)   
# it will show only name and age but not password
def get_user():
    return{
        "name":"HARI",
        "age":26,
        "password":"abc@com"
    } 

# real world api PUT/users/101?notify=true     users/101=path parmas, ?notify=true=query params
# request body=
# {
#     "name":"Hari",
#     "age":26
# }

employees=[]
class Employee(BaseModel):
    name:str
    age:int

@app.post("/employees") 
def create_employee(employee:Employee):
    employees.append(employee)
    return{
        "message":"employee created",
        "data":employee
    }

@app.put("/employees/{employee_id}")
def updated_employee(employee_id:int,employee:Employee,notify:bool=False):
    if employee_id<len(employees):
        employees[employee_id]=employee
        return{
            "message":"Employee updated",
            "notify":notify,
            "data":employee
        }
    return {
        "error":"Employee not found"
    }


@app.post("/create_students",status_code=status.HTTP_201_CREATED)
def create_students():
    return{
        "message":"student created"
    }

# custom response
@app.get("/students")
def get_students():
    return{
        "status":"Success",
        "message":"student fetched",
        "data":{
            "name":"Hari",
            "age":25
        }
    }

# error handling use HTTPException
# HTTPException is built in class in fastapi and used for raising custom error 
from fastapi import HTTPException
@app.get("/students/{student_id}")
def get_student(student_id:int):
    if student_id != 1:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )
    return{
        "id":1,
        "name":"Hari"
    }


# custom error handling
from fastapi import Request
from fastapi.responses import JSONResponse

class StudentNotFoundException(Exception):
    def __init__(self, name:str):
        self.name=name

@app.exception_handler(StudentNotFoundException)
def student_not_found_handler(request:Request,exc:StudentNotFoundException):
    return JSONResponse(
        status_code=404,
        content={
            "status":"error",
            "message":f"Student {exc.name} not found"
        }
    )
        

    
    

@app.get("/student/{name}")
def get_student(name:str):
    if name!="Hari":
        raise StudentNotFoundException(name)
    return{
        "name":name
    }

# Dependency injection 
from fastapi import Depends

# def common_logic():
#     return{
#         "message":"Common logic executed"
#     }

# @app.get("/home")
# def home(data=Depends(common_logic)):
#     return data

# reusable logic
# def get_current_student():
#     return {
#         "student":"hari"
#     }

# @app.get("/profile")
# def profile(student=Depends(get_current_student)):
#     return student

# @app.get("/dashboard")
# def dashboard(student=Depends(get_current_student)):
#     return student

# auth example intro
from fastapi import Header
# sending token in headers not in json
def verify_token(token:str=Header(None)):
    if token!="mysecrettoken":
        raise HTTPException(
            status_code=401,
            detail="Unauthorized"
        )
    return {
        "student":"Authorized"
    }

@app.get("/secure-data")
def secure_data(student=Depends(verify_token)):
    return {
        "message":"Secure data accessed",
        "student":student
    }

# middleware
# @app.middleware("http")
# # middleware is asynchronous =it handle multiple ticket at a time
# async def my_middleware(request:Request,call_next):
#     print("Request received")
#     response=await call_next(request)
#     print("Response sent")
#     return response

# logging middleware
import time
@app.middleware("http")
async def logging_middleware(request:Request,call_next):
    start_time=time.time()
    response=await call_next(request)
    process_time=time.time()-start_time
    print(f"Path:{request.url.path} | Time:{process_time}")
    return response

# callnext callnext request ko next step tak bhejti hai (middleware work on each request)
# middleware is global and dependency are per rout (dependency run on specific api also)

# database integration
# sqlite is a light weight database and stored data in the form of file 
import sqlite3

conn=sqlite3.connect("test.db",check_same_thread=False)
# test.db is file where we stored our database
cursor=conn.cursor()
# cursor will run sql query
# for running. sql query we need cursor

# create a table
cursor.execute("""
CREATE TABLE IF NOT EXISTS todos_table (
        id INTEGER PRIMARY KEY,
        title TEXT,
        completed TEXT
    )
""")

# for saving changes in db use commit
conn.commit()

# make route for this sqlite
@app.get("/")
def home():
    return{
        "message":"Sqlite connected"
    }
 
#  first api call will happen then sl query will run and then data will stored in db or fetch and then we will get response
# sqlite uses sql query to handle databases and use for small application
# sqlalchemy handle database using python (sql query not needed) sqlalchemy use for big app

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from sqlalchemy import String,Column,Integer
from fastapi import FastAPI,Depends
DATABASE_URL="sqlite:///./test_sqlalchemy_db.db"

engine=create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread":False} 
)

sessionLocal=sessionmaker(bind=engine)
Base=declarative_base()


# creating model
class TODONEW(Base):
    __tablename__="todonew"
    id=Column(Integer,primary_key=True,index=True)
    title=Column(String)
    completed=Column(String)

# creating table in database
Base.metadata.create_all(bind=engine)

def get_db():
    db=sessionLocal()
    try:
        yield db
    finally:
        db.close()

# through the get_db we can access db in each api 
@app.get("/test")
def test_home(db: Session=Depends(get_db)):
    return{
        "message":"DB Connected "
    }

# CRUD in sqlalchemy
@app.post("/todos_sqlalchemy")
def create_todo(title:str,db:Session=Depends(get_db)):
    todo=TODONEW(title=title,completed="False")
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return {
        "message":"Todo created",
        "data":todo
    }
# read all data
@app.get("/todos_sqlalchemy")
def get_todos(db:Session=Depends(get_db)):
    todos=db.query(TODONEW).all()    # read all the data
    return{
        "Total":len(todos),
        "data":todos
    }

# fetch based on id 
@app.get("/todos_sqlalchemy/{todo_id}")

def get_todo(todo_id=int, db:Session=Depends(get_db)):
    todo=db.query(TODONEW).filter(TODONEW.id==todo_id).first()
    if not todo:
        raise HTTPException(status_code=404,detail="Todo not found")
    return todo

# update
@app.put("/todos_sqlalchemy/{todo_id}")
def update_todo(todo_id:int, title:str, db:Session=Depends(get_db)):
    todo=db.query(TODONEW).filter(TODONEW.id==todo_id).first()
    if not todo:
        raise HTTPException(status_code=404,detail="Todo not found")
    
    todo.title=title
    db.commit()
    db.refresh(todo)
    return{
        "message":"updated Todo",
        "data":todo
    }

@app.delete("/todos_sqlalchemy/{todo_id}")
def delete_todo(todo_id:int,db:Session=Depends(get_db)):
    todo=db.query(TODONEW).filter(TODONEW.id==todo_id).first()
    if not todo:
        raise HTTPException(status_code=404,detail="todo not found")
    db.delete(todo)
    db.commit()
    return{
        "message":"Todo deleted"
    }

# ----------------------
# async can handle multiple request at a time ,async is concurrent

# # synchronus program
import time
# def task():
#     time.sleep(3)
#     return "done"

# # asynchronous program
import asyncio  #for async first import asyncio
# async def task():
#     await asyncio.sleep(3)
#     return "done"

# ------------------------------- 
@app.get("/task")
async def task():
    await asyncio.sleep(3)
    return {
        "message":"async api"
    }

# authentication 
# JWT -json web token
# first we have to install JWT library pip install python-jose
from fastapi import FastAPI,Header,HTTPException,Depends
from jose import jwt,JWTError  #jose -javascript object signature encription
from datetime import datetime,timedelta,timezone

SECRET_KEY="mysecret"
ALGORITHM="HS256"

# creating token
def create_token(data:dict):
    to_encode=data.copy()
    expire=datetime.now(timezone.utc)+timedelta(minutes=30)
    # upload in payload
    to_encode.update({
        "exp":expire
    })
    # now generate token
    token=jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)
    return token
    
# Login API (token generte through login api)
@app.post("/login")
def login(username:str,password:str):
    if username!="admin" or password!="1234":
        raise HTTPException(
            status_code=401,
            detail="Invalid username and password"
        )
    token=create_token({
        "sub":username
    })
    return{
        "access_token":token
    }
# token verification
def verify_token(token:str=Header(None)):

    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        return payload
    except:
        raise HTTPException(
            status_code=401,
            detail="invlaid  or expired token"
        )

# protected route 
@app.get("/secure")
def secure_data(user=Depends(verify_token)):
    return{
        "message":"Secure data accessesd",
        "user":user
    }

#oauth2 is more secure than jwt
# we have to install python-jose,passlib[bcrypt],python-multipart
from fastapi.security import OAuth2PasswordBearer,OAuth2PasswordRequestForm

from passlib.context import CryptContext
SECRET_KEY2="mysecret"
ALGORITHM2="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30
# password haashing set
pwd_context=CryptContext(schemes=["bcrypt"],deprecated="auto")
# Oauth setup
oauth2_schema=OAuth2PasswordBearer(tokenUrl="login_oauth")

# dummy userdb
fake_user_db={
    "admin":{
        "username":"admin",
        "hashed_password":pwd_context.hash("1234")
    }
}

# hash password
def hash_password(password:str):
    return pwd_context.hash(password)

# verify password
def verify_password(plane_password,hashed_password):
    return pwd_context.verify(plane_password,hashed_password)

def create_token_oauth(data:dict):
    to_encode=data.copy()
    expire=datetime.now(timezone.utc)+timedelta(minutes=30)
    # upload in payload
    to_encode.update({
        "exp":expire
    })
    # now generate token
    token=jwt.encode(to_encode,SECRET_KEY2,algorithm2=ALGORITHM)
    return token

# login api(OAuth2 form)
@app.post("/login_oauth")
def login_oauth(form_data: OAuth2PasswordRequestForm = Depends()):
    user = fake_user_db.get(form_data.username)
    if not user or not verify_password(form_data.password,user["hashed_password"]):
        raise HTTPException(
            status_code=400,
            detail="Invalid username or password"
        )
    access_token = create_token({"sub":form_data.username})

    return {
        "access_token":access_token,
        "token_type":"bearer"
    }

#Token Varify
def verify_token_oauth(token: str = Depends(oauth2_schema)):
    try:
        payload = jwt.decode(token, SECRET_KEY2, algorithms2=[ALGORITHM])
        username: str = payload.get("sub")

        if username is None: 
            raise HTTPException(
                status_code=401,
                detail="Invalid token"
            )

        return username

    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )

#Protected Route
@app.get("/protected")
def protected_route(username: str = Depends(verify_token_oauth)):
    return {
        "message":"Hello you have access to this protected route!",
        "user":username
    }


# -------- file upload and download -----------
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
import os
import shutil

# app = FastAPI()

#Step-1: Ensure uploads folder exist

UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

#STEP-2:Static file set-up
#URL: HTTP://127.0.0.1:8080/FILES/<FILEnAME>
app.mount("/files",StaticFiles(directory=UPLOAD_DIR), name="files")

#Step-3:Upload file api
@app.post("/upload")
def upload_file(file: UploadFile = File(...)):
    filename = file.filename
    file_path = os.path.join(UPLOAD_DIR,filename)
    
    if not filename:
        raise HTTPException(status_code=400, detail="File not selected")
    
    with open(file_path,"wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

        return{
            "message":"File Uploaded successfully",
            "fileName":filename,
            "file_url": f"http://127.0.0.1:8000/files/{filename}"
        }
    
#Step-4:Get File URL API

@app.get("/files/{filename}")
def get_file(filename:str):
    file_path = os.path.join(UPLOAD_DIR,filename)

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    return{
        "file_url":f"http://127.0.0.1:8000/files/{filename}"
    }

@app.get("/home_file")
def home_file():
    return{
        "message":"File Uploaded api Running"
    }

# CORS connect frontend and backend lets fronted is running on 3000 port and backend is running on 8000 port so we have to use CORS both have different origin then browser will block the request until we allow the request from backend to frontend using CORS
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# app = FastAPI()

#Allowed Origins(Front-end URl)
origins = [
    "http://localhost:5173"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins = origins, #allowed FE
    allow_credentials = True,
    allow_methods = ["*"], #GET,PUT,POST,DELETE
    allow_headers=["*"]
)

@app.get("/cors")
def home_cors():
    return{
        "message":"CORS ENABLE API"
    }

# env variables
# env variables are used to store sensitive information like database credentials, api keys, secret keys etc
# we can use python-dotenv library to load env variables from .env file
# pip install python-dotenv

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
# import os
# from dotenv import load_dotenv
from config import settings

# app = FastAPI()

# load_dotenv()

#Allowed Origins(Front-end URl)
origins = settings.origins
# SECRET_KEY= os.getenv("SECRET_KEY")
# DB_URL = os.getenv("DB_URL")

app.add_middleware(
    CORSMiddleware,
    allow_origins = origins, #allowed FE
    allow_credentials = True,
    allow_methods = ["*"], #GET,PUT,POST,DELETE
    allow_headers=["*"]
)

@app.get("/env")
def home_env():
    return{
        "message":"CORS ENABLE API"
    }

# pytest is a testing framework for python and we can use it to write unit tests for our fastapi application
from fastapi import FastAPI
# install httpx or pytest library for testing pip install httpx

# app = FastAPI()


@app.get("/pytest2")
def home_test():
    return{
        "message":"Hello Hari"
    }

@app.get("/add")
def add(a:int, b:int):
    return{
        "result": a+b
    }

# for testing run pytest in another terminal and it will automatically detect the test_main.py file and run the tests. 

# web crawling and scraping
# web crawling is the process of automatically navigating the web and extracting information from web pages. 
# install beautifulsoup4 and requests library pip install beautifulsoup4 requests
# import requests
# from bs4 import BeautifulSoup

# url = "http://example.com"

# response = requests.get(url)

# soup = BeautifulSoup(requests.text,"html.parser")

# print(soup.title.text)

from fastapi import FastAPI
import requests
from bs4 import BeautifulSoup

# app = FastAPI()

@app.get("/news")
def get_news():
    url = "https://indianexpress.com/"

    response = requests.get(url)

    soup = BeautifulSoup(response.text, "html.parser")

    title = []

    for item in soup.find_all("a",class_="topblockNews__sidebarLink"):
        title.append(item.text)

    
    return{
        "news":title[:2]
    }

# pagination is the process of dividing a large set of data into smaller chunks or pages. It is used to improve the performance and user experience of web applications by loading only a subset of data at a time.


@app.get("/news_pagination")
def get_news2(page:int=1, limit:int=5):
    url = "https://indianexpress.com/"

    response = requests.get(url)

    soup = BeautifulSoup(response.text, "html.parser")

    title = []

    for item in soup.find_all("a",class_="topblockNews__sidebarLink"):
        title.append(item.text)

    # pagination logic
    start = (page-1)*limit
    end = start + limit
    return{
        "page":page,
        "limit":limit,
        "total":len(title),
        "data":title[start:end]
    }

# caching in fastapi is the process of storing frequently accessed data in memory or disk to improve the performance and reduce the response time of web applications. It is used to avoid repeated computation or database queries for the same data.
# we can use fastapi-cache library to implement caching in fastapi application. pip install fast

import time

# app = FastAPI()
# cache storage
cache_data=[]
last_fetch=0
@app.get("/news_cache")
def get_news_cache():
    global cache_data,last_fetch
    start=time.time()
    if time.time()-last_fetch>60:
        print("Fetching fresh data from website")
        url = "https://indianexpress.com/"
        response = requests.get(url)
        soup=BeautifulSoup(response.text, "html.parser")
        cache_data=[
            item.text for item in soup.find_all("span",class_="titleline")
        ]
        last_fetch=time.time()
    else:
        print("Fetching data from cache")
    end=time.time()
    time_taken=round(end-start,2)
    print(f"Time taken: {time_taken} seconds")
    return{
        "data":cache_data,
        "time_taken":f"{time_taken} seconds"
    }

# CREATE DATABASE blogdb;   to create database in postgresql
# just open terminal and type psql postgres and press enter and then type CREATE DATABASE blogdb; to create database in postgresql
#\l to list all databases
#\c blogdb to connect to blogdb database    
