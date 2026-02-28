import customtkinter as ctk
import json
from ui.theme.icons import Icons

class DeviceFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        self.app = app
        super().__init__(parent, corner_radius=0, fg_color=self.app.theme["bg"])
        self.app = app
        self.build_ui()

    def build_ui(self):
        ctk.CTkLabel(self, text="Device Management", font=("Segoe UI", 24, "bold"), text_color=self.app.theme["text"]).pack(pady=(40, 20), anchor="w", padx=40)
        
        # Actions Card
        card1 = ctk.CTkFrame(self, fg_color=self.app.theme["card"], corner_radius=15)
        card1.pack(pady=10, padx=40, fill="x", ipadx=20, ipady=20)
        ctk.CTkLabel(card1, text=f"{Icons.SETTINGS}  Device Actions", font=("Segoe UI", 16, "bold"), text_color=self.app.theme["text"]).pack(anchor="w", padx=20, pady=(20, 15))
        
        btn_row = ctk.CTkFrame(card1, fg_color="transparent")
        btn_row.pack(anchor="w", padx=20)
        
        ctk.CTkButton(btn_row, text=f"{Icons.POWER}  Reboot Device", fg_color=self.app.theme["input_border"], hover_color=self.app.theme["input_hover"], text_color=self.app.theme["text"], font=("Segoe UI", 13, "bold"), height=40, corner_radius=8, command=lambda: self.app.hardware.quick_command('reboot')).pack(side="left", padx=(0, 15))
        ctk.CTkButton(btn_row, text=f"{Icons.TRASH}  Factory Reset", fg_color=self.app.theme["danger"], hover_color=self.app.theme["danger_hover"], text_color="#FFFFFF", font=("Segoe UI", 13, "bold"), height=40, corner_radius=8, command=lambda: self.app.hardware.quick_command('reset')).pack(side="left")
        
        self.action_status = ctk.CTkLabel(card1, text="", text_color=self.app.theme["text_muted"], font=("Segoe UI", 12))
        self.action_status.pack(anchor="w", padx=20, pady=(15, 5))

        # Info Card
        card2 = ctk.CTkFrame(self, fg_color=self.app.theme["card"], corner_radius=15)
        card2.pack(pady=20, padx=40, fill="both", expand=True, ipadx=20, ipady=20)
        ctk.CTkLabel(card2, text=f"{Icons.CHIP}  Device Information", font=("Segoe UI", 16, "bold"), text_color=self.app.theme["text"]).pack(anchor="w", padx=20, pady=(20, 15))

        btn_row2 = ctk.CTkFrame(card2, fg_color="transparent")
        btn_row2.pack(anchor="w", padx=20, pady=(0, 15))
        
        ctk.CTkButton(btn_row2, text=f"{Icons.INFO}  Get Device Info", fg_color=self.app.theme["accent"], hover_color=self.app.theme["accent_hover"], text_color=self.app.theme["bg"], font=("Segoe UI", 13, "bold"), height=40, corner_radius=8, command=self.fetch_info).pack(side="left", padx=(0, 15))
        ctk.CTkButton(btn_row2, text=f"{Icons.USAGE}  Get Device Usage", fg_color=self.app.theme["accent"], hover_color=self.app.theme["accent_hover"], text_color=self.app.theme["bg"], font=("Segoe UI", 13, "bold"), height=40, corner_radius=8, command=self.fetch_usage).pack(side="left")

        # Create Grid for Data Display instead of Textbox
        self.data_grid = ctk.CTkScrollableFrame(card2, fg_color="transparent", label_text="")
        self.data_grid.pack(fill="both", expand=True, padx=20, pady=(0, 10))

    def update_action_status(self, text, status_type):
        color = self.app.theme.get(status_type, self.app.theme["text"])
        if status_type == "warning": color = "#F59E0B"
        self.after(0, lambda: self.action_status.configure(text=text, text_color=color))

    def format_usage_value(self, key, value):
        if "time" in key.lower() or "duration" in key.lower():
            try:
                minutes = int(value)
                if minutes < 60: return f"{minutes} mins"
                hours = minutes // 60
                mins = minutes % 60
                return f"{hours} hrs {mins} mins"
            except: pass
        
        if "power" in key.lower() or "usage" in key.lower():
            try:
                # Assuming API returns milli-watt/watt
                val = float(value)
                if val > 1000: return f"{val/1000:.2f} kW"
                return f"{val} W"
            except: pass
            
        return str(value)

    def flatten_data(self, d, parent_key='', sep=' '):
        items = []
        if isinstance(d, dict):
            for k, v in d.items():
                if k.startswith('_'): continue
                new_key = f"{parent_key}{sep}{k}" if parent_key else k
                if isinstance(v, (dict, list)) or hasattr(v, '__dict__'):
                    items.extend(self.flatten_data(v, new_key, sep=sep).items())
                else:
                    items.append((new_key, v))
        elif isinstance(d, list):
            for i, v in enumerate(d):
                 new_key = f"{parent_key}{sep}{i+1}" if parent_key else f"{parent_key} #{i+1}"
                 if isinstance(v, (dict, list)) or hasattr(v, '__dict__'):
                     items.extend(self.flatten_data(v, new_key, sep=sep).items())
                 else:
                     items.append((new_key, v))
        elif hasattr(d, '__dict__'):
            # It's an object, flatten its attributes
            for k, v in d.__dict__.items():
                if k.startswith('_'): continue
                new_key = f"{parent_key}{sep}{k}" if parent_key else k
                if hasattr(v, '__dict__') or isinstance(v, (dict, list)):
                     items.extend(self.flatten_data(v, new_key, sep=sep).items())
                else:
                    items.append((new_key, v))
        else:
            # Base case if passed a primitive directly
            return {parent_key: d}
            
        return dict(items)

    def display_simple_data(self, data, error):
        # Safety check if widget is destroyed
        if not self.winfo_exists() or not self.data_grid.winfo_exists():
            return

        # Clear existing widgets
        for widget in self.data_grid.winfo_children():
            widget.destroy()
            
        if error:
            ctk.CTkLabel(self.data_grid, text=f"Error: {error}", text_color=self.app.theme["danger"], font=("Segoe UI", 13)).pack(pady=10)
            return

        # Flatten and format data
        display_items = {}
        try:
            # First try direct dict conversion 
            if hasattr(data, "to_dict"):
                display_items = self.flatten_data(data.to_dict())
            elif isinstance(data, dict):
                display_items = self.flatten_data(data)
            else:
                # Try flattening object attributes directly
                display_items = self.flatten_data(data)
                if not display_items: # Fallback to raw string if flat fails
                     display_items = {"Raw Response": str(data)}
        except Exception as e:
            display_items = {"Error Parsing Data": str(e), "Raw Data": str(data)}
            
        # Display
        row_idx = 0
        for key, value in display_items.items():
            if not isinstance(value, (str, int, float, bool)): continue
            
            # Format Key
            clean_key = key.replace("_", " ").title()
            
            # Format Value
            clean_value = self.format_usage_value(key, value)
            
            row_frame = ctk.CTkFrame(self.data_grid, fg_color="transparent")
            row_frame.pack(fill="x", pady=2)
            
            ctk.CTkLabel(row_frame, text=clean_key + ":", font=("Segoe UI", 12, "bold"), text_color=self.app.theme["text_muted"], width=200, anchor="w").pack(side="left", padx=10)
            ctk.CTkLabel(row_frame, text=clean_value, font=("Consolas", 12), text_color=self.app.theme["text"], anchor="w").pack(side="left", padx=10)
            
            row_idx += 1

    def fetch_info(self):
        for widget in self.data_grid.winfo_children(): widget.destroy()
        ctk.CTkLabel(self.data_grid, text="Fetching device info...", text_color=self.app.theme["text_muted"]).pack(pady=20)
        self.app.hardware.fetch_data('info', lambda d, e: self.after(0, lambda: self.display_simple_data(d, e)))

    def fetch_usage(self):
        for widget in self.data_grid.winfo_children(): widget.destroy()
        ctk.CTkLabel(self.data_grid, text="Fetching device usage...", text_color=self.app.theme["text_muted"]).pack(pady=20)
        self.app.hardware.fetch_data('usage', lambda d, e: self.after(0, lambda: self.display_simple_data(d, e)))
