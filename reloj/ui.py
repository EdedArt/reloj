import customtkinter as ctk
import tkinter as tk
import math
import time
from tkinter import messagebox

class AlarmCard(ctk.CTkFrame):
    """
    A modern card to display an active alarm.
    """
    def __init__(self, master, h, m, delete_callback, **kwargs):
        super().__init__(master, fg_color="#1E293B", corner_radius=12, **kwargs)
        self.h = h
        self.m = m
        self.delete_callback = delete_callback
        
        # Format 24h back to 12h AM/PM for display
        disp_h = h
        am_pm = "AM"
        if h >= 12:
            am_pm = "PM"
            if h > 12:
                disp_h = h - 12
        if disp_h == 0:
            disp_h = 12
            
        time_text = f"{disp_h:02d}:{m:02d} {am_pm}"
        
        self.time_label = ctk.CTkLabel(self, text=time_text, font=ctk.CTkFont(size=20, weight="bold"), text_color="#E2E8F0")
        self.time_label.pack(side="left", padx=15, pady=15)
        
        self.delete_btn = ctk.CTkButton(self, text="Eliminar", width=60, 
                                        fg_color="#EF4444", hover_color="#B91C1C", corner_radius=8,
                                        font=ctk.CTkFont(size=12, weight="bold"),
                                        command=self._on_delete)
        self.delete_btn.pack(side="right", padx=15, pady=15)

    def _on_delete(self):
        self.delete_callback(self.h, self.m)

class ClockUI(ctk.CTk):
    def __init__(self, engine, alarm_manager):
        super().__init__()
        
        self.engine = engine
        self.alarm_manager = alarm_manager
        
        # Application Setup
        self.title("Reloj Premium - Listas Dobles Circulares")
        self.geometry("900x550")
        self.resizable(False, False)
        
        # Premium Appearance
        ctk.set_appearance_mode("dark")
        self.configure(fg_color="#0F172A") # Deep dark slate
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Title Label
        self.title_label = ctk.CTkLabel(self, text="RELOJ PRINCIPAL 🕐", 
                                        font=ctk.CTkFont(size=28, weight="bold"), 
                                        text_color="#38BDF8")
        self.title_label.grid(row=0, column=0, columnspan=2, pady=20)
        
        # Left Panel: Clock and Digital Display
        self.left_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.left_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        
        # Right Panel: Alarm Dashboard
        self.right_frame = ctk.CTkFrame(self, fg_color="#1E293B", corner_radius=15)
        self.right_frame.grid(row=1, column=1, sticky="nsew", padx=20, pady=10)
        
        # Setup Analog Clock Canvas
        self.canvas_size = 300
        self.center = self.canvas_size / 2
        self.radius = 120
        
        self.canvas = tk.Canvas(self.left_frame, width=self.canvas_size, height=self.canvas_size, 
                                bg="#0F172A", highlightthickness=0)
        self.canvas.pack(pady=10)
        
        # Draw the static clock background (ticks, numbers)
        self.draw_clock_background()
        
        # Digital Display
        self.digital_label = ctk.CTkLabel(self.left_frame, text="00 : 00 : 00", 
                                          font=ctk.CTkFont(family="Courier", size=36, weight="bold"),
                                          text_color="#F8FAFC")
        self.digital_label.pack(pady=20)
        
        # Setup Alarm Dashboard
        self.alarm_title = ctk.CTkLabel(self.right_frame, text="Gestión de Alarmas", 
                                        font=ctk.CTkFont(size=22, weight="bold"), text_color="#E2E8F0")
        self.alarm_title.pack(pady=20)
        
        # Input Controls for Alarms
        self.input_frame = ctk.CTkFrame(self.right_frame, fg_color="transparent")
        self.input_frame.pack(pady=5)
        
        self.hh_var = ctk.StringVar(value="12")
        self.mm_var = ctk.StringVar(value="00")
        self.am_pm_var = ctk.StringVar(value="AM")
        
        self.hh_entry = ctk.CTkEntry(self.input_frame, textvariable=self.hh_var, width=55, justify="center", font=ctk.CTkFont(size=16))
        self.hh_entry.grid(row=0, column=0, padx=5)
        
        ctk.CTkLabel(self.input_frame, text=":", font=ctk.CTkFont(size=20, weight="bold")).grid(row=0, column=1)
        
        self.mm_entry = ctk.CTkEntry(self.input_frame, textvariable=self.mm_var, width=55, justify="center", font=ctk.CTkFont(size=16))
        self.mm_entry.grid(row=0, column=2, padx=5)
        
        self.am_pm_menu = ctk.CTkOptionMenu(self.input_frame, values=["AM", "PM"], variable=self.am_pm_var, width=70, font=ctk.CTkFont(size=14))
        self.am_pm_menu.grid(row=0, column=3, padx=5)
        
        self.add_btn = ctk.CTkButton(self.right_frame, text="+ Añadir Alarma", 
                                     command=self.add_alarm_action,
                                     fg_color="#0EA5E9", hover_color="#0284C7", corner_radius=8,
                                     font=ctk.CTkFont(size=14, weight="bold"))
        self.add_btn.pack(pady=15)
        
        # Scrollable area for alarms
        self.alarms_list_frame = ctk.CTkScrollableFrame(self.right_frame, fg_color="transparent")
        self.alarms_list_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Physics State Variables for Spring Animation
        h, m, s = self.engine.get_time()
        self.target_s_angle = self.get_angle(s, 60)
        self.current_s_angle = self.target_s_angle
        self.velocity_s = 0.0
        
        self.target_m_angle = self.get_angle(m, 60)
        self.current_m_angle = self.target_m_angle
        self.velocity_m = 0.0
        
        self.target_h_angle = self.get_angle(h + m/60.0, 12)
        self.current_h_angle = self.target_h_angle
        self.velocity_h = 0.0
        
        # Flashing state for triggered alarms
        self.is_flashing = False
        self.flash_ticks = 0
        
        # Populate initial alarm UI
        self.refresh_alarms_list()
        
        # Start loops
        self.tick_engine()
        self.update_ui()
        
    def get_angle(self, value, maximum):
        """Calculates the angle in radians for a given value."""
        return math.radians((value / maximum) * 360 - 90)
        
    def draw_clock_background(self):
        """Draws the static elements of the clock (ticks, glowing rim)."""
        # Glowing outer rims
        self.canvas.create_oval(self.center - self.radius - 4, self.center - self.radius - 4, 
                                self.center + self.radius + 4, self.center + self.radius + 4, 
                                outline="#0C4A6E", width=8)
        self.canvas.create_oval(self.center - self.radius, self.center - self.radius, 
                                self.center + self.radius, self.center + self.radius, 
                                outline="#0EA5E9", width=2)
                                
        # Ticks and numbers
        for i in range(60):
            angle = math.radians(i * 6 - 90)
            is_hour = i % 5 == 0
            
            inner_radius = self.radius - (15 if is_hour else 8)
            x1 = self.center + inner_radius * math.cos(angle)
            y1 = self.center + inner_radius * math.sin(angle)
            x2 = self.center + self.radius * math.cos(angle)
            y2 = self.center + self.radius * math.sin(angle)
            
            color = "#E2E8F0" if is_hour else "#475569"
            width = 3 if is_hour else 1
            
            self.canvas.create_line(x1, y1, x2, y2, fill=color, width=width)
            
            if is_hour:
                num = i // 5
                if num == 0: num = 12
                num_x = self.center + (self.radius - 35) * math.cos(angle)
                num_y = self.center + (self.radius - 35) * math.sin(angle)
                self.canvas.create_text(num_x, num_y, text=str(num), fill="#94A3B8", font=("Helvetica", 14, "bold"))
                
    def draw_glowing_hand(self, angle, length, width, color_hex, tag):
        """Draws a hand with simulated glow by overlaying multiple lines."""
        x = self.center + length * math.cos(angle)
        y = self.center + length * math.sin(angle)
        
        # Simple simulated glow using alpha-like darker tones (since Canvas lacks true alpha)
        # We'll just draw a thicker background line and a thinner foreground line
        if color_hex == "#FF0055": # Second hand
            glow = "#880022"
        elif color_hex == "#00F0FF": # Minute hand
            glow = "#005566"
        else: # Hour hand
            glow = "#441166"
            
        self.canvas.create_line(self.center, self.center, x, y, fill=glow, width=width+4, tags=tag, capstyle=tk.ROUND)
        self.canvas.create_line(self.center, self.center, x, y, fill=color_hex, width=width, tags=tag, capstyle=tk.ROUND)

    def render_hands(self):
        """Renders the clock hands based on current interpolated angles."""
        self.canvas.delete("dynamic_hands")
        
        # Hour Hand (Purple, thick)
        self.draw_glowing_hand(self.current_h_angle, self.radius - 45, 6, "#8B5CF6", "dynamic_hands")
        
        # Minute Hand (Cyan, medium)
        self.draw_glowing_hand(self.current_m_angle, self.radius - 25, 4, "#38BDF8", "dynamic_hands")
        
        # Second Hand (Neon Pink, thin)
        s_color = "#F43F5E"
        if self.is_flashing and (self.flash_ticks // 15) % 2 == 0:
            s_color = "#FFFFFF" # Flash to white
            
        self.draw_glowing_hand(self.current_s_angle, self.radius - 10, 2, s_color, "dynamic_hands")
        
        # Center pivot
        self.canvas.create_oval(self.center - 6, self.center - 6, self.center + 6, self.center + 6, fill="#F8FAFC", outline="#38BDF8", width=2, tags="dynamic_hands")

    def update_physics(self):
        """Applies spring physics to smoothly animate the hands towards their target angles."""
        # Spring constants
        stiffness = 0.2
        damping = 0.7
        
        # Helper for shortest path angular distance
        def get_delta(target, current):
            delta = (target - current) % (2 * math.pi)
            if delta > math.pi:
                delta -= 2 * math.pi
            return delta

        # Update seconds
        delta_s = get_delta(self.target_s_angle, self.current_s_angle)
        self.velocity_s += delta_s * stiffness
        self.velocity_s *= damping
        self.current_s_angle += self.velocity_s
        
        # Update minutes
        delta_m = get_delta(self.target_m_angle, self.current_m_angle)
        self.velocity_m += delta_m * stiffness
        self.velocity_m *= damping
        self.current_m_angle += self.velocity_m
        
        # Update hours
        delta_h = get_delta(self.target_h_angle, self.current_h_angle)
        self.velocity_h += delta_h * stiffness
        self.velocity_h *= damping
        self.current_h_angle += self.velocity_h

    def update_ui(self):
        """60 FPS loop for UI rendering and animation."""
        self.update_physics()
        self.render_hands()
        
        if self.is_flashing:
            self.flash_ticks -= 1
            if self.flash_ticks <= 0:
                self.is_flashing = False
                
        self.after(16, self.update_ui) # ~60 FPS

    def tick_engine(self):
        """1 Second loop that drives the core Doubly Circular Linked List engine."""
        self.engine.tick()
        
        h, m, s = self.engine.get_time()
        
        # Set new target angles for physics
        self.target_s_angle = self.get_angle(s, 60)
        self.target_m_angle = self.get_angle(m, 60)
        # Hour angle moves smoothly between hours based on minutes
        self.target_h_angle = self.get_angle(h + m/60.0, 12)
        
        # Update digital display
        am_pm = "AM" if self.engine.is_am else "PM"
        self.digital_label.configure(text=f"{h:02d} : {m:02d} : {s:02d} {am_pm}")
        
        # Check Alarms
        real_h = h
        if am_pm == "PM" and h != 12:
            real_h += 12
        elif am_pm == "AM" and h == 12:
            real_h = 0
            
        triggered = self.alarm_manager.check_alarm(real_h, m, s)
        if triggered:
            self.trigger_alarm_alert(h, m, am_pm)
            
        self.after(1000, self.tick_engine)

    def trigger_alarm_alert(self, h, m, am_pm):
        """Handles the visual and modal alert when an alarm goes off."""
        self.is_flashing = True
        self.flash_ticks = 300 # ~5 seconds at 60fps
        self.refresh_alarms_list()
        messagebox.showinfo("¡Alarma!", f"¡Son las {h:02d}:{m:02d} {am_pm}!")

    def add_alarm_action(self):
        """Handles adding a new alarm from the UI inputs."""
        try:
            h = int(self.hh_var.get())
            m = int(self.mm_var.get())
            
            if not (1 <= h <= 12) or not (0 <= m <= 59):
                messagebox.showerror("Error", "La hora debe estar entre 1-12 y los minutos entre 0-59.")
                return
                
            am_pm = self.am_pm_var.get()
            
            # Convert to 24h format for alarm manager storage
            real_h = h
            if am_pm == "PM" and h != 12:
                real_h += 12
            elif am_pm == "AM" and h == 12:
                real_h = 0
                
            self.alarm_manager.add_alarm(real_h, m)
            self.refresh_alarms_list()
            
        except ValueError:
            messagebox.showerror("Error", "Por favor, ingrese valores numéricos válidos.")

    def delete_alarm_action(self, h, m):
        """Callback to delete an alarm and refresh the UI."""
        self.alarm_manager.remove_alarm(h, m)
        self.refresh_alarms_list()
        
    def refresh_alarms_list(self):
        """Re-renders the scrollable list of active alarms."""
        # Clear existing cards
        for widget in self.alarms_list_frame.winfo_children():
            widget.destroy()
            
        # Create new cards based on the manager's state
        for (h, m) in self.alarm_manager.alarms:
            card = AlarmCard(self.alarms_list_frame, h, m, self.delete_alarm_action)
            card.pack(fill="x", pady=5)
