import threading
import customtkinter as ctk

import version
from engine import TapoEngine
from utils.config import load_config
from utils.hardware import HardwareController
from utils.scheduler import Scheduler

# Import UI Theme & Icons
from ui.theme.icons import Icons
from ui.theme.theme_manager import ThemeManager

# Import UI Frames
from ui.frames.home import HomeFrame
from ui.frames.power import PowerFrame
from ui.frames.device import DeviceFrame
from ui.frames.settings import SettingsFrame
from ui.frames.about import AboutFrame

class TapoStudio(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title(f"{version.APP_NAME} v{version.VERSION} {version.BUILD}")
        self.geometry("950x750")
        
        self.custom_palette = []
        self.config = load_config()
        self.scheduler_state = {
            "enabled": False, 
            "time": "19:00", 
            "action": "Turn ON"
        }
        
        # Initialize Engine
        self.engine = TapoEngine()
        self.engine.set_config(self.config)
        self.engine.on_stop_callback = self.on_engine_stopped

        # Initialize Hardware Controller
        self.hardware = HardwareController(
            get_config_callback=lambda: self.config,
            status_callback=self.update_power_status,
            stop_engine_callback=self.stop_engine,
            state_callback=self.on_device_state_change
        )

        # Initialize Scheduler
        self.scheduler = Scheduler(
            get_enabled_callback=self.get_scheduler_enabled,
            get_time_callback=self.get_scheduler_time,
            get_action_callback=self.get_scheduler_action,
            execute_action_callback=self.scheduler_trigger,
            update_log_callback=self.update_scheduler_log
        )

        self.build_ui()
        
        # Start Scheduler Thread
        self.scheduler.start()

    def build_ui(self):
        self.theme = ThemeManager.get_theme(self.config.get("background", "True Black"))
        ctk.set_appearance_mode(self.theme["mode"])
        self.configure(fg_color=self.theme["bg"])
        
        # Configure Grid on the Main Window (self)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(self, width=240, corner_radius=0, fg_color=self.theme["sidebar"])
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(5, weight=1)

        ctk.CTkLabel(self.sidebar, text="TAPO L900", font=("Segoe UI Black", 22), text_color=self.theme["text"]).pack(pady=(35, 5))
        ctk.CTkLabel(self.sidebar, text=f"v{version.VERSION} • {version.BUILD}", font=("Segoe UI", 11, "bold"), text_color=self.theme["accent"]).pack(pady=(0, 35))

        self.btn_home = ctk.CTkButton(self.sidebar, text=f"{Icons.HOME}   Studio Control", font=("Segoe UI", 13, "bold"), height=45, anchor="w", fg_color="transparent", hover_color=self.theme["input"], text_color=self.theme["text_muted"], command=lambda: self.select_frame("home"))
        self.btn_home.pack(pady=5, padx=15, fill="x")

        self.btn_power = ctk.CTkButton(self.sidebar, text=f"{Icons.CLOCK}   Power & Automations", font=("Segoe UI", 13, "bold"), height=45, anchor="w", fg_color="transparent", hover_color=self.theme["input"], text_color=self.theme["text_muted"], command=lambda: self.select_frame("power"))
        self.btn_power.pack(pady=5, padx=15, fill="x")

        self.btn_device = ctk.CTkButton(self.sidebar, text=f"{Icons.LIGHTBULB}   Device Management", font=("Segoe UI", 13, "bold"), height=45, anchor="w", fg_color="transparent", hover_color=self.theme["input"], text_color=self.theme["text_muted"], command=lambda: self.select_frame("device"))
        self.btn_device.pack(pady=5, padx=15, fill="x")

        self.btn_settings = ctk.CTkButton(self.sidebar, text=f"{Icons.SETTINGS}   Settings", font=("Segoe UI", 13, "bold"), height=45, anchor="w", fg_color="transparent", hover_color=self.theme["input"], text_color=self.theme["text_muted"], command=lambda: self.select_frame("settings"))
        self.btn_settings.pack(pady=5, padx=15, fill="x")

        self.btn_about = ctk.CTkButton(self.sidebar, text=f"{Icons.INFO}   About", font=("Segoe UI", 13, "bold"), height=45, anchor="w", fg_color="transparent", hover_color=self.theme["input"], text_color=self.theme["text_muted"], command=lambda: self.select_frame("about"))
        self.btn_about.pack(side="bottom", pady=(10, 10), padx=15, fill="x")

        self.status_indicator = ctk.CTkLabel(self.sidebar, text="ENGINE OFF", text_color=self.theme["danger"], font=("Segoe UI", 12, "bold"))
        self.status_indicator.pack(side="bottom", pady=(10, 5))

        # Use new btn_text_on_primary key for optimal contrast
        btn_text_col = self.theme.get("btn_text_on_primary", self.theme["bg"])
        # Use ACCENT color for the main action button to match the theme (e.g. Blue in Midnight Blue)
        # unless it is actively running (handled in update loop)
        self.btn_toggle_engine = ctk.CTkButton(self.sidebar, text="START ENGINE", font=("Segoe UI", 12, "bold"), height=40, fg_color=self.theme["accent"], hover_color=self.theme["accent_hover"], text_color=btn_text_col, command=self.toggle_engine)
        self.btn_toggle_engine.pack(side="bottom", pady=(0, 0), padx=20, fill="x")

        # --- MAIN FRAMES ---
        # Parent frames directly to root window
        self.frame_home = HomeFrame(self, self)
        self.frame_power = PowerFrame(self, self)
        self.frame_device = DeviceFrame(self, self)
        self.frame_settings = SettingsFrame(self, self)
        self.frame_about = AboutFrame(self, self)

        self.frames = {
            "home": self.frame_home,
            "power": self.frame_power,
            "device": self.frame_device,
            "settings": self.frame_settings,
            "about": self.frame_about
        }

        self.select_frame(getattr(self, "current_frame_name", "home"))

    def update_theme(self):
        try:
             # Destroy existing UI if it exists
             if hasattr(self, 'sidebar') and self.sidebar.winfo_exists(): self.sidebar.destroy()
             if hasattr(self, 'frame_home') and self.frame_home.winfo_exists(): self.frame_home.destroy()
             if hasattr(self, 'frame_power') and self.frame_power.winfo_exists(): self.frame_power.destroy()
             if hasattr(self, 'frame_device') and self.frame_device.winfo_exists(): self.frame_device.destroy()
             if hasattr(self, 'frame_settings') and self.frame_settings.winfo_exists(): self.frame_settings.destroy()
             
             # Rebuild UI with new theme
             self.build_ui()
        except Exception as e:
             print(f"Error changing theme: {e}")
             # Attempt recovery or at least partial functionality
             self.build_ui()

    def select_frame(self, name):
        self.current_frame_name = name
        for frame in self.frames.values():
            frame.grid_forget()
        
        # Reset all buttons to inactive state
        self.btn_home.configure(fg_color="transparent", text_color=self.theme["text_muted"])
        self.btn_power.configure(fg_color="transparent", text_color=self.theme["text_muted"])
        self.btn_device.configure(fg_color="transparent", text_color=self.theme["text_muted"])
        self.btn_settings.configure(fg_color="transparent", text_color=self.theme["text_muted"])
        if hasattr(self, "btn_about"):
             self.btn_about.configure(fg_color="transparent", text_color=self.theme["text_muted"])

        # Set active button style
        active_color = self.theme["input_border"]
        active_text = self.theme["text"]
        if name == "home": self.btn_home.configure(fg_color=active_color, text_color=active_text)
        elif name == "power": self.btn_power.configure(fg_color=active_color, text_color=active_text)
        elif name == "device": self.btn_device.configure(fg_color=active_color, text_color=active_text)
        elif name == "settings": self.btn_settings.configure(fg_color=active_color, text_color=active_text)
        elif name == "about" and hasattr(self, "btn_about"): self.btn_about.configure(fg_color=active_color, text_color=active_text)

        self.frames[name].grid(row=0, column=1, sticky="nsew")

    # --- BRIDGE METHODS FOR COMPONENTS ---
    
    def toggle_engine(self):
        if self.engine.running:
            self.stop_engine()
        else:
            self.start_engine()

    def start_engine(self):
        if not self.config.get("email") or not self.config.get("password") or not self.config.get("ip"):
            self.select_frame("settings")
            return
        
        # Tell Home Frame to sync latest state
        self.frame_home.sync_engine_state()
        
        
        if not self.engine.running:
            self.status_indicator.configure(text="ENGINE ACTIVE", text_color=self.theme["success"])
            # Danger button usually needs white text regardless of theme, but let's stick to theme defined 'bg' or specific override
            # Actually for Danger (Red), White text is standard. 'bg' in dark mode is black. Black on Red is low contrast.
            # 'bg' in light mode is white. White on Red is good. 
            # So for Dark mode, 'bg' (black) on 'danger' (red) is bad. 
            # Let's use definitive White for Danger buttons always.
            self.btn_toggle_engine.configure(text="STOP ENGINE", fg_color=self.theme["danger"], hover_color=self.theme["danger_hover"], text_color="#FFFFFF")
            threading.Thread(target=self.engine.start, daemon=True).start()

    def stop_engine(self):
        self.engine.stop()

    def on_engine_stopped(self):
        def update_ui():
            if hasattr(self, 'status_indicator') and self.status_indicator.winfo_exists():
                 self.status_indicator.configure(text="ENGINE OFF", text_color=self.theme["danger"])
            if hasattr(self, 'btn_toggle_engine') and self.btn_toggle_engine.winfo_exists():
                 # Update text color dynamically based on state context if needed, but here we revert to 'Start' which is Success
                 btn_text_col = self.theme.get("btn_text_on_primary", self.theme["bg"])
                 # Reset to ACCENT color when stopped, so it matches the theme
                 self.btn_toggle_engine.configure(text="START ENGINE", fg_color=self.theme["accent"], hover_color=self.theme["accent_hover"], text_color=btn_text_col)
        self.after(0, update_ui)

    def update_power_status(self, text, color):
        if hasattr(self, 'frame_power') and self.frame_power.winfo_exists():
            self.frame_power.update_status(text, color)
            
    def on_device_state_change(self, is_on):
        """Update UI based on device state (ON/OFF)"""
        if is_on is None: return
        if hasattr(self, 'frame_power') and self.frame_power.winfo_exists():
            self.frame_power.update_led_state(is_on)

    # Scheduler Callbacks
    def get_scheduler_enabled(self):
        return self.scheduler_state.get("enabled", False)
    
    def get_scheduler_time(self):
        return self.scheduler_state.get("time", "")
    
    def get_scheduler_action(self):
        return self.scheduler_state.get("action", "")
    
    def update_scheduler_log(self, text, color):
        if hasattr(self, 'frame_power') and self.frame_power.winfo_exists():
            self.frame_power.update_schedule_log(text, color)

    def scheduler_trigger(self, action):
        if action == "Turn ON": self.hardware.quick_command('on')
        elif action == "Turn OFF": self.hardware.quick_command('off')
        elif action == "Start Current Effect": self.after(0, self.start_engine)

if __name__ == "__main__":
    app = TapoStudio()
    app.mainloop()
