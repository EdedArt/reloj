import sys
from clock_engine import ClockEngine
from alarm_manager import AlarmManager
from ui import ClockUI

def main():
    try:
        # Initialize the core engine (contains 3 circular lists)
        engine = ClockEngine()
        
        # Initialize alarm manager
        alarm_manager = AlarmManager()
        
        # Initialize UI
        app = ClockUI(engine, alarm_manager)
        
        # Start main loop
        app.mainloop()
        
    except Exception as e:
        print(f"Error starting application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
