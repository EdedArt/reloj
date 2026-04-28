import pyttsx3
import threading

class AlarmManager:
    def __init__(self):
        self.alarms = []  # List of tuples (hour, minute)

    def add_alarm(self, h, m):
        """Adds a new alarm."""
        alarm = (h, m)
        self.alarms.append(alarm)

    def remove_alarm(self, h, m):
        """Removes an alarm."""
        alarm = (h, m)
        if alarm in self.alarms:
            self.alarms.remove(alarm)

    def check_alarm(self, h, m, s):
        """Checks if there's an alarm for the current time. Only triggers when seconds == 0."""
        if s == 0 and (h, m) in self.alarms:
            # We trigger the alarm, and maybe auto-remove it as per plan (auto-apagado)
            self.remove_alarm(h, m)
            # Start speech in a separate thread so UI doesn't freeze
            threading.Thread(target=self.speak_alarm, args=(h, m), daemon=True).start()
            return True
        return False

    def speak_alarm(self, h, m):
        """Speaks the alarm using pyttsx3."""
        try:
            engine = pyttsx3.init()
            # Try to find a Spanish voice
            voices = engine.getProperty('voices')
            for voice in voices:
                if 'spanish' in voice.name.lower() or (voice.languages and b'\x05es' in voice.languages):
                    engine.setProperty('voice', voice.id)
                    break
                    
            text = f"Atención. Son las {h} con {m} minutos."
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print(f"Error playing voice alarm: {e}")
