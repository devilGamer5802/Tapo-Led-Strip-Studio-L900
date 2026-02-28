import asyncio
import threading
import math
import colorsys
import json
import os
import time
import datetime
import customtkinter as ctk
from tapo import ApiClient

CONFIG_FILE = "tapo_studio_config.json"

class TapoStudio(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Tapo Studio v1.0.3 - Bulletproof Engine")
        self.geometry("900x750")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.running = False
        self.state_changed = False 
        self.loop = None
        self.custom_palette = []
        self.current_effect = ""
        self.config = self.load_config()

        # --- SIDEBAR LAYOUT ---
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(5, weight=1)

        ctk.CTkLabel(self.sidebar, text="TAPO STUDIO", font=("Segoe UI Black", 22)).pack(pady=(25, 5))
        ctk.CTkLabel(self.sidebar, text="v1.0.3 - Stable", font=("Arial", 11), text_color="#27ae60").pack(pady=(0, 25))

        self.btn_home = ctk.CTkButton(self.sidebar, text="🎨 Studio Control", height=40, anchor="w", fg_color="transparent", command=lambda: self.select_frame("home"))
        self.btn_home.pack(pady=5, padx=15, fill="x")

        self.btn_power = ctk.CTkButton(self.sidebar, text="⏰ Power & Automations", height=40, anchor="w", fg_color="transparent", command=lambda: self.select_frame("power"))
        self.btn_power.pack(pady=5, padx=15, fill="x")

        self.btn_settings = ctk.CTkButton(self.sidebar, text="⚙️ Settings", height=40, anchor="w", fg_color="transparent", command=lambda: self.select_frame("settings"))
        self.btn_settings.pack(pady=5, padx=15, fill="x")

        self.status_indicator = ctk.CTkLabel(self.sidebar, text="● ENGINE OFF", text_color="#e74c3c", font=("Arial", 14, "bold"))
        self.status_indicator.pack(side="bottom", pady=20)

        # --- MAIN FRAMES ---
        self.frame_home = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.frame_power = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.frame_settings = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")

        self.build_settings_ui()
        self.build_power_ui()
        self.build_home_ui()

        self.select_frame("home")
        threading.Thread(target=self.scheduler_loop, daemon=True).start()

    def select_frame(self, name):
        self.frame_home.grid_forget()
        self.frame_power.grid_forget()
        self.frame_settings.grid_forget()
        
        self.btn_home.configure(fg_color=("gray75", "gray25") if name == "home" else "transparent")
        self.btn_power.configure(fg_color=("gray75", "gray25") if name == "power" else "transparent")
        self.btn_settings.configure(fg_color=("gray75", "gray25") if name == "settings" else "transparent")

        if name == "home": self.frame_home.grid(row=0, column=1, sticky="nsew")
        elif name == "power": self.frame_power.grid(row=0, column=1, sticky="nsew")
        elif name == "settings": self.frame_settings.grid(row=0, column=1, sticky="nsew")

    # ==========================================
    #             SETTINGS UI
    # ==========================================
    def build_settings_ui(self):
        ctk.CTkLabel(self.frame_settings, text="Hardware Configuration", font=("Arial", 24, "bold")).pack(pady=30)
        card = ctk.CTkFrame(self.frame_settings)
        card.pack(pady=10, padx=40, fill="x", ipadx=20, ipady=20)

        ctk.CTkLabel(card, text="Tapo Account Email", font=("Arial", 12, "bold")).pack(anchor="w", padx=20, pady=(20, 0))
        self.email_entry = ctk.CTkEntry(card, width=300)
        self.email_entry.insert(0, self.config.get("email", ""))
        self.email_entry.pack(anchor="w", padx=20, pady=(0, 15))

        ctk.CTkLabel(card, text="Tapo Password", font=("Arial", 12, "bold")).pack(anchor="w", padx=20)
        self.pass_entry = ctk.CTkEntry(card, show="*", width=300)
        self.pass_entry.insert(0, self.config.get("password", ""))
        self.pass_entry.pack(anchor="w", padx=20, pady=(0, 15))

        ctk.CTkLabel(card, text="Device IP Address", font=("Arial", 12, "bold")).pack(anchor="w", padx=20)
        self.ip_entry = ctk.CTkEntry(card, width=300)
        self.ip_entry.insert(0, self.config.get("ip", ""))
        self.ip_entry.pack(anchor="w", padx=20, pady=(0, 20))

        ctk.CTkButton(card, text="Save Settings", command=self.save_config_ui).pack(anchor="w", padx=20)
        self.settings_status = ctk.CTkLabel(card, text="", text_color="green")
        self.settings_status.pack(anchor="w", padx=20, pady=5)

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r") as f: return json.load(f)
            except: pass
        return {"email": "", "password": "", "ip": ""}

    def save_config_ui(self):
        self.config = {"email": self.email_entry.get().strip(), "password": self.pass_entry.get().strip(), "ip": self.ip_entry.get().strip()}
        with open(CONFIG_FILE, "w") as f: json.dump(self.config, f)
        self.settings_status.configure(text="Saved successfully!")
        self.after(3000, lambda: self.settings_status.configure(text=""))

    # ==========================================
    #             STUDIO / EFFECTS UI
    # ==========================================
    def build_home_ui(self):
        top_row = ctk.CTkFrame(self.frame_home, fg_color="transparent")
        top_row.pack(fill="x", padx=20, pady=(20, 0))
        
        ctk.CTkButton(top_row, text="▶ START ENGINE", fg_color="#27ae60", hover_color="#2ecc71", font=("Arial", 14, "bold"), height=40, command=self.start_engine).pack(side="left", padx=(0, 10))
        ctk.CTkButton(top_row, text="⏹ STOP ENGINE", fg_color="#c0392b", hover_color="#e74c3c", font=("Arial", 14, "bold"), height=40, command=self.stop_engine).pack(side="left")

        content_grid = ctk.CTkFrame(self.frame_home, fg_color="transparent")
        content_grid.pack(fill="both", expand=True, padx=20, pady=20)
        content_grid.columnconfigure(0, weight=1)
        content_grid.columnconfigure(1, weight=1)

        # --- LEFT: LIVE COLOR CONFIGURATOR ---
        color_card = ctk.CTkFrame(content_grid)
        color_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        ctk.CTkLabel(color_card, text="Live Color Mixer", font=("Arial", 18, "bold")).pack(pady=(15, 5))
        
        preview_row = ctk.CTkFrame(color_card, fg_color="transparent")
        preview_row.pack(pady=10)
        self.preview_box = ctk.CTkFrame(preview_row, width=70, height=70, corner_radius=35) 
        self.preview_box.pack(side="left", padx=10)
        self.hex_label = ctk.CTkLabel(preview_row, text="#FFFFFF", font=("Consolas", 22, "bold"))
        self.hex_label.pack(side="left", padx=10)

        self.h_label = ctk.CTkLabel(color_card, text="Color Wheel (Hue):", font=("Arial", 12, "bold"))
        self.h_label.pack(anchor="w", padx=20, pady=(15, 0))
        self.h_slider = ctk.CTkSlider(color_card, from_=0, to=360, command=self.trigger_sync)
        self.h_slider.set(240)
        self.h_slider.pack(fill="x", padx=20, pady=5)

        self.s_label = ctk.CTkLabel(color_card, text="Richness (Saturation):", font=("Arial", 12, "bold"))
        self.s_label.pack(anchor="w", padx=20, pady=(10, 0))
        self.s_slider = ctk.CTkSlider(color_card, from_=1, to=100, command=self.trigger_sync)
        self.s_slider.set(100)
        self.s_slider.pack(fill="x", padx=20, pady=5)

        self.l_label = ctk.CTkLabel(color_card, text="Light Intensity (Brightness):", font=("Arial", 12, "bold"))
        self.l_label.pack(anchor="w", padx=20, pady=(10, 0))
        self.l_slider = ctk.CTkSlider(color_card, from_=1, to=100, command=self.trigger_sync)
        self.l_slider.set(80)
        self.l_slider.pack(fill="x", padx=20, pady=(5, 20))

        # --- RIGHT: EFFECTS & PALETTE ---
        fx_card = ctk.CTkFrame(content_grid)
        fx_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        ctk.CTkLabel(fx_card, text="Dynamic Lighting Engine", font=("Arial", 18, "bold")).pack(pady=(15, 5))
        
        self.effects = ["1. Static Solid Color", "2. Breathing (Soft Pulse)", "3. Smooth Fade (Multi-Color)", "4. Flash/Strobe", "5. Gentle Ambient Pulse", "6. Step Jump (Multi-Color)", "7. Ant Esports Sync (Multi)"]
        self.effect_var = ctk.StringVar(value=self.effects[0])
        self.effect_menu = ctk.CTkOptionMenu(fx_card, values=self.effects, variable=self.effect_var, width=250, command=self.on_effect_change)
        self.effect_menu.pack(pady=10)

        # Dynamic Speed Frame
        self.speed_frame = ctk.CTkFrame(fx_card, fg_color="transparent")
        ctk.CTkLabel(self.speed_frame, text="Animation Speed Multiplier", font=("Arial", 12, "bold")).pack(anchor="w", pady=(10, 0))
        self.speed_slider = ctk.CTkSlider(self.speed_frame, from_=0.1, to=3.0, command=self.trigger_sync)
        self.speed_slider.set(1.0)
        self.speed_slider.pack(fill="x", pady=5)

        # Dynamic Palette Frame
        self.palette_frame = ctk.CTkFrame(fx_card, fg_color=("gray85", "gray20"))
        ctk.CTkLabel(self.palette_frame, text="Custom Multi-Color Sequence", font=("Arial", 12, "bold")).pack(pady=(10, 0))
        
        btn_row = ctk.CTkFrame(self.palette_frame, fg_color="transparent")
        btn_row.pack(pady=10)
        ctk.CTkButton(btn_row, text="+ Add Current View", width=120, command=self.add_to_palette).pack(side="left", padx=5)
        ctk.CTkButton(btn_row, text="Clear List", width=80, fg_color="#c0392b", command=self.clear_palette).pack(side="left", padx=5)
        
        self.palette_lbl = ctk.CTkLabel(self.palette_frame, text="Sequence: Engine Auto-Schema", font=("Arial", 11, "italic"))
        self.palette_lbl.pack(pady=(0, 10))

        self.update_preview()
        self.on_effect_change(self.effect_var.get())

    # ==========================================
    #             POWER UI
    # ==========================================
    def build_power_ui(self):
        ctk.CTkLabel(self.frame_power, text="Power & Automations", font=("Arial", 24, "bold")).pack(pady=30)
        
        card1 = ctk.CTkFrame(self.frame_power)
        card1.pack(pady=10, padx=40, fill="x", ipadx=20, ipady=20)
        ctk.CTkLabel(card1, text="Direct Hardware Control", font=("Arial", 16, "bold")).pack(anchor="w", padx=20, pady=(20, 10))
        
        btn_row = ctk.CTkFrame(card1, fg_color="transparent")
        btn_row.pack(anchor="w", padx=20)
        ctk.CTkButton(btn_row, text="💡 Turn Strip ON", fg_color="#27ae60", command=lambda: self.quick_command('on')).pack(side="left", padx=(0, 10))
        ctk.CTkButton(btn_row, text="🌙 Turn Strip OFF", fg_color="#2c3e50", command=lambda: self.quick_command('off')).pack(side="left")
        self.power_status = ctk.CTkLabel(card1, text="", text_color="gray")
        self.power_status.pack(anchor="w", padx=20, pady=5)

        card2 = ctk.CTkFrame(self.frame_power)
        card2.pack(pady=10, padx=40, fill="x", ipadx=20, ipady=20)
        ctk.CTkLabel(card2, text="Clock Scheduler", font=("Arial", 16, "bold")).pack(anchor="w", padx=20, pady=(20, 5))

        ctk.CTkLabel(card2, text="Target Time (HH:MM 24hr format):").pack(anchor="w", padx=20)
        self.time_entry = ctk.CTkEntry(card2, placeholder_text="19:00")
        self.time_entry.insert(0, "19:00")
        self.time_entry.pack(anchor="w", padx=20, pady=5)

        ctk.CTkLabel(card2, text="Action Event:").pack(anchor="w", padx=20, pady=(10, 0))
        self.schedule_action = ctk.CTkOptionMenu(card2, values=["Turn ON", "Turn OFF", "Start Current Effect"])
        self.schedule_action.pack(anchor="w", padx=20, pady=5)

        self.schedule_enabled = ctk.CTkSwitch(card2, text="Enable Background Timer", progress_color="#27ae60")
        self.schedule_enabled.pack(anchor="w", padx=20, pady=15)
        self.schedule_log = ctk.CTkLabel(card2, text="Timer is offline.", text_color="gray")
        self.schedule_log.pack(anchor="w", padx=20, pady=(0, 20))

    # ==========================================
    #             SMART UI HELPERS
    # ==========================================
    def get_color_name(self, h, s):
        if s < 15: return "White / Frost"
        if h < 15 or h >= 345: return "Vivid Red"
        elif h < 45: return "Sunset Orange"
        elif h < 75: return "Lemon Yellow"
        elif h < 165: return "Neon Green"
        elif h < 210: return "Ice Cyan"
        elif h < 285: return "Deep Blue"
        else: return "Cyberpunk Pink"

    def trigger_sync(self, *_):
        self.state_changed = True
        self.update_preview()

    def update_preview(self):
        h, s, v = int(self.h_slider.get()), int(self.s_slider.get()), int(self.l_slider.get())
        name = self.get_color_name(h, s)
        self.h_label.configure(text=f"Color Wheel (Hue): {h}° — {name}")
        self.s_label.configure(text=f"Richness (Saturation): {s}%")
        self.l_label.configure(text=f"Light Intensity (Brightness): {v}%")

        r, g, b = colorsys.hsv_to_rgb(h/360.0, s/100.0, v/100.0)
        hex_code = f"#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}".upper()
        self.preview_box.configure(fg_color=hex_code)
        self.hex_label.configure(text=hex_code)

    def on_effect_change(self, choice):
        # Prevent double-triggering
        if getattr(self, "current_effect", "") == choice: return
        self.current_effect = choice
        self.state_changed = True
        
        # Unpack dynamic UI
        self.speed_frame.pack_forget()
        self.palette_frame.pack_forget()

        # Apply Auto-Schemas
        if "Static" in choice:
            self.h_slider.set(280); self.s_slider.set(100); self.l_slider.set(80)
        elif "Breathing" in choice:
            self.h_slider.set(180); self.s_slider.set(100); self.l_slider.set(80)
        elif "Flash" in choice:
            self.h_slider.set(0); self.s_slider.set(100); self.l_slider.set(100)
        
        self.clear_palette()

        # Repack dynamic UI based on mode
        if "Static" not in choice:
            self.speed_frame.pack(fill="x", padx=20, pady=5)
        if "(Multi)" in choice:
            self.palette_frame.pack(fill="x", padx=20, pady=10)
            
        self.update_preview()

    def add_to_palette(self):
        self.state_changed = True
        self.custom_palette.append((int(self.h_slider.get()), int(self.s_slider.get()), int(self.l_slider.get())))
        self.palette_lbl.configure(text=f"Sequence: {len(self.custom_palette)} Custom Colors Loaded")

    def clear_palette(self):
        self.state_changed = True
        self.custom_palette.clear()
        self.palette_lbl.configure(text="Sequence: Engine Auto-Schema")

    # ==========================================
    #             HARDWARE THREADS
    # ==========================================
    def quick_command(self, action):
        if not self.config.get("email"): return
        self.power_status.configure(text="Sending override...", text_color="yellow")
        threading.Thread(target=self._async_quick, args=(action,), daemon=True).start()

    def _async_quick(self, action):
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self._execute_quick(action))
            self.power_status.configure(text=f"Override Success!", text_color="green")
        except Exception as e:
            self.power_status.configure(text=f"Failed: {e}", text_color="red")

    async def _execute_quick(self, action):
        client = ApiClient(self.config["email"], self.config["password"])
        device = await client.l900(self.config["ip"])
        if action == 'on': await device.on()
        elif action == 'off': 
            self.running = False
            self.status_indicator.configure(text="● ENGINE OFF", text_color="#e74c3c")
            await device.off()

    def scheduler_loop(self):
        last_triggered = ""
        while True:
            if hasattr(self, 'schedule_enabled') and self.schedule_enabled.get() == 1:
                now = datetime.datetime.now().strftime("%H:%M")
                target = self.time_entry.get().strip()
                if now == target and now != last_triggered:
                    last_triggered = now
                    action = self.schedule_action.get()
                    self.schedule_log.configure(text=f"Timer Triggered at {now}!", text_color="#2ecc71")
                    if action == "Turn ON": self.quick_command('on')
                    elif action == "Turn OFF": self.quick_command('off')
                    elif action == "Start Current Effect": self.start_engine()
                else:
                    self.schedule_log.configure(text=f"Waiting for {target}...", text_color="gray")
            time.sleep(10)

    # ==========================================
    #      SMART CACHE HARDWARE OPTIMIZATION
    # ==========================================
    async def apply_color(self, device, h, s, b):
        """Strict integer conversion to prevent Tapo API crashes"""
        h = int(h)
        s = int(max(1, min(100, s))) # Saturation must be 1-100
        b = int(max(1, min(100, b))) # Brightness must be 1-100
        
        try:
            if getattr(self, "last_h", -1) != h or getattr(self, "last_s", -1) != s:
                await device.set_hue_saturation(h, s)
                self.last_h = h
                self.last_s = s
            
            if getattr(self, "last_b", -1) != b:
                await device.set_brightness(b)
                self.last_b = b
        except Exception as e:
            raise e

    async def smart_sleep(self, duration):
        """Breaks sleep instantly if a slider is moved"""
        intervals = max(1, int(duration / 0.05))
        for _ in range(intervals):
            if not self.running or self.state_changed: break
            await asyncio.sleep(0.05)

    # ==========================================
    #             INSTANT SYNC ENGINE
    # ==========================================
    def start_engine(self):
        if not self.config.get("email") or not self.config.get("ip"):
            self.select_frame("settings")
            return
        if not self.running:
            self.running = True
            self.status_indicator.configure(text="● ENGINE ACTIVE", text_color="#2ecc71")
            threading.Thread(target=self.run_asyncio_loop, daemon=True).start()

    def stop_engine(self):
        self.running = False
        self.status_indicator.configure(text="● ENGINE OFF", text_color="#e74c3c")

    def run_asyncio_loop(self):
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        self.loop.run_until_complete(self.engine_core())

    async def engine_core(self):
        try:
            client = ApiClient(self.config["email"], self.config["password"])
            device = await client.l900(self.config["ip"])
            await device.on()
            
            self.last_h, self.last_s, self.last_b = -1, -1, -1
            step = 0

            while self.running:
                if self.state_changed:
                    self.state_changed = False

                mode = self.effect_var.get()
                speed = self.speed_slider.get()
                live_h, live_s, live_b = int(self.h_slider.get()), int(self.s_slider.get()), int(self.l_slider.get())
                
                # Fetch Custom Palette OR load the Auto-Schema
                if self.custom_palette and len(self.custom_palette) > 1:
                    palette = self.custom_palette
                else:
                    if "Smooth Fade" in mode: palette = [(0,100,live_b), (60,100,live_b), (120,100,live_b), (180,100,live_b), (240,100,live_b), (300,100,live_b)] 
                    elif "Ant Esports" in mode: palette = [(0,100,live_b), (240,100,live_b), (120,100,live_b), (300,100,live_b), (180,100,live_b), (90,100,live_b), (0,1,live_b)]
                    elif "Step Jump" in mode: palette = [(0,100,live_b), (120,100,live_b), (240,100,live_b)]
                    else: palette = []

                # --- EFFECT LOGIC ---
                if "1. Static" in mode:
                    await self.apply_color(device, live_h, live_s, live_b)
                    await self.smart_sleep(1.0) 

                elif "2. Breathing" in mode:
                    b = 5 + (live_b - 5) * ((math.sin(step * speed * 0.05) + 1) / 2)
                    await self.apply_color(device, live_h, live_s, b)
                    step += 1
                    await self.smart_sleep(0.05) 

                elif "3. Smooth Fade" in mode:
                    idx = int((step * speed * 0.05) % len(palette))
                    next_idx = (idx + 1) % len(palette)
                    fraction = (step * speed * 0.05) % 1
                    h1, s1, b1 = palette[idx]
                    h2, s2, b2 = palette[next_idx]
                    
                    dist = (h2 - h1 + 180) % 360 - 180
                    curr_h = (h1 + dist * fraction) % 360
                    curr_s = s1 + (s2 - s1) * fraction
                    curr_b = b1 + (b2 - b1) * fraction
                    
                    await self.apply_color(device, curr_h, curr_s, curr_b)
                    step += 1
                    await self.smart_sleep(0.08)

                elif "4. Flash" in mode:
                    await self.apply_color(device, live_h, live_s, live_b)
                    await self.smart_sleep(0.1 / speed)
                    await self.apply_color(device, live_h, live_s, 5) 
                    await self.smart_sleep(0.1 / speed)

                elif "5. Pulse" in mode:
                    b = (live_b * 0.4) + (live_b - (live_b * 0.4)) * ((math.sin(step * speed * 0.04) + 1) / 2)
                    await self.apply_color(device, live_h, live_s, b)
                    step += 1
                    await self.smart_sleep(0.05)

                elif "6. Step Jump" in mode:
                    for h, s, b in palette:
                        if not self.running or self.state_changed: break
                        await self.apply_color(device, h, s, b)
                        await self.smart_sleep(3.0 / speed)

                elif "7. Ant Esports" in mode:
                    for i in range(len(palette)):
                        if not self.running or self.state_changed: break
                        h1, s1, b1 = palette[i]
                        h2, s2, b2 = palette[(i + 1) % len(palette)]
                        
                        for step_val in range(1, 6):
                            if not self.running or self.state_changed: break
                            fraction = step_val / 5.0
                            dist = (h2 - h1 + 180) % 360 - 180
                            curr_h = (h1 + dist * fraction) % 360
                            curr_s = s1 + (s2 - s1) * fraction
                            curr_b = b1 + (b2 - b1) * fraction
                            
                            await self.apply_color(device, curr_h, curr_s, curr_b)
                            await self.smart_sleep(0.05)
                            
                        if not self.running or self.state_changed: break
                        await self.apply_color(device, h2, s2, b2)
                        await self.smart_sleep(3.5 / speed)
                else:
                    # Failsafe if mode string isn't matched so the CPU doesn't lock
                    await asyncio.sleep(0.1)

        except Exception as e:
            self.status_indicator.configure(text="● NETWORK ERROR", text_color="red")
            print(f"Engine Crash: {e}")
            self.running = False

if __name__ == "__main__":
    app = TapoStudio()
    app.mainloop()