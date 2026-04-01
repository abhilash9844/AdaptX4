"""
AI Optimizer Module
"""


class AIOptimizer:
    """AI-powered infrastructure optimizer."""
    
    def __init__(self):
        self.analysis_count = 0
    
    def analyze(self, servers, workload, cpu, energy, temperature, efficiency):
        """Analyze system and generate suggestions."""
        self.analysis_count += 1
        suggestions = []
        
        # Temperature checks
        if temperature > 48:
            suggestions.append({
                'message': f"🔥 CRITICAL: Temperature at {temperature:.1f}°C! Immediate cooling required!",
                'priority': 'CRITICAL',
                'is_automated': False
            })
        elif temperature > 42:
            suggestions.append({
                'message': f"⚠️ Temperature elevated at {temperature:.1f}°C - Add cooling",
                'priority': 'HIGH',
                'is_automated': False
            })
        
        # CPU checks
        if cpu > 85:
            if servers < 4:
                suggestions.append({
                    'message': f"🔴 High CPU ({cpu:.1f}%) - Consider adding server capacity",
                    'priority': 'HIGH',
                    'is_automated': False
                })
        
        # Workload checks
        if workload > 80:
            suggestions.append({
                'message': f"📈 High workload ({workload:.1f}%) - Scale up infrastructure",
                'priority': 'HIGH',
                'is_automated': False
            })
        elif workload < 35 and servers > 2:
            suggestions.append({
                'message': f"📉 Low workload ({workload:.1f}%) - Server shutdown recommended",
                'priority': 'MEDIUM',
                'is_automated': True
            })
        
        # Efficiency checks
        if efficiency < 45:
            suggestions.append({
                'message': f"📊 Low efficiency ({efficiency:.1f}%) - Review resource allocation",
                'priority': 'MEDIUM',
                'is_automated': False
            })
        
        # Energy checks
        if energy > 120:
            suggestions.append({
                'message': f"⚡ High energy ({energy:.1f}W) - Review power optimization",
                'priority': 'MEDIUM',
                'is_automated': False
            })
        
        # If no issues
        if not suggestions:
            suggestions.append({
                'message': "✅ System operating within optimal parameters",
                'priority': 'INFO',
                'is_automated': False
            })
        
        return suggestions
    
    def get_system_status(self, temperature, cpu, efficiency):
        """Get overall system status."""
        if temperature > 48:
            return ("CRITICAL", "red")
        if temperature > 42 or cpu > 90:
            return ("WARNING", "orange")
        if efficiency < 45:
            return ("SUBOPTIMAL", "yellow")
        if efficiency > 65:
            return ("OPTIMAL", "green")
        return ("NORMAL", "blue")
    
    def format_suggestions_for_display(self, suggestions):
        """Format suggestions for display."""
        formatted = []
        for s in suggestions:
            auto_tag = " [AUTO]" if s.get('is_automated') else ""
            formatted.append(f"{s['message']}{auto_tag}")
        return formatted