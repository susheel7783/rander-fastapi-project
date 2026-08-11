from fastapi import FastAPI  # fastapi = main framework to build APIs, fast + auto docs (swagger/redoc)
from pydantic import BaseModel  # pydantic = used to define data models/schemas and auto-validate request data
# lets use status code for professional api
from fastapi import status  # status = gives readable http status code constants (e.g. status.HTTP_201_CREATED) instead of raw numbers

app = FastAPI()  # create fastapi app instance

todos = []  # in-memory list to store todos

# schema/model for a todo item
class Todo(BaseModel):
    id: int
    title: str
    completed: bool

# create a new todo
@app.post("/todos")
def create_todo(todo: Todo):
    todos.append(todo)
    return {"message": "ToDo added", "data": todo}

# get all todos
@app.get("/todos")
def get_todos():
    return todos

# lets read one id
# get single todo by id
@app.get("/todos/{todo_id}")
def get_todo(todo_id: int):
    for todo in todos:
        if todo.id == todo_id:
            return todo
    return {"error:todo not found"}

# update data
# update todo by id
@app.put("/todos/{todo_id}")
def update_todo(todo_id: int, updated_todo: Todo):
    for index, todo in enumerate(todos):
        if todo.id == todo_id:
            todos[index] = updated_todo
            return {
                "message": "Data Updated",
                "data": updated_todo
            }
    return {"error": "todo not found"}

# delete todo by id
@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int):
    for index, todo in enumerate(todos):
        if todo.id == todo_id:
            todos.pop(index)
            return {
                "message": "todo deleted"
            }
    return {"error": "todo not found"}


# response model - hide sensitive information
# full user model (includes password)
class User(BaseModel):
    name: str
    age: int
    password: str

# safe response model (no password field)
class UserResponse(BaseModel):
    name: str
    age: int

@app.get("/user", response_model=UserResponse)
# it will show only name and age but not password
def get_user():
    return {
        "name": "HARI",
        "age": 26,
        "password": "abc@com"
    }

# real world api PUT/users/101?notify=true     users/101=path parmas, ?notify=true=query params
# request body=
# {
#     "name":"Hari",
#     "age":26
# }

employees = []  # in-memory list to store employees

# schema for employee
class Employee(BaseModel):
    name: str
    age: int

# create new employee
@app.post("/employees")
def create_employee(employee: Employee):
    employees.append(employee)
    return {
        "message": "employee created",
        "data": employee
    }

# update employee by index, notify is optional query param
@app.put("/employees/{employee_id}")
def updated_employee(employee_id: int, employee: Employee, notify: bool = False):
    if employee_id < len(employees):
        employees[employee_id] = employee
        return {
            "message": "Employee updated",
            "notify": notify,
            "data": employee
        }
    return {
        "error": "Employee not found"
    }

# create student with custom 201 status code
@app.post("/create_students", status_code=status.HTTP_201_CREATED)
def create_students():
    return {
        "message": "student created"
    }

# custom response
# example of a custom structured response
@app.get("/students")
def get_students():
    return {
        "status": "Success",
        "message": "student fetched",
        "data": {
            "name": "Hari",
            "age": 25
        }
    }

# error handling use HTTPException
# HTTPException is built in class in fastapi and used for raising custom error
from fastapi import HTTPException  # HTTPException = built-in way to send proper error response (status code + message) to client

# get student by id, raise 404 if not found
@app.get("/students/{student_id}")
def get_student(student_id: int):
    if student_id != 1:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )
    return {
        "id": 1,
        "name": "Hari"
    }


# custom error handling
from fastapi import Request  # Request = gives access to incoming request info (headers, url, body etc), needed in custom exception handlers
from fastapi.responses import JSONResponse  # JSONResponse = used to manually build and return a json response with custom status code/content

# custom exception class for student not found
class StudentNotFoundException(Exception):
    def __init__(self, name: str):
        self.name = name

# custom exception handler, returns json response
@app.exception_handler(StudentNotFoundException)
def student_not_found_handler(request: Request, exc: StudentNotFoundException):
    return JSONResponse(
        status_code=404,
        content={
            "status": "error",
            "message": f"Student {exc.name} not found"
        }
    )


# get student by name, raises custom exception if not found
@app.get("/student/{name}")
def get_student(name: str):
    if name != "Hari":
        raise StudentNotFoundException(name)
    return {
        "name": name
    }

# Dependency injection
from fastapi import Depends  # Depends = used to reuse common logic (auth, db session etc) across multiple routes, avoids repeating code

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
from fastapi import Header  # Header = used to read custom headers sent by client (e.g. token, api-key) from the request
# sending token in headers not in json
# simple token check using header (basic auth demo)
def verify_token(token: str = Header(None)):
    if token != "mysecrettoken":
        raise HTTPException(
            status_code=401,
            detail="Unauthorized"
        )
    return {
        "student": "Authorized"
    }

# protected route, needs valid token header
@app.get("/secure-data")
def secure_data(student=Depends(verify_token)):
    return {
        "message": "Secure data accessed",
        "student": student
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
import time  # time = built-in module, used here to measure how long a request takes to process

# middleware to log request path and time taken
@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    print(f"Path:{request.url.path} | Time:{process_time}")
    return response

# callnext callnext request ko next step tak bhejti hai (middleware work on each request)
# middleware is global and dependency are per rout (dependency run on specific api also)

# database integration
# sqlite is a light weight database and stored data in the form of file
import sqlite3  # sqlite3 = built-in python module to connect and run raw sql queries on a lightweight file-based database

# connect to sqlite db file (creates if not exists)
conn = sqlite3.connect("test.db", check_same_thread=False)
# test.db is file where we stored our database
cursor = conn.cursor()
# cursor will run sql query
# for running. sql query we need cursor

# create a table
# create todos table if it doesn't already exist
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
# simple check route to confirm sqlite connected
@app.get("/")
def home():
    return {
        "message": "Sqlite connected"
    }

#  first api call will happen then sl query will run and then data will stored in db or fetch and then we will get response
# sqlite uses sql query to handle databases and use for small application
# sqlalchemy handle database using python (sql query not needed) sqlalchemy use for big app

from sqlalchemy import create_engine  # create_engine = sets up the connection to the database (sqlite/postgres/mysql etc)
from sqlalchemy.orm import sessionmaker, declarative_base, Session
# sessionmaker = creates db sessions to talk to the database
# declarative_base = base class that our table models (like TODONEW) must inherit from
# Session = type hint for a db session, used with Depends(get_db)
from sqlalchemy import String, Column, Integer  # String/Column/Integer = used to define table columns and their data types
from fastapi import FastAPI, Depends

DATABASE_URL = "sqlite:///./test_sqlalchemy_db.db"  # db connection string

# create sqlalchemy engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

sessionLocal = sessionmaker(bind=engine)  # session factory
Base = declarative_base()  # base class for models


# creating model
# todo table model for sqlalchemy
class TODONEW(Base):
    __tablename__ = "todonew"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    completed = Column(String)

# creating table in database
Base.metadata.create_all(bind=engine)

# dependency to get db session, closes after use
def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()

# through the get_db we can access db in each api
# test route to check db connection
@app.get("/test")
def test_home(db: Session = Depends(get_db)):
    return {
        "message": "DB Connected "
    }

# CRUD in sqlalchemy
# create todo in sqlalchemy db
@app.post("/todos_sqlalchemy")
def create_todo(title: str, db: Session = Depends(get_db)):
    todo = TODONEW(title=title, completed="False")
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return {
        "message": "Todo created",
        "data": todo
    }

# read all data
# get all todos from db
@app.get("/todos_sqlalchemy")
def get_todos(db: Session = Depends(get_db)):
    todos = db.query(TODONEW).all()    # read all the data
    return {
        "Total": len(todos),
        "data": todos
    }

# fetch based on id
# get single todo by id from db
@app.get("/todos_sqlalchemy/{todo_id}")
def get_todo(todo_id=int, db: Session = Depends(get_db)):
    todo = db.query(TODONEW).filter(TODONEW.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo

# update
# update todo title in db by id
@app.put("/todos_sqlalchemy/{todo_id}")
def update_todo(todo_id: int, title: str, db: Session = Depends(get_db)):
    todo = db.query(TODONEW).filter(TODONEW.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    todo.title = title
    db.commit()
    db.refresh(todo)
    return {
        "message": "updated Todo",
        "data": todo
    }

# delete todo from db by id
@app.delete("/todos_sqlalchemy/{todo_id}")
def delete_todo(todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(TODONEW).filter(TODONEW.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="todo not found")
    db.delete(todo)
    db.commit()
    return {
        "message": "Todo deleted"
    }

# ----------------------
# async can handle multiple request at a time ,async is concurrent

# # synchronus program
import time
# def task():
#     time.sleep(3)
#     return "done"

# # asynchronous program
import asyncio  # asyncio = built-in module needed to write async code (await asyncio.sleep etc), lets server handle other requests while waiting
# async def task():
#     await asyncio.sleep(3)
#     return "done"

# -------------------------------
# demo async route, waits 3 sec without blocking other requests
@app.get("/task")
async def task():
    await asyncio.sleep(3)
    return {
        "message": "async api"
    }

# authentication
# JWT -json web token
# first we have to install JWT library pip install python-jose
from fastapi import FastAPI, Header, HTTPException, Depends
from jose import jwt, JWTError
# jose -javascript object signature encription
# jwt = used to create(encode) and verify(decode) json web tokens for authentication
# JWTError = exception raised when token is invalid/expired/tampered, important to catch it and reject bad tokens
from datetime import datetime, timedelta, timezone  # datetime/timedelta/timezone = used to set token expiry time (exp claim), important for token security

SECRET_KEY = "mysecret"  # key used to sign jwt tokens
ALGORITHM = "HS256"  # signing algorithm

# creating token
# generate jwt token with 30 min expiry
def create_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=30)
    # upload in payload
    to_encode.update({
        "exp": expire
    })
    # now generate token
    token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return token

# Login API (token generte through login api)
# basic login, checks hardcoded username/password and returns token
@app.post("/login")
def login(username: str, password: str):
    if username != "admin" or password != "1234":
        raise HTTPException(
            status_code=401,
            detail="Invalid username and password"
        )
    token = create_token({
        "sub": username
    })
    return {
        "access_token": token
    }

# token verification
# decode and validate token from header
def verify_token(token: str = Header(None)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except:
        raise HTTPException(
            status_code=401,
            detail="invlaid  or expired token"
        )

# protected route
# route accessible only with valid jwt token
@app.get("/secure")
def secure_data(user=Depends(verify_token)):
    return {
        "message": "Secure data accessesd",
        "user": user
    }

# oauth2 is more secure than jwt
# we have to install python-jose,passlib[bcrypt],python-multipart
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
# OAuth2PasswordBearer = tells fastapi how/where to expect the token (Authorization: Bearer <token> header), also powers the "Authorize" button in swagger docs
# OAuth2PasswordRequestForm = standard login form (username + password) required by oauth2 spec
from passlib.context import CryptContext  # CryptContext = used to securely hash and verify passwords (bcrypt), never store plain passwords

SECRET_KEY2 = "mysecret"  # key for oauth2 jwt signing
ALGORITHM2 = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# password haashing set
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")  # bcrypt hashing setup

# Oauth setup
oauth2_schema = OAuth2PasswordBearer(tokenUrl="login_oauth")  # tells fastapi where to get token from

# dummy userdb
# fake user db with hashed password
fake_user_db = {
    "admin": {
        "username": "admin",
        "hashed_password": pwd_context.hash("1234")
    }
}

# hash password
# hash a plain password
def hash_password(password: str):
    return pwd_context.hash(password)

# verify password
# check plain password against hashed one
def verify_password(plane_password, hashed_password):
    return pwd_context.verify(plane_password, hashed_password)

# generate jwt token for oauth2 flow (30 min expiry)
def create_token_oauth(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=30)
    # upload in payload
    to_encode.update({
        "exp": expire
    })
    # now generate token
    token = jwt.encode(to_encode, SECRET_KEY2, algorithm2=ALGORITHM)
    return token

# login api(OAuth2 form)
# oauth2 login using form data, returns bearer token
@app.post("/login_oauth")
def login_oauth(form_data: OAuth2PasswordRequestForm = Depends()):
    user = fake_user_db.get(form_data.username)
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=400,
            detail="Invalid username or password"
        )
    access_token = create_token({"sub": form_data.username})

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

# Token Varify
# decode oauth2 token and extract username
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

# Protected Route
# route protected by oauth2 token
@app.get("/protected")
def protected_route(username: str = Depends(verify_token_oauth)):
    return {
        "message": "Hello you have access to this protected route!",
        "user": username
    }


# -------- file upload and download -----------
from fastapi import FastAPI, UploadFile, File, HTTPException
# UploadFile = represents the uploaded file object (filename, content, type), memory efficient for large files
# File = used to tell fastapi that this parameter should be read from a multipart form file upload
from fastapi.staticfiles import StaticFiles  # StaticFiles = used to serve files (like images/pdfs) directly via a url path
import os  # os = built-in module, used here to check/create folders and build file paths
import shutil  # shutil = built-in module, used to copy uploaded file data into a file on disk

# app = FastAPI()

# Step-1: Ensure uploads folder exist
UPLOAD_DIR = "uploads"  # folder to store uploaded files
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

# STEP-2:Static file set-up
# URL: HTTP://127.0.0.1:8080/FILES/<FILEnAME>
# serve uploaded files as static files
app.mount("/files", StaticFiles(directory=UPLOAD_DIR), name="files")

# Step-3:Upload file api
# upload a file and save it to uploads folder
@app.post("/upload")
def upload_file(file: UploadFile = File(...)):
    filename = file.filename
    file_path = os.path.join(UPLOAD_DIR, filename)

    if not filename:
        raise HTTPException(status_code=400, detail="File not selected")

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

        return {
            "message": "File Uploaded successfully",
            "fileName": filename,
            "file_url": f"http://127.0.0.1:8000/files/{filename}"
        }

# Step-4:Get File URL API
# check if file exists and return its url
@app.get("/files/{filename}")
def get_file(filename: str):
    file_path = os.path.join(UPLOAD_DIR, filename)

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")

    return {
        "file_url": f"http://127.0.0.1:8000/files/{filename}"
    }

# simple check route for file upload feature
@app.get("/home_file")
def home_file():
    return {
        "message": "File Uploaded api Running"
    }

# CORS connect frontend and backend lets fronted is running on 3000 port and backend is running on 8000 port so we have to use CORS both have different origin then browser will block the request until we allow the request from backend to frontend using CORS
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware  # CORSMiddleware = allows frontend (different origin/port) to call this backend, important or browser blocks the request

# app = FastAPI()

# Allowed Origins(Front-end URl)
origins = [
    "http://localhost:5173"
]

# enable cors for allowed frontend origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # allowed FE
    allow_credentials=True,
    allow_methods=["*"],  # GET,PUT,POST,DELETE
    allow_headers=["*"]
)

# check route to confirm cors is enabled
@app.get("/cors")
def home_cors():
    return {
        "message": "CORS ENABLE API"
    }

# env variables
# env variables are used to store sensitive information like database credentials, api keys, secret keys etc
# we can use python-dotenv library to load env variables from .env file
# pip install python-dotenv

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
# import os
# from dotenv import load_dotenv  # python-dotenv = would load variables from a .env file into environment (kept sensitive values out of code)
from config import settings  # config.settings = centralised place to read env/config values (like allowed origins) instead of hardcoding them

# app = FastAPI()

# load_dotenv()

# Allowed Origins(Front-end URl)
origins = settings.origins  # get allowed origins from settings/env
# SECRET_KEY= os.getenv("SECRET_KEY")
# DB_URL = os.getenv("DB_URL")

# enable cors using origins from env config
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # allowed FE
    allow_credentials=True,
    allow_methods=["*"],  # GET,PUT,POST,DELETE
    allow_headers=["*"]
)

# check route to confirm env-based cors setup
@app.get("/env")
def home_env():
    return {
        "message": "CORS ENABLE API"
    }

# pytest is a testing framework for python and we can use it to write unit tests for our fastapi application
from fastapi import FastAPI
# install httpx or pytest library for testing pip install httpx
# pytest = testing framework to write and run automated tests for the app
# httpx = http client library pytest/fastapi's TestClient uses internally to send fake requests during tests

# app = FastAPI()

# simple route used for testing
@app.get("/pytest2")
def home_test():
    return {
        "message": "Hello Hari"
    }

# simple add route for testing query params
@app.get("/add")
def add(a: int, b: int):
    return {
        "result": a + b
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
import requests  # requests = used to send http requests and download the raw html of a webpage
from bs4 import BeautifulSoup  # BeautifulSoup = used to parse html and easily find/extract specific tags/data from it

# app = FastAPI()

# fetch top 2 news headlines from a website
@app.get("/news")
def get_news():
    url = "https://indianexpress.com/"

    response = requests.get(url)

    soup = BeautifulSoup(response.text, "html.parser")

    title = []

    for item in soup.find_all("a", class_="topblockNews__sidebarLink"):
        title.append(item.text)

    return {
        "news": title[:2]
    }

# pagination is the process of dividing a large set of data into smaller chunks or pages. It is used to improve the performance and user experience of web applications by loading only a subset of data at a time.

# fetch news with pagination (page & limit query params)
@app.get("/news_pagination")
def get_news2(page: int = 1, limit: int = 5):
    url = "https://indianexpress.com/"

    response = requests.get(url)

    soup = BeautifulSoup(response.text, "html.parser")

    title = []

    for item in soup.find_all("a", class_="topblockNews__sidebarLink"):
        title.append(item.text)

    # pagination logic
    start = (page - 1) * limit
    end = start + limit
    return {
        "page": page,
        "limit": limit,
        "total": len(title),
        "data": title[start:end]
    }

# caching in fastapi is the process of storing frequently accessed data in memory or disk to improve the performance and reduce the response time of web applications. It is used to avoid repeated computation or database queries for the same data.
# we can use fastapi-cache library to implement caching in fastapi application. pip install fast
# fastapi-cache = optional library for ready-made caching decorators (not used directly here, caching is done manually below with time)

import time  # time = used again here to track when data was last fetched, to decide whether to use cache or fetch fresh

# app = FastAPI()
# cache storage
cache_data = []  # holds cached news data
last_fetch = 0  # timestamp of last fetch

# fetch news with simple time-based caching (refresh every 60 sec)
@app.get("/news_cache")
def get_news_cache():
    global cache_data, last_fetch
    start = time.time()
    if time.time() - last_fetch > 60:
        print("Fetching fresh data from website")
        url = "https://indianexpress.com/"
        response = requests.get(url)
        soup = BeautifulSoup(response.text, "html.parser")
        cache_data = [
            item.text for item in soup.find_all("span", class_="titleline")
        ]
        last_fetch = time.time()
    else:
        print("Fetching data from cache")
    end = time.time()
    time_taken = round(end - start, 2)
    print(f"Time taken: {time_taken} seconds")
    return {
        "data": cache_data,
        "time_taken": f"{time_taken} seconds"
    }

# CREATE DATABASE blogdb;   to create database in postgresql
# just open terminal and type psql postgres and press enter and then type CREATE DATABASE blogdb; to create database in postgresql
# \l to list all databases
# \c blogdb to connect to blogdb database
