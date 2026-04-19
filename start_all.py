import subprocess
import sys
import time
import os

def main():
    # Dependencies are pre-installed in Docker
    
    # Paths to the different components
    backend_dir = os.path.join(os.getcwd(), "backend")
    dashboard_dir = os.path.join(os.getcwd(), "dashboard")
    simulator_dir = os.path.join(os.getcwd(), "simulator")

    # Start the FastAPI Backend
    print("Starting Backend API...")
    backend_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8000"],
        cwd=backend_dir
    )
    
    # Wait a few seconds for the backend to start up
    time.sleep(3)

    # Start the Streamlit Dashboard
    print("Starting Streamlit Dashboard...")
    port = os.environ.get("PORT", "8501")
    dashboard_process = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "app.py", f"--server.port={port}", "--server.address=0.0.0.0"],
        cwd=dashboard_dir
    )
    
    # Start the Simulator
    print("Starting Data Simulator...")
    sim_env = os.environ.copy()
    sim_env["PORT"] = "8081"
    simulator_process = subprocess.Popen(
        [sys.executable, "main.py"],
        cwd=simulator_dir,
        env=sim_env
    )

    print("\n--- All services started! ---")
    print("Backend API is running at http://127.0.0.1:8000")
    print("Dashboard should open automatically in your browser.")
    print("Simulator is sending data in the background.")
    print("\nPress Ctrl+C to stop all services.")

    try:
        # Keep the main script running
        backend_process.wait()
    except KeyboardInterrupt:
        print("\nStopping all services...")
        backend_process.terminate()
        dashboard_process.terminate()
        simulator_process.terminate()
        print("Done.")

if __name__ == "__main__":
    main()
