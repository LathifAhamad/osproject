import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.figure_factory as ff
from scheduler import fcfs_scheduling, energy_aware_sjf

# --- Page Configuration ---
st.set_page_config(
    page_title="CPU Scheduling Simulation",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS for Styling ---
st.markdown("""
<style>
    .main-title { font-size: 3rem; font-weight: 700; color: #1E88E5; text-align: center; margin-bottom: 0; }
    .sub-title { font-size: 1.2rem; color: #555; text-align: center; margin-bottom: 2rem; }
    .card { background-color: #f9f9f9; padding: 1.5rem; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
    .metric-container { display: flex; justify-content: space-around; background-color: #262730; color: white; padding: 1rem; border-radius: 8px; margin-bottom: 1rem; }
    .metric-box { text-align: center; }
    .metric-value { font-size: 1.8rem; font-weight: bold; color: #4FC3F7; }
    .metric-label { font-size: 0.9rem; text-transform: uppercase; letter-spacing: 1px; color: #B0BEC5; }
</style>
""", unsafe_allow_html=True)

# --- Session State Initialization ---
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'processes' not in st.session_state:
    st.session_state['processes'] = []

# --- Authentication ---
def login_screen():
    st.markdown('<p class="main-title">⚡ Energy-Aware CPU Scheduler</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-title">Secure Access Panel</p>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        with st.form("login_form"):
            st.subheader("Login")
            username = st.text_input("Username", placeholder="Enter 'admin'")
            password = st.text_input("Password", type="password", placeholder="Enter 'password'")
            submit = st.form_submit_button("Login")
            
            if submit:
                if username == 'admin' and password == 'password':
                    st.session_state['logged_in'] = True
                    st.rerun()
                else:
                    st.error("Invalid credentials. Try admin/password.")

# --- Dashboard ---
def dashboard():
    st.sidebar.title("⚡ Control Panel")
    
    # Process Input Form
    st.sidebar.subheader("Add New Process")
    with st.sidebar.form("add_process_form"):
        pid = st.number_input("Process ID", min_value=1, step=1)
        arrival_time = st.number_input("Arrival Time", min_value=0, step=1)
        burst_time = st.number_input("Burst Time", min_value=1, step=1)
        priority = st.number_input("Priority (1-10, Optional)", min_value=1, max_value=10, value=5, step=1)
        
        submitted = st.form_submit_button("Add Process")
        if submitted:
            # Check if PID already exists
            if any(p['pid'] == pid for p in st.session_state['processes']):
                st.sidebar.error("Process ID already exists!")
            else:
                st.session_state['processes'].append({
                    'pid': pid,
                    'arrival_time': arrival_time,
                    'burst_time': burst_time,
                    'priority': priority
                })
                st.sidebar.success(f"Added Process {pid}")

    st.sidebar.markdown("---")
    if st.sidebar.button("Clear All Data"):
        st.session_state['processes'] = []
        st.sidebar.success("Cleared!")

    if st.sidebar.button("Logout"):
        st.session_state['logged_in'] = False
        st.rerun()

    # Main Area
    st.markdown('<p class="main-title">Energy-Efficient CPU Scheduling</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-title">Hybrid Algorithm: Shortest Job First + DVFS</p>', unsafe_allow_html=True)

    if not st.session_state['processes']:
        st.info("👈 Please add processes from the sidebar to begin the simulation.")
        return

    # Display Current Processes
    st.subheader("📋 Process Queue")
    df_processes = pd.DataFrame(st.session_state['processes'])
    st.dataframe(df_processes, use_container_width=True, hide_index=True)

    st.markdown("---")
    col1, col2 = st.columns([1, 1])
    
    run_simulation = st.button("🚀 Run Scheduling Algorithms", use_container_width=True, type="primary")

    if run_simulation:
        with st.spinner("Simulating..."):
            # Run Algorithms
            fcfs_result = fcfs_scheduling(st.session_state['processes'])
            ea_sjf_result = energy_aware_sjf(st.session_state['processes'])

            # Display Metrics
            st.subheader("📊 Performance Comparison")
            
            c1, c2 = st.columns(2)
            
            with c1:
                st.markdown("### Traditional FCFS")
                st.markdown(f"""
                <div class="metric-container">
                    <div class="metric-box">
                        <div class="metric-value">{fcfs_result['avg_wt']:.2f}s</div>
                        <div class="metric-label">Avg Wait Time</div>
                    </div>
                    <div class="metric-box">
                        <div class="metric-value">{fcfs_result['avg_tat']:.2f}s</div>
                        <div class="metric-label">Avg Turnaround</div>
                    </div>
                    <div class="metric-box" style="border-left: 2px solid #555; padding-left: 10px;">
                        <div class="metric-value" style="color: #EF5350;">{fcfs_result['total_energy']:.2f}J</div>
                        <div class="metric-label">Energy Used</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            with c2:
                st.markdown("### Energy-Aware SJF (Ours)")
                energy_saved = fcfs_result['total_energy'] - ea_sjf_result['total_energy']
                saving_pct = (energy_saved / fcfs_result['total_energy'] * 100) if fcfs_result['total_energy'] > 0 else 0
                
                st.markdown(f"""
                <div class="metric-container" style="background-color: #1b3a20;">
                    <div class="metric-box">
                        <div class="metric-value">{ea_sjf_result['avg_wt']:.2f}s</div>
                        <div class="metric-label">Avg Wait Time</div>
                    </div>
                    <div class="metric-box">
                        <div class="metric-value">{ea_sjf_result['avg_tat']:.2f}s</div>
                        <div class="metric-label">Avg Turnaround</div>
                    </div>
                    <div class="metric-box" style="border-left: 2px solid #555; padding-left: 10px;">
                        <div class="metric-value" style="color: #66BB6A;">{ea_sjf_result['total_energy']:.2f}J</div>
                        <div class="metric-label">Energy Used</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                st.success(f"🔋 Energy Saved: **{saving_pct:.1f}%** compared to FCFS!")

            # Tabs for detailed views
            tab1, tab2, tab3 = st.tabs(["Gantt Charts", "Execution Tables", "Energy Breakdown"])

            with tab1:
                st.markdown("### Timeline of Execution")
                
                def plot_gantt(schedule, title):
                    df_gantt = pd.DataFrame(schedule)
                    if df_gantt.empty:
                        return None
                    # Plotly express timeline
                    # We need Start and Finish as datetime for Plotly Gantt to look nice, 
                    # but we can fake it by adding seconds to a base time.
                    base_time = pd.Timestamp('2024-01-01 00:00:00')
                    df_gantt['Start Time'] = base_time + pd.to_timedelta(df_gantt['Start'], unit='s')
                    df_gantt['Finish Time'] = base_time + pd.to_timedelta(df_gantt['Finish'], unit='s')
                    
                    fig = px.timeline(df_gantt, x_start="Start Time", x_end="Finish Time", y="Task", color="Power (W)",
                                      title=title, color_continuous_scale=px.colors.sequential.YlOrRd)
                    fig.update_yaxes(autorange="reversed")
                    fig.layout.xaxis.type = 'date'
                    fig.layout.xaxis.tickformat = '%M:%S'
                    return fig

                f_fig = plot_gantt(fcfs_result['schedule'], "FCFS Execution")
                if f_fig: st.plotly_chart(f_fig, use_container_width=True)
                
                e_fig = plot_gantt(ea_sjf_result['schedule'], "Energy-Aware SJF Execution")
                if e_fig: st.plotly_chart(e_fig, use_container_width=True)

            with tab2:
                st.markdown("### FCFS Table")
                st.dataframe(pd.DataFrame(fcfs_result['schedule']), use_container_width=True)
                st.markdown("### Energy-Aware SJF Table")
                st.dataframe(pd.DataFrame(ea_sjf_result['schedule']), use_container_width=True)

            with tab3:
                df_compare = pd.DataFrame({
                    'Algorithm': ['FCFS', 'Energy-Aware SJF'],
                    'Energy Consumption (Joules)': [fcfs_result['total_energy'], ea_sjf_result['total_energy']]
                })
                fig = px.bar(df_compare, x='Algorithm', y='Energy Consumption (Joules)', color='Algorithm',
                             color_discrete_map={'FCFS': '#EF5350', 'Energy-Aware SJF': '#66BB6A'},
                             title="Total Energy Consumption Comparison")
                st.plotly_chart(fig, use_container_width=True)

# --- App Logic ---
if st.session_state['logged_in']:
    dashboard()
else:
    login_screen()
