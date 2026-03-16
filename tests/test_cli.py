import pytest
from unittest.mock import patch, Mock
from typer.testing import CliRunner
from app.cli import app

runner = CliRunner()

# --- Tests ---

def test_list_servers_success(mock_server_data):
    """Test listing servers with a successful API response."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = [mock_server_data]

    # Patch 'requests.get' where it is used in app.cli
    with patch("app.cli.requests.get", return_value=mock_response) as mock_get:
        result = runner.invoke(app, ["list"])
        
        assert result.exit_code == 0
        assert "Server Inventory" in result.stdout
        # Check if table row content is present
        assert "test-srv-01" in result.stdout
        assert "active" in result.stdout
        assert "us-east-1" in result.stdout
        assert "8" in result.stdout
        assert "32" in result.stdout
        assert "test-owner" in result.stdout
        mock_get.assert_called_once()

def test_list_servers_api_error():
    """Test handling of API connection errors."""
    with patch("app.cli.requests.get", side_effect=Exception("Connection refused")):
        result = runner.invoke(app, ["list"])
        
        assert result.exit_code == 0
        assert "Error:" in result.stdout
        assert "Connection refused" in result.stdout

def test_create_server_success(mock_server_data):
    """Test creating a server successfully."""
    mock_response = Mock()
    mock_response.status_code = 201
    mock_response.json.return_value = mock_server_data

    with patch("app.cli.requests.post", return_value=mock_response) as mock_post:
        result = runner.invoke(app, ["create", "test-srv-01", "192.168.1.50", "active", 
            "us-east-1", "8", "32", "test-owner"])
        
        assert result.exit_code == 0
        assert "Created:" in result.stdout
        # Check key fields are present in output (dict formatting may vary)
        assert "test-srv-01" in result.stdout
        assert "192.168.1.50" in result.stdout
        
        # Verify payload sent to API
        mock_post.assert_called_once()
        args, kwargs = mock_post.call_args
        assert kwargs['json'] == {
            "hostname": "test-srv-01", 
            "ip_address": "192.168.1.50", 
            "state": "active",
            "datacenter": "us-east-1",
            "cpu_cores": 8,
            "ram_gb": 32,
            "owner": "test-owner"
        }

def test_create_server_failure():
    """Test creation failure (e.g., validation error from API)."""
    mock_response = Mock()
    mock_response.status_code = 400
    mock_response.text = "Hostname already exists"

    with patch("app.cli.requests.post", return_value=mock_response):
        result = runner.invoke(app, ["create", "duplicate", "1.1.1.1", "active", 
            "us-east-1", "8", "32", "test-owner"])
        
        assert result.exit_code == 0
        assert "Failed:" in result.stdout
        assert "Hostname already exists" in result.stdout

def test_get_server_success(mock_server_data):
    """Test getting a single server details."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = mock_server_data

    with patch("app.cli.requests.get", return_value=mock_response):
        result = runner.invoke(app, ["get", "1"])
        
        assert result.exit_code == 0
        assert "'hostname': 'test-srv-01'" in result.stdout

def test_get_server_not_found():
    """Test getting a non-existent server."""
    mock_response = Mock()
    mock_response.status_code = 404
    mock_response.text = "Server not found"

    with patch("app.cli.requests.get", return_value=mock_response):
        result = runner.invoke(app, ["get", "999"])
        
        assert result.exit_code == 0
        assert "Error:" in result.stdout

def test_update_server_success(mock_server_data):
    """Test updating a server."""
    updated_data = mock_server_data.copy()
    updated_data["state"] = "offline"
    
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = updated_data

    with patch("app.cli.requests.put", return_value=mock_response) as mock_put:
        result = runner.invoke(app, ["update", "1", "test-srv-01", "192.168.1.50", "offline", 
            "us-east-1", "8", "32", "test-owner"])
        
        assert result.exit_code == 0
        assert "Updated:" in result.stdout
        assert "'state': 'offline'" in result.stdout
        
        # Verify call URL and payload
        args, kwargs = mock_put.call_args
        assert "servers/1" in args[0]
        assert kwargs['json']['state'] == "offline"

def test_delete_server_success():
    """Test deleting a server."""
    mock_response = Mock()
    mock_response.status_code = 204

    with patch("app.cli.requests.delete", return_value=mock_response) as mock_del:
        result = runner.invoke(app, ["delete", "1"])
        
        assert result.exit_code == 0
        assert "Server 1 deleted." in result.stdout
        
        args, _ = mock_del.call_args
        assert "servers/1" in args[0]