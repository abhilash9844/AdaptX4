"""
AI Infrastructure Efficiency Optimizer Dashboard
"""

import streamlit as st
import numpy as np
import pandas as pd
import joblib
import time
import os
from collections import deque

# Page config
st.set_page_config(
    page_title="AI Infrastructure Optimizer",
    page_icon="🖥️",
    layout="wide"
)

# ============================================================================
# IMPORT UTILITIES
# ============================================================================

# Import from utils folder
try:
    from utils.simulation import InfrastructureSimulator
    from utils.server_manager import ServerManager
    from utils.optimizer import AIOptimizer
    from utils.alarm import TemperatureAlarm, create_test_alarm_file
except ImportError as e:
    st.error(f"Import error: {e}")
    st.error("Make sure all files exist in the utils/ folder")
    st.stop()


# ============================================================================
# LOAD MODEL
# ============================================================================

@st.cache_resource
def load_model():
    """Load trained model."""
    path = "models/efficiency_model.pkl"
    if os.path.exists(path):
        return joblib.load(path)
    return None


@st.cache_resource
def load_scaler():
    """Load scaler."""
    path = "models/scaler.pkl"
    if os.path.exists(path):
        return joblib.load(path)
    return None


# ============================================================================
# SESSION STATE
# ============================================================================

def init_session_state():
    """Initialize session state."""
    if 'simulator' not in st.session_state:
        st.session_state.simulator = InfrastructureSimulator()
    
    if 'server_manager' not in st.session_state:
        st.session_state.server_manager = ServerManager()
    
    if 'optimizer' not in st.session_state:
        st.session_state.optimizer = AIOptimizer()
    
    if 'alarm' not in st.session_state:
        create_test_alarm_file()
        st.session_state.alarm = TemperatureAlarm()
    
    if 'model' not in st.session_state:
        st.session_state.model = load_model()
    
    if 'scaler' not in st.session_state:
        st.session_state.scaler = load_scaler()
    
    if 'history' not in st.session_state:
        st.session_state.history = {
            'workload': deque(maxlen=50),
            'energy': deque(maxlen=50),
            'temperature': deque(maxlen=50),
            'efficiency': deque(maxlen=50),
            'cpu': deque(maxlen=50),
        }
    
    if 'current_state' not in st.session_state:
        st.session_state.current_state = st.session_state.simulator.get_state()
    
    if 'last_efficiency' not in st.session_state:
        st.session_state.last_efficiency = 50.0
    
    if 'last_ai_action' not in st.session_state:
        st.session_state.last_ai_action = "System initialized"
    
    if 'is_running' not in st.session_state:
        st.session_state.is_running = True
    
    if 'step_count' not in st.session_state:
        st.session_state.step_count = 0


# ============================================================================
# PREDICTION
# ============================================================================

def predict_efficiency(servers, workload, cpu, energy, temperature):
    """Predict efficiency using model."""
    model = st.session_state.model
    scaler = st.session_state.scaler
    
    if model is None or scaler is None:
        # Fallback calculation
        eff = (workload / (servers * 100)) * 80 + np.random.normal(0, 2)
        return max(20.0, min(92.0, eff))
    
    X = np.array([[servers, workload, cpu, energy, temperature]])
    X_scaled = scaler.transform(X)
    pred = model.predict(X_scaled)[0]
    return max(20.0, min(92.0, pred))


def predict_after_shutdown(state):
    """Predict efficiency after shutdown."""
    new_servers = max(2, state['servers'] - 1)
    return predict_efficiency(
        new_servers,
        state['workload'],
        state['cpu'],
        state['energy'] * 0.75,
        state['temperature']
    )


# ============================================================================
# UPDATE SIMULATION
# ============================================================================

def update_simulation():
    """Update simulation state."""
    if not st.session_state.is_running:
        return
    
    simulator = st.session_state.simulator
    server_manager = st.session_state.server_manager
    alarm = st.session_state.alarm
    
    # Sync servers
    simulator.set_servers(server_manager.get_active_count())
    
    # Update
    state = simulator.update()
    st.session_state.current_state = state
    
    # Predict efficiency
    efficiency = predict_efficiency(
        state['servers'],
        state['workload'],
        state['cpu'],
        state['energy'],
        state['temperature']
    )
    st.session_state.last_efficiency = efficiency
    
    # Update history
    history = st.session_state.history
    history['workload'].append(state['workload'])
    history['cpu'].append(state['cpu'])
    history['energy'].append(state['energy'])
    history['temperature'].append(state['temperature'])
    history['efficiency'].append(efficiency)
    
    # Check alarm
    alarm.check_temperature(state['temperature'])
    
    # AI shutdown decision
    pred_after = predict_after_shutdown(state)
    should_shutdown, server_id, reason = server_manager.decide_shutdown(
        state['workload'], efficiency, pred_after
    )
    
    if should_shutdown and server_id:
        if server_manager.shutdown_server(server_id, reason):
            simulator.set_servers(server_manager.get_active_count())
            st.session_state.last_ai_action = f"AI shut down Phone {server_id} to improve efficiency"
    
    # AI startup decision
    should_start, start_id, start_reason = server_manager.decide_startup(
        state['workload'], state['cpu'], state['temperature']
    )
    
    if should_start and start_id:
        if server_manager.start_server(start_id):
            simulator.set_servers(server_manager.get_active_count())
            st.session_state.last_ai_action = f"AI started Phone {start_id} - {start_reason}"
    
    st.session_state.step_count += 1


# ============================================================================
# MAIN UI
# ============================================================================

def main():
    """Main application."""
    init_session_state()
    
    # Check for model
    if st.session_state.model is None:
        st.warning("⚠️ Model not found. Run these commands first:")
        st.code("python generate_dataset.py\npython train_model.py")
    
    # Sidebar
    with st.sidebar:
        st.markdown("## ⚙️ Controls")
        
        if st.button("⏸️ Pause" if st.session_state.is_running else "▶️ Resume"):
            st.session_state.is_running = not st.session_state.is_running
        
        if st.button("🔄 Reset"):
            st.session_state.simulator = InfrastructureSimulator()
            st.session_state.server_manager = ServerManager()
            for key in st.session_state.history:
                st.session_state.history[key].clear()
            st.session_state.step_count = 0
        
        st.divider()
        
        if st.button("📈 Add Workload"):
            st.session_state.simulator.inject_workload_spike(20)
        
        if st.button("📉 Reduce Workload"):
            st.session_state.simulator.reduce_workload(15)
        
        st.divider()
        
        st.markdown("### Server Controls")
        for i in range(1, 5):
            server = st.session_state.server_manager.servers[i]
            icon = "🟢" if server['state'] == 'ON' else "🔴"
            if st.button(f"{icon} Toggle Phone {i}", key=f"srv_{i}"):
                if st.session_state.server_manager.toggle_server(i):
                    st.session_state.simulator.set_servers(
                        st.session_state.server_manager.get_active_count()
                    )
        
        st.divider()
        st.markdown(f"**Updates:** {st.session_state.step_count}")
    
    # Update simulation
    update_simulation()
    
    # Get state
    state = st.session_state.current_state
    efficiency = st.session_state.last_efficiency
    
    # Header
    st.markdown("""
    <h1 style='text-align: center; color: #3b82f6;'>
        🖥️ AI Infrastructure Efficiency Optimizer
    </h1>
    """, unsafe_allow_html=True)
    
    # Temperature alert
    if state['temperature'] > 42:
        st.error(f"🚨 Temperature Alert: {state['temperature']:.1f}°C exceeds threshold!")
    
    # Metrics row
    st.markdown("### 📊 Infrastructure Status")
    col1, col2, col3, col4, col5 = st.columns(5)
    
    col1.metric("🖥️ Servers", f"{state['servers']}/4")
    col2.metric("📈 Workload", f"{state['workload']:.1f}%")
    col3.metric("⚡ CPU", f"{state['cpu']:.1f}%")
    col4.metric("🔌 Energy", f"{state['energy']:.1f}W")
    col5.metric("🌡️ Temp", f"{state['temperature']:.1f}°C")
    
    # Main content
    left_col, right_col = st.columns([2, 1])
    
    with left_col:
        # Graphs
        st.markdown("### 📈 Real-Time Monitoring")
        
        if len(st.session_state.history['workload']) > 1:
            col1, col2 = st.columns(2)
            
            with col1:
                df = pd.DataFrame({
                    'Workload': list(st.session_state.history['workload']),
                    'CPU': list(st.session_state.history['cpu'])
                })
                st.line_chart(df, height=200)
            
            with col2:
                df = pd.DataFrame({
                    'Energy': list(st.session_state.history['energy'])
                })
                st.line_chart(df, height=200)
            
            col3, col4 = st.columns(2)
            
            with col3:
                df = pd.DataFrame({
                    'Temperature': list(st.session_state.history['temperature'])
                })
                st.line_chart(df, height=200)
            
            with col4:
                df = pd.DataFrame({
                    'Efficiency': list(st.session_state.history['efficiency'])
                })
                st.line_chart(df, height=200)
        else:
            st.info("Collecting data...")
    
    with right_col:
        # Efficiency
        st.markdown("### 🧠 AI Prediction")
        
        color = "#22c55e" if efficiency >= 65 else "#f59e0b" if efficiency >= 45 else "#ef4444"
        st.markdown(f"""
        <div style='text-align: center; padding: 20px; 
                    border: 3px solid {color}; border-radius: 15px;'>
            <h1 style='color: {color}; font-size: 60px; margin: 0;'>
                {efficiency:.1f}%
            </h1>
            <p style='color: gray;'>Efficiency</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Server status
        st.markdown("### 📱 Servers")
        
        states = st.session_state.server_manager.get_server_states()
        cols = st.columns(4)
        for i, (name, status) in enumerate(states.items()):
            with cols[i]:
                icon = "🟢" if status == "ON" else "🔴"
                st.markdown(f"**{name}**")
                st.markdown(f"{icon} {status}")
        
        # AI Action
        st.markdown("### 🤖 AI Action")
        st.info(st.session_state.last_ai_action)
        
        # Suggestions
        st.markdown("### 💡 Suggestions")
        suggestions = st.session_state.optimizer.analyze(
            state['servers'],
            state['workload'],
            state['cpu'],
            state['energy'],
            state['temperature'],
            efficiency
        )
        
        for s in suggestions:
            st.markdown(f"• {s['message']}")
    
    # Auto-refresh
    if st.session_state.is_running:
        time.sleep(2)
        st.rerun()


if __name__ == "__main__":
    main()