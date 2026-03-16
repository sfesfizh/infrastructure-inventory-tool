import os
from contextlib import asynccontextmanager
from datetime import datetime
from enum import Enum
from typing import List, Optional
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, IPvAnyAddress, Field, ConfigDict, field_serializer
from psycopg_pool import ConnectionPool
from psycopg.rows import dict_row
from psycopg.errors import UniqueViolation

# --- Database Configuration ---
DB_DSN = os.getenv(
    "DB_DSN", 
    "postgresql://user:password@db:5432/inventory"
)

pool = ConnectionPool(DB_DSN, open=False)

# --- Models ---
class ServerState(str, Enum):
    active = "active"
    offline = "offline"
    retired = "retired"

class ServerBase(BaseModel):
    hostname: str = Field(min_length=1, max_length=255)
    ip_address: IPvAnyAddress
    state: ServerState
    datacenter: Optional[str] = Field(None, max_length=100)
    cpu_cores: Optional[int] = Field(None, ge=1)
    ram_gb: Optional[int] = Field(None, ge=1)
    owner: Optional[str] = Field(None, max_length=255)

class ServerCreate(ServerBase):
    pass

class ServerResponse(ServerBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict()
    
    @field_serializer('ip_address')
    def serialize_ip(self, ip: IPvAnyAddress) -> str:
        """Converts IPvAnyAddress to str for JSON serialization"""
        return str(ip)

# --- Lifecycle & Database Setup ---
def prepare_database():
    """Create database tables. Can be called independently for testing."""
    with pool.connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS servers (
                id SERIAL PRIMARY KEY,
                hostname VARCHAR(255) UNIQUE NOT NULL,
                ip_address INET NOT NULL,
                state VARCHAR(50) NOT NULL,
                datacenter VARCHAR(100),
                cpu_cores INTEGER,
                ram_gb INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                owner VARCHAR(255)
            );
        """)

@asynccontextmanager
async def lifespan(app: FastAPI):
    pool.open()
    prepare_database()
    yield
    pool.close()

app = FastAPI(lifespan=lifespan)

# --- Helper for Raw SQL Execution ---
def execute_query(query: str, params: tuple = None, fetch_one=False, fetch_all=False):
    with pool.connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(query, params)
            if fetch_one:
                return cur.fetchone()
            if fetch_all:
                return cur.fetchall()
            return cur.rowcount

# --- Endpoints ---

@app.post("/servers", response_model=ServerResponse, status_code=201)
def create_server(server: ServerCreate):
    sql = """
        INSERT INTO servers (hostname, ip_address, state, datacenter, cpu_cores, ram_gb, owner)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING id, hostname, ip_address, state, datacenter, cpu_cores, ram_gb, created_at, updated_at, owner;
    """
    try:
        result = execute_query(
            sql, (server.hostname, str(server.ip_address), 
            server.state.value, server.datacenter, server.cpu_cores, server.ram_gb, server.owner), 
            fetch_one=True)
        return result
    except UniqueViolation:
        raise HTTPException(status_code=400, detail="Hostname already exists.")

@app.get("/servers", response_model=List[ServerResponse])
def list_servers():
    sql = "SELECT id, hostname, ip_address, state, datacenter, cpu_cores, ram_gb, created_at, updated_at, owner FROM servers;"
    return execute_query(sql, fetch_all=True)

@app.get("/servers/{server_id}", response_model=ServerResponse)
def get_server(server_id: int):
    sql = "SELECT id, hostname, ip_address, state, datacenter, cpu_cores, ram_gb, created_at, updated_at, owner FROM servers WHERE id = %s;"
    result = execute_query(sql, (server_id,), fetch_one=True)
    if not result:
        raise HTTPException(status_code=404, detail="Server not found")
    return result

@app.put("/servers/{server_id}", response_model=ServerResponse)
def update_server(server_id: int, server: ServerCreate):
    sql = """
        UPDATE servers 
        SET hostname = %s, ip_address = %s, state = %s, datacenter = %s, cpu_cores = %s, ram_gb = %s, owner = %s
        WHERE id = %s
        RETURNING id, hostname, ip_address, state, datacenter, cpu_cores, ram_gb, created_at, updated_at, owner;
    """
    try:
        result = execute_query(
            sql, 
            (server.hostname, str(server.ip_address), server.state.value, 
            server.datacenter, server.cpu_cores, server.ram_gb, server.owner, server_id), 
            fetch_one=True
        )
        if not result:
            raise HTTPException(status_code=404, detail="Server not found")
        return result
    except UniqueViolation:
        raise HTTPException(status_code=400, detail="Hostname already exists.")

@app.delete("/servers/{server_id}", status_code=204)
def delete_server(server_id: int):
    sql = "DELETE FROM servers WHERE id = %s;"
    rows_deleted = execute_query(sql, (server_id,))
    if rows_deleted == 0:
        raise HTTPException(status_code=404, detail="Server not found")
    return