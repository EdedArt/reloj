import datetime
import pytz
from circular_list import CircularDoublyLinkedList

class ClockEngine:
    def __init__(self):
        self.hours_list = CircularDoublyLinkedList()
        self.minutes_list = CircularDoublyLinkedList()
        self.seconds_list = CircularDoublyLinkedList()

        # Build the circular lists
        self.hours_list.build(1, 12)
        self.minutes_list.build(0, 59)
        self.seconds_list.build(0, 59)
        
        # AM/PM flag
        self.is_am = True

        # Sync to current time
        self.sync_to_colombia_time()

    def sync_to_colombia_time(self):
        """Synchronizes the clock lists to the current time in Bogota."""
        tz = pytz.timezone('America/Bogota')
        now = datetime.datetime.now(tz)
        
        h = now.hour
        m = now.minute
        s = now.second
        
        self.is_am = h < 12
        display_h = h if h <= 12 else h - 12
        if display_h == 0:
            display_h = 12
            
        self.hours_list.find_and_set(display_h)
        self.minutes_list.find_and_set(m)
        self.seconds_list.find_and_set(s)

    def tick(self):
        """Advances the clock by one second using the doubly circular linked lists."""
        # Advance seconds
        self.seconds_list.advance()
        
        # Check if seconds rolled over to 0
        if self.seconds_list.current_value() == 0:
            # Advance minutes
            self.minutes_list.advance()
            
            # Check if minutes rolled over to 0
            if self.minutes_list.current_value() == 0:
                # Advance hours
                self.hours_list.advance()
                
                # Check for AM/PM flip at 12
                if self.hours_list.current_value() == 12:
                    self.is_am = not self.is_am

    def get_time(self):
        """Returns the current time as a tuple (hours, minutes, seconds)."""
        h = self.hours_list.current_value()
        m = self.minutes_list.current_value()
        s = self.seconds_list.current_value()
        return (h, m, s)
