"""
Server Manager Module
"""


class ServerManager:
    """Manages phone servers acting as compute nodes."""
    
    def __init__(self):
        self.servers = {
            1: {'id': 1, 'name': 'Phone 1', 'state': 'ON'},
            2: {'id': 2, 'name': 'Phone 2', 'state': 'ON'},
            3: {'id': 3, 'name': 'Phone 3', 'state': 'ON'},
            4: {'id': 4, 'name': 'Phone 4', 'state': 'ON'},
        }
        self.last_action = "System initialized"
        self.action_history = []
    
    def get_active_count(self):
        """Get count of active servers."""
        return sum(1 for s in self.servers.values() if s['state'] == 'ON')
    
    def get_server_states(self):
        """Get all server states."""
        return {s['name']: s['state'] for s in self.servers.values()}
    
    def toggle_server(self, server_id):
        """Toggle server state."""
        if server_id not in self.servers:
            return False
        
        server = self.servers[server_id]
        
        if server['state'] == 'ON':
            if self.get_active_count() <= 2:
                return False
            server['state'] = 'OFF'
            self.last_action = f"Turned OFF {server['name']}"
        else:
            server['state'] = 'ON'
            self.last_action = f"Turned ON {server['name']}"
        
        return True
    
    def shutdown_server(self, server_id, reason=""):
        """Shutdown a server."""
        if server_id not in self.servers:
            return False
        
        server = self.servers[server_id]
        
        if server['state'] != 'ON':
            return False
        
        if self.get_active_count() <= 2:
            return False
        
        server['state'] = 'OFF'
        self.last_action = f"AI shut down {server['name']}"
        if reason:
            self.last_action += f" - {reason}"
        
        return True
    
    def start_server(self, server_id):
        """Start a server."""
        if server_id not in self.servers:
            return False
        
        server = self.servers[server_id]
        
        if server['state'] == 'ON':
            return False
        
        server['state'] = 'ON'
        self.last_action = f"Started {server['name']}"
        return True
    
    def decide_shutdown(self, workload, current_efficiency, predicted_efficiency_after_shutdown):
        """AI decision for shutdown."""
        active_count = self.get_active_count()
        
        if active_count <= 2:
            return (False, None, "Minimum servers reached")
        
        if workload >= 35:
            return (False, None, "Workload too high")
        
        efficiency_gain = predicted_efficiency_after_shutdown - current_efficiency
        
        if efficiency_gain < 0.5:
            return (False, None, "No efficiency improvement")
        
        # Find server to shutdown (highest ID)
        for sid in [4, 3, 2, 1]:
            if self.servers[sid]['state'] == 'ON':
                reason = f"Low workload ({workload:.1f}%), efficiency gain: +{efficiency_gain:.1f}%"
                return (True, sid, reason)
        
        return (False, None, "No server available")
    
    def decide_startup(self, workload, cpu, temperature):
        """AI decision for startup."""
        active_count = self.get_active_count()
        
        if active_count >= 4:
            return (False, None, "All servers active")
        
        should_start = False
        reason = ""
        
        if workload > 70:
            should_start = True
            reason = f"High workload ({workload:.1f}%)"
        elif cpu > 85:
            should_start = True
            reason = f"High CPU ({cpu:.1f}%)"
        elif temperature > 40:
            should_start = True
            reason = f"High temperature ({temperature:.1f}°C)"
        
        if not should_start:
            return (False, None, "No need for additional servers")
        
        # Find server to start (lowest ID)
        for sid in [1, 2, 3, 4]:
            if self.servers[sid]['state'] == 'OFF':
                return (True, sid, reason)
        
        return (False, None, "No server available")