"""Tests for the Server Inventory API."""

import pytest

class TestCreateServer:
    """Tests for POST /servers endpoint."""
    
    def test_create_server_success(self, client, mock_server_data):
        """Test creating a server successfully."""
        response = client.post("/servers", json=mock_server_data)
        assert response.status_code == 201
        
        data = response.json()
        assert data["hostname"] == mock_server_data["hostname"]
        assert data["ip_address"] == mock_server_data["ip_address"]
        assert data["state"] == mock_server_data["state"]
        assert data["datacenter"] == mock_server_data["datacenter"]
        assert data["cpu_cores"] == mock_server_data["cpu_cores"]
        assert data["ram_gb"] == mock_server_data["ram_gb"]
        assert data["owner"] == mock_server_data["owner"]
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data
    
    def test_create_server_minimal(self, client):
        """Test creating a server with only required fields."""
        server = {
            "hostname": "minimal-server",
            "ip_address": "10.0.0.1",
            "state": "active",
        }
        response = client.post("/servers", json=server)
        assert response.status_code == 201
        
        data = response.json()
        assert data["hostname"] == server["hostname"]
        assert data["datacenter"] is None
        assert data["cpu_cores"] is None
        assert data["ram_gb"] is None
        assert data["owner"] is None
    
    def test_create_server_duplicate_hostname(self, client, mock_server_data):
        """Test that duplicate hostnames are rejected."""
        client.post("/servers", json=mock_server_data)
        
        response = client.post("/servers", json=mock_server_data)
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"]
    
    def test_create_server_invalid_ip(self, client):
        """Test that invalid IP addresses are rejected."""
        server = {
            "hostname": "bad-ip-server",
            "ip_address": "999.999.999.999",
            "state": "active",
            "owner": "test-owner",
        }
        response = client.post("/servers", json=server)
        assert response.status_code == 422
    
    def test_create_server_invalid_ip_format(self, client):
        """Test that malformed IP addresses are rejected."""
        server = {
            "hostname": "bad-ip-server",
            "ip_address": "not-an-ip",
            "state": "active",
        }
        response = client.post("/servers", json=server)
        assert response.status_code == 422
    
    def test_create_server_invalid_state(self, client):
        """Test that invalid states are rejected."""
        server = {
            "hostname": "bad-state-server",
            "ip_address": "192.168.1.1",
            "state": "invalid_state",
        }
        response = client.post("/servers", json=server)
        assert response.status_code == 422
    
    def test_create_server_valid_states(self, client):
        """Test all valid server states."""
        for state in ["active", "offline", "retired"]:
            server = {
                "hostname": f"server-{state}",
                "ip_address": "192.168.1.1",
                "state": state,
            }
            response = client.post("/servers", json=server)
            assert response.status_code == 201
            assert response.json()["state"] == state
    
    def test_create_server_ipv6(self, client):
        """Test creating a server with IPv6 address."""
        server = {
            "hostname": "ipv6-server",
            "ip_address": "2001:0db8:85a3:0000:0000:8a2e:0370:7334",
            "state": "active",
        }
        response = client.post("/servers", json=server)
        assert response.status_code == 201


class TestListServers:
    """Tests for GET /servers endpoint."""
    
    def test_list_servers_empty(self, client):
        """Test listing servers when none exist."""
        response = client.get("/servers")
        assert response.status_code == 200
        assert response.json() == []
    
    def test_list_servers(self, client, created_server):
        """Test listing servers returns created servers."""
        response = client.get("/servers")
        assert response.status_code == 200
        
        servers = response.json()
        assert len(servers) == 1
        assert servers[0]["id"] == created_server["id"]


class TestGetServer:
    """Tests for GET /servers/{id} endpoint."""
    
    def test_get_server(self, client, created_server):
        """Test getting a server by ID."""
        response = client.get(f"/servers/{created_server['id']}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["id"] == created_server["id"]
        assert data["hostname"] == created_server["hostname"]
    
    def test_get_server_not_found(self, client):
        """Test getting a non-existent server."""
        response = client.get("/servers/99999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()


class TestUpdateServer:
    """Tests for PUT /servers/{id} endpoint."""
    
    def test_update_server(self, client, created_server):
        """Test updating multiple fields at once."""
        response = client.put(
            f"/servers/{created_server['id']}",
            json={
                "hostname": "updated-server",
                "state": "retired",
                "ip_address": "10.0.0.100",
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["hostname"] == "updated-server"
        assert data["state"] == "retired"
        assert data["ip_address"] == "10.0.0.100"
    
    def test_update_server_not_found(self, client):
        """Test updating a non-existent server."""
        response = client.put(
            "/servers/99999",
            json={"hostname": "new-hostname"}
        )
        assert response.status_code == 422
    
    def test_update_server_invalid_ip(self, client, created_server):
        """Test that updating with invalid IP is rejected."""
        response = client.put(
            f"/servers/{created_server['id']}",
            json={
                "hostname": "other-server",
                "ip_address": "999.999.999.999",
                "state": "active",
            }
        )
        assert response.status_code == 422
    
    def test_update_server_invalid_state(self, client, created_server):
        """Test that updating with invalid state is rejected."""
        response = client.put(
            f"/servers/{created_server['id']}",
            json={
                "hostname": "other-server",
                "ip_address": "192.168.1.200",
                "state": "invalid-state",
            }
        )
        assert response.status_code == 422


class TestDeleteServer:
    """Tests for DELETE /servers/{id} endpoint."""
    
    def test_delete_server(self, client, created_server):
        """Test deleting a server."""
        response = client.delete(f"/servers/{created_server['id']}")
        assert response.status_code == 204
        
        # Verify server is deleted
        get_response = client.get(f"/servers/{created_server['id']}")
        assert get_response.status_code == 404
    
    def test_delete_server_not_found(self, client):
        """Test deleting a non-existent server."""
        response = client.delete("/servers/99999")
        assert response.status_code == 404


class TestValidation:
    """Tests for input validation."""
    
    def test_empty_hostname(self, client):
        """Test that empty hostname is rejected."""
        server = {
            "hostname": "",
            "ip_address": "192.168.1.1",
            "state": "active",
        }
        response = client.post("/servers", json=server)
        assert response.status_code == 422
    
    def test_hostname_too_long(self, client):
        """Test that hostname exceeding max length is rejected."""
        server = {
            "hostname": "x" * 256,
            "ip_address": "192.168.1.1",
            "state": "active",
        }
        response = client.post("/servers", json=server)
        assert response.status_code == 422
    
    def test_negative_cpu_cores(self, client):
        """Test that negative CPU cores is rejected."""
        server = {
            "hostname": "server-test",
            "ip_address": "192.168.1.1",
            "state": "active",
            "cpu_cores": -1,
        }
        response = client.post("/servers", json=server)
        assert response.status_code == 422
    
    def test_zero_ram(self, client):
        """Test that zero RAM is rejected."""
        server = {
            "hostname": "server-test",
            "ip_address": "192.168.1.1",
            "state": "active",
            "ram_gb": 0,
        }
        response = client.post("/servers", json=server)
        assert response.status_code == 422

