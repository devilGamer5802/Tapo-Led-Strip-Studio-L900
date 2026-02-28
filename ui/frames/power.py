import customtkinter as ctk
import datetime
from ui.theme.icons import Icons

class PowerFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        self.app = app
        super().__init__(parent, corner_radius=0, fg_color=self.app.theme["bg"])
        self.app = app
        self.build_ui()

    def build_ui(self):
        ctk.CTkLabel(self, text="Power & Automations", font=("Segoe UI", 24, "bold"), text_color=self.app.theme["text"]).pack(pady=(40, 20), anchor="w", padx=40)
        
        # Direct Control Card
        card1 = ctk.CTkFrame(self, fg_color=self.app.theme["card"], corner_radius=15)
        card1.pack(pady=10, padx=40, fill="x", ipadx=20, ipady=20)
        ctk.CTkLabel(card1, text=f"{Icons.LIGHTBULB}  LED Control", font=("Segoe UI", 16, "bold"), text_color=self.app.theme["text"]).pack(anchor="w", padx=20, pady=(20, 15))
        
        btn_row = ctk.CTkFrame(card1, fg_color="transparent")
        btn_row.pack(anchor="w", padx=20)
        
        self.power_btn = ctk.CTkButton(btn_row, text=f"{Icons.POWER}  Toggle Strip Power", 
                                     fg_color=self.app.theme["accent"], 
                                     hover_color=self.app.theme["accent_hover"],
                                     text_color=self.app.theme["bg"], 
                                     font=("Segoe UI", 13, "bold"), 
                                     height=40, width=200,
                                     corner_radius=8, 
                                     command=self.toggle_power)
        self.power_btn.pack(side="left", padx=(0, 15))
        
        self.power_status = ctk.CTkLabel(card1, text="", text_color=self.app.theme["text_muted"], font=("Segoe UI", 12))
        self.power_status.pack(anchor="w", padx=20, pady=(15, 5))

        # Scheduler Card
        card2 = ctk.CTkFrame(self, fg_color=self.app.theme["card"], corner_radius=15)
        card2.pack(pady=20, padx=40, fill="x", ipadx=20, ipady=20)
        ctk.CTkLabel(card2, text=f"{Icons.TIME}  Timer", font=("Segoe UI", 16, "bold"), text_color=self.app.theme["text"]).pack(anchor="w", padx=20, pady=(20, 15))

        ctk.CTkLabel(card2, text="Target Time (24h):", font=("Segoe UI", 12), text_color=self.app.theme["text_muted"]).pack(anchor="w", padx=20)
        
        # Time Picker Row
        time_row = ctk.CTkFrame(card2, fg_color="transparent")
        time_row.pack(anchor="w", padx=20, pady=(5, 15))
        
        # Parse existing saved time
        saved_time = self.app.scheduler_state.get("time", "19:00:00")
        try:
            parts = saved_time.split(":")
            h, m, s = parts[0], parts[1], parts[2] if len(parts) > 2 else "00"
        except:
            h, m, s = "19", "00", "00"

        # HH Input
        self.hh_entry = ctk.CTkEntry(time_row, width=50, height=35, fg_color=self.app.theme["input"], border_color=self.app.theme["input_border"], text_color=self.app.theme["text"], justify="center")
        self.hh_entry.insert(0, h)
        self.hh_entry.pack(side="left")
        ctk.CTkLabel(time_row, text=":", font=("Segoe UI", 14, "bold"), text_color=self.app.theme["text_muted"]).pack(side="left", padx=5)
        
        # MM Input
        self.mm_entry = ctk.CTkEntry(time_row, width=50, height=35, fg_color=self.app.theme["input"], border_color=self.app.theme["input_border"], text_color=self.app.theme["text"], justify="center")
        self.mm_entry.insert(0, m)
        self.mm_entry.pack(side="left")
        ctk.CTkLabel(time_row, text=":", font=("Segoe UI", 14, "bold"), text_color=self.app.theme["text_muted"]).pack(side="left", padx=5)
        
        # SS Input
        self.ss_entry = ctk.CTkEntry(time_row, width=50, height=35, fg_color=self.app.theme["input"], border_color=self.app.theme["input_border"], text_color=self.app.theme["text"], justify="center")
        self.ss_entry.insert(0, s)
        self.ss_entry.pack(side="left")
        
        # Helper text
        ctk.CTkLabel(time_row, text="(HH : MM : SS)", font=("Segoe UI", 10), text_color=self.app.theme["text_muted"]).pack(side="left", padx=10)

        ctk.CTkLabel(card2, text="Action Event:", font=("Segoe UI", 12), text_color=self.app.theme["text_muted"]).pack(anchor="w", padx=20)
        
        saved_action = self.app.scheduler_state.get("action", "Turn ON")
        if not saved_action: saved_action = "Turn ON"
        self.schedule_action = ctk.CTkOptionMenu(card2, values=["Turn ON", "Turn OFF", "Start Current Effect"], fg_color=self.app.theme["input"], button_color=self.app.theme["input_border"], button_hover_color=self.app.theme["input_hover"], text_color=self.app.theme["text"], height=35)
        self.schedule_action.set(saved_action)
        self.schedule_action.pack(anchor="w", padx=20, pady=(5, 20))

        # Initial log state
        init_text = f"Waiting for {saved_time}..." if self.app.scheduler_state.get("enabled", False) else "Timer is offline."
        init_color = self.app.theme["success"] if self.app.scheduler_state.get("enabled", False) else self.app.theme["text_muted"]
        
        self.schedule_log = ctk.CTkLabel(card2, text=init_text, text_color=init_color, font=("Segoe UI", 12))
        self.schedule_log.pack(anchor="w", padx=20, pady=(5, 5))
        
        # Apply/Reset Buttons
        btn_box = ctk.CTkFrame(card2, fg_color="transparent")
        btn_box.pack(anchor="w", padx=20, pady=(15, 0))
        
        self.apply_btn = ctk.CTkButton(btn_box, text=f"{Icons.CHECK}  Apply & Activate", 
                                     fg_color=self.app.theme["accent"], 
                                     hover_color=self.app.theme["accent_hover"],
                                     text_color=self.app.theme.get("btn_text_on_primary", self.app.theme["bg"]),
                                     font=("Segoe UI", 13, "bold"), 
                                     height=35, width=160,
                                     command=self.apply_scheduler_settings)
        self.apply_btn.pack(side="left", padx=(0, 10))
        
        # Danger buttons: Usually White text is best on Red
        self.disable_btn = ctk.CTkButton(btn_box, text="Deactivate", 
                                     fg_color=self.app.theme["danger"], 
                                     hover_color=self.app.theme["danger_hover"],
                                     text_color="#FFFFFF", 
                                     font=("Segoe UI", 12), 
                                     height=35, width=100,
                                     command=self.disable_scheduler)
        self.disable_btn.pack(side="left")

    def apply_scheduler_settings(self):
        """Push UI state to the main app's thread-safe storage and activate"""
        try:
            # Build time string from fields
            hh = self.hh_entry.get().strip().zfill(2)
            mm = self.mm_entry.get().strip().zfill(2)
            ss = self.ss_entry.get().strip().zfill(2)
            time_val = f"{hh}:{mm}:{ss}"

            action = self.schedule_action.get()
            
            # Simple validation
            try:
                # Basic check
                if not (0 <= int(hh) <= 23 and 0 <= int(mm) <= 59 and 0 <= int(ss) <= 59):
                    raise ValueError("Range")
                msg_dt = datetime.datetime.strptime(time_val, "%H:%M:%S")
            except ValueError:
                self.update_schedule_log("Invalid Time (00-23 : 00-59)", "danger")
                return

            self.app.scheduler_state = {
                "enabled": True,
                "time": time_val,
                "action": action
            }
            
            # Immediate feedback
            now = datetime.datetime.now()
            target_dt = msg_dt.replace(year=now.year, month=now.month, day=now.day)
            
            if target_dt <= now: target_dt += datetime.timedelta(days=1)
            
            delta = target_dt - now
            seconds_diff = int(delta.total_seconds())
            hours, remainder = divmod(seconds_diff, 3600)
            minutes, seconds = divmod(remainder, 60)
            
            self.update_schedule_log(f"Active! Target: {time_val}\n(in {hours}h {minutes}m {seconds}s)", "success")
        except Exception as e:
            self.update_schedule_log(f"Error saving timer: {e}", "danger")

    def disable_scheduler(self):
        try:
            self.app.scheduler_state = {
                "enabled": False,
                "time": f"{self.hh_entry.get()}:{self.mm_entry.get()}:{self.ss_entry.get()}",
                "action": self.schedule_action.get()
            }
            self.update_schedule_log("Timer Deactivated", "text_muted")
        except: pass

    def sync_scheduler_settings(self):
        pass # Deprecated by manual Apply button

    def toggle_power(self):
        # Fallback to hardcoded warning color if missing from theme
        warning_color = self.app.theme.get("warning", "#F59E0B")
        self.power_status.configure(text="Toggling...", text_color=warning_color)
        self.app.hardware.quick_command('toggle')

    def update_status(self, text, status_type):
        def _update():
            if not self.winfo_exists(): return
            try:
                color = self.app.theme.get(status_type, self.app.theme["text"])
                if status_type == "warning": color = "#F59E0B" # Hardcode warning if not in theme
                self.power_status.configure(text=text, text_color=color)
            except: pass
        self.after(0, _update)

    def update_led_state(self, is_on):
        """Update LED Control button and status based on actual state"""
        def _update():
            if not self.winfo_exists(): return
            try:
                status_text = "LEDs are ON" if is_on else "LEDs are OFF"
                status_color = self.app.theme["success"] if is_on else self.app.theme["text_muted"]
                
                btn_text = f"{Icons.POWER}  Turn OFF" if is_on else f"{Icons.POWER}  Turn ON"
                btn_fg = self.app.theme["danger"] if is_on else self.app.theme["success"]
                btn_hover = self.app.theme["danger_hover"] if is_on else self.app.theme["success_hover"]
                # Danger -> White text. Success -> Theme dependent btn text
                btn_text_color = "#FFFFFF" if is_on else self.app.theme.get("btn_text_on_primary", self.app.theme["bg"])
                
                self.power_btn.configure(text=btn_text, fg_color=btn_fg, hover_color=btn_hover, text_color=btn_text_color)
                # We update the status label too, but keep it transient if user clicked toggle
                # Actually, update_status (above) is called by quick_command with "Override Success"
                # So we might overwrite "Override Success" with "LEDs are ON". That's fine.
                self.power_status.configure(text=status_text, text_color=status_color)
            except: pass
        self.after(0, _update)
    
    def update_schedule_log(self, text, status_type):
        def _update():
            if not self.winfo_exists(): return
            try:
                color = self.app.theme.get(status_type, self.app.theme["text_muted"])
                if status_type == "warning": color = "#F59E0B"
                self.schedule_log.configure(text=text, text_color=color)
            except: pass # Handle case where UI might be destroyed
        self.after(0, _update)

    # Getters for Scheduler - NOW OBSOLETE (Read from app state instead), 
    # but kept for compatibility if called directly
    def get_schedule_enabled(self):
        return self.app.scheduler_state.get("enabled", False)

    
    def get_schedule_time(self):
        return self.app.scheduler_state.get("time", "")

    def get_schedule_action(self):
        return self.app.scheduler_state.get("action", "")

