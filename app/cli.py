import typer
import requests
import json
from rich.console import Console
from rich.table import Table

app = typer.Typer()
console = Console(width=200)
API_URL = "http://localhost:8000/servers"

@app.command()
def list():
    """List all servers."""
    try:
        response = requests.get(API_URL)
        response.raise_for_status()
        servers = response.json()
        
        table = Table(title="Server Inventory")
        table.add_column("ID", style="cyan", no_wrap=True)
        table.add_column("Hostname", style="magenta", no_wrap=True)
        table.add_column("IP Address", style="green", no_wrap=True)
        table.add_column("State", style="yellow", no_wrap=True)
        table.add_column("Datacenter", style="blue", no_wrap=True)
        table.add_column("CPU Cores", style="purple", no_wrap=True)
        table.add_column("RAM GB", style="red", no_wrap=True)
        table.add_column("Owner", style="green", no_wrap=True)

        for s in servers:
            table.add_row(
                str(s['id']), s['hostname'], s['ip_address'], 
                s['state'], s['datacenter'] or '', 
                str(s['cpu_cores']) if s['cpu_cores'] else '', 
                str(s['ram_gb']) if s['ram_gb'] else '',
                str(s['owner']) if s ['owner'] else ''
            )
        
        console.print(table)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")

@app.command()
def create(hostname: str, ip: str, state: str, datacenter: str, cpu_cores: int, ram_gb: int, owner: str):
    """Create a new server. State must be: active, offline, retired"""
    payload = {"hostname": hostname, "ip_address": ip, "state": state, "datacenter": datacenter, 
        "cpu_cores": cpu_cores, "ram_gb": ram_gb, "owner": owner}
    response = requests.post(API_URL, json=payload)
    if response.status_code == 201:
        console.print(f"[bold green]Created:[/bold green] {response.json()}")
    else:
        console.print(f"[bold red]Failed:[/bold red] {response.text}")

@app.command()
def get(id: int):
    """Get server details by ID."""
    response = requests.get(f"{API_URL}/{id}")
    if response.status_code == 200:
        console.print(response.json())
    else:
        console.print(f"[bold red]Error:[/bold red] {response.text}")

@app.command()
def update(id: int, hostname: str, ip: str, state: str, datacenter: str, cpu_cores: int, ram_gb: int, owner: str):
    """Update a server."""
    payload = {"hostname": hostname, "ip_address": ip, "state": state, "datacenter": datacenter, 
        "cpu_cores": cpu_cores, "ram_gb": ram_gb, "owner": owner}
    response = requests.put(f"{API_URL}/{id}", json=payload)
    if response.status_code == 200:
        console.print(f"[bold green]Updated:[/bold green] {response.json()}")
    else:
        console.print(f"[bold red]Failed:[/bold red] {response.text}")

@app.command()
def delete(id: int):
    """Delete a server."""
    response = requests.delete(f"{API_URL}/{id}")
    if response.status_code == 204:
        console.print(f"[bold green]Server {id} deleted.[/bold green]")
    else:
        console.print(f"[bold red]Failed:[/bold red] {response.text}")

if __name__ == "__main__":
    app()