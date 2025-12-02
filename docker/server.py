from typing import Any
import sys
import hashlib
import re
import json
import asyncio
import aiopg
import aiohttp
import httpx
from dataclasses import dataclass, field
from random import randint
import os

import uvicorn
import jwt
from pydantic import BaseModel
from fastapi import FastAPI, Response, status, Request
from fastapi.encoders import jsonable_encoder
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI()


class Username(BaseModel):
    username: str

class UserData(BaseModel):
    username: str
    data: str


PG_HOST = os.environ["POSTGRES_SERVICE_SERVICE_HOST"]
PG_PORT = os.environ["POSTGRES_SERVICE_SERVICE_PORT"]
PG_DATABASE = "test_db"

PG_PASSWORD = os.environ["POSTGRES_PASSWORD"]
PG_ROOT_PASSWORD = os.environ["ROOT_PASSWORD"]

def get_dsn(user: str = "root") -> str:
    if user == "root":
        password = PG_ROOT_PASSWORD
        db = PG_DATABASE
    elif user == "postgres":
        password = PG_PASSWORD
        db = "postgres"
    else:
        password = ""
        db = ""
    dsn = f"dbname={db} user={user} password={password} host={PG_HOST} port={PG_PORT}"
    return dsn

async def query(query: str, user: str = "root", max_attempts: int = 10):
    attempt = 1
    while attempt < max_attempts:
        try:
            async with aiopg.connect(get_dsn(user)) as con:
                async with con.cursor() as cursor:
                    await cursor.execute(query)
                    result = []
                    async for row in cursor:
                        result.append(row)
                    return result
        except Exception as e:
            print(f"execute_sql exception={e}")
        attempt += 1
        await asyncio.sleep(1)
    raise Exception("unable to connect postgres")

async def execute_sql(query: str, user: str = "root", max_attempts: int = 10):
    attempt = 1
    while attempt < max_attempts:
        try:
            async with asyncio.timeout(5):
                async with aiopg.connect(get_dsn(user)) as con:
                    async with con.cursor() as cursor:
                        result = await cursor.execute(query)
                        return result
        except Exception as e:
            print(f"execute_sql exception={e}")
        attempt += 1
        await asyncio.sleep(1)
    raise Exception("unable to connect postgres")


@app.get("/health")
async def healthcheck():
    return {"message": "ok"}


@app.get("/init")
async def init():
    result = await asyncio.gather(
        query(f"""
        select count(*)
        from pg_user
        where usename = 'root'
        """, user="postgres"),
    )
    first_row = result[0][0]
    if first_row[0] == 0:
        result = await asyncio.gather(
            execute_sql(f"""
            create user root with password '{PG_ROOT_PASSWORD}'
            """, user="postgres"),
        )

    result = await asyncio.gather(
        query(f"""
        select count(*)
        from pg_database
        where datname = '{PG_DATABASE}'
        """, user="postgres"),
    )
    first_row = result[0][0]
    if first_row[0] == 0:
        result = await asyncio.gather(
            execute_sql(f"""
            create database {PG_DATABASE} owner root
            """, user="postgres"),
        )

    # proc = await asyncio.create_subprocess_exec(
    #     "psql",
    #     "postgresql://root:$ROOT_PASSWORD@$POSTGRES_SERVICE_SERVICE_HOST:$POSTGRES_SERVICE_SERVICE_PORT/test_db -U root -a -f init_root.sql",
    #     stdout=asyncio.subprocess.PIPE,
    #     stderr=asyncio.subprocess.PIPE)
    # stdout, stderr = await proc.communicate()
    # if not result:
    #     return {"error": {result}}

    result = await asyncio.gather(
        execute_sql(f"""
        drop schema if exists test_schema cascade;

        create schema if not exists test_schema;
        
        drop table if exists test_schema.users;
        
        create table test_schema.users (
            user_id bigserial primary key
            ,username text
            ,data text
        );
        """, user="root"),
    )

    return {"message": "initialized"}


@app.get("/get_user")
async def get_user(u: Username):
    data = jsonable_encoder(u)
    username_ = data["username"]
    result = await asyncio.gather(
        query(f"""
        select data
        from test_schema.users
        where username = '{username_}'
        limit 1
        """),
    )
    if not result:
        return {"error": username_}
    if len(result[0]) == 0:
        return {"message": f"user '{username_}' not found"}
    first_row = result[0][0]
    return {"data": first_row[0]}

@app.post("/add_user")
async def add_user(u: UserData):
    data = jsonable_encoder(u)
    username_ = data["username"]
    data_ = data["data"]
    result = await asyncio.gather(
        query(f"""
        insert into test_schema.users (username, data)
        values ('{username_}', '{data_}')
        returning user_id;
        """),
    )
    if not result:
        return {"error": username_}
    first_row = result[0][0]
    return {"user_id": first_row[0]}

@app.put("/update_user")
async def update_user(u: UserData):
    data = jsonable_encoder(u)
    username_ = data["username"]
    data_ = data["data"]
    result = await asyncio.gather(
        query(f"""
        update test_schema.users 
        set data = '{data_}'
        where username = '{username_}'
        returning user_id
        ;
        """),
    )
    if not result:
        return {"error": username_}
    first_row = result[0][0]
    return {"user_id": first_row[0]}

@app.delete("/delete_user")
async def delete_user(u: Username):
    data = jsonable_encoder(u)
    username_ = data["username"]
    result = await asyncio.gather(
        query(f"""
        delete from test_schema.users 
        where username = '{username_}'
        returning user_id
        ;
        """),
    )
    if not result:
        return {"error": username_}
    first_row = result[0][0]
    return {"user_id": first_row[0]}


def receive_signal(signalNumber, frame):
    print("Received:", signalNumber)
    sys.exit()

@app.on_event("startup")
async def startup_event():
    import signal
    signal.signal(signal.SIGINT, receive_signal)


if __name__ == "__main__":
    uvicorn.run(app, port=8223, host="0.0.0.0")
