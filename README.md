# Server Inventory Manager

A CRUD application to manage server inventory.

## Specs

### API
API documentation available at [http://&lt;hostname&gt;:8000/docs](http://<hostname>:8000/docs)
- **POST /servers**: Create
- **GET /servers**: List all
- **GET /servers/{id}**: Details
- **PUT /servers/{id}**: Update
- **DELETE /servers/{id}**: Remove

### CLI
- `list`: Show table of servers
- `create [hostname] [ip] [state] [datacenter](optional) [cpu](optional) [ram_gb](optional)`: Add server
- `update [id] [hostname] [ip] [state] [datacenter](optional) [cpu](optional) [ram_gb](optional)`: Edit server
- `delete [id]`: Remove server

## How to Run

### Option 1: Run Tests Then Deploy API (Interactive)

Run tests on the `inventory_test` database, and if successful, automatically build and start the API:

```bash
./run-tests-and-deploy.sh
```

This script will:
1. Start the database service
2. Run tests against `inventory_test` database
3. Remove the test container on success
4. Build and start the API service

### Option 2: Run Tests Only

```bash
docker-compose up -d db --wait
docker-compose run --rm test
```

### Option 3: Start Full Stack Directly (Without test container cleanup)

```bash
docker-compose up --build
```


## Using the CLI

First, install the dependencies:

```bash
python -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

Then, you can use the CLI to manage servers:

```bash
python -m app.cli list
python -m app.cli create web-01 10.0.0.5 active
```

## Future Improvements

- Add extra columns
- Add IP address unique check
- Add ability to update one field independently
- Deploy separate binary for CLI


