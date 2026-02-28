import customtkinter as ctk
import colorsys
import threading
from ui.helpers import get_color_name, hsv_to_hex
from ui.theme.icons import Icons

class HomeFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        self.app = app
        super().__init__(parent, corner_radius=0, fg_color=self.app.theme["bg"])
        self.app = app
        self.build_ui()

    def build_ui(self):
        content_grid = ctk.CTkFrame(self, fg_color="transparent")
        content_grid.pack(fill="both", expand=True, padx=30, pady=30)
        content_grid.columnconfigure(0, weight=1)
        content_grid.columnconfigure(1, weight=1)

        # --- LEFT: LIVE COLOR CONFIGURATOR ---
        self.build_color_mixer(content_grid)

        # --- RIGHT: EFFECTS & PALETTE ---
        self.build_effects_panel(content_grid)

        # Initial Update based on Engine State (if running)
        self.restore_ui_state()
        
    def restore_ui_state(self):
        # Retrieve state from engine
        current_state = self.app.engine.ui_state
        
        # 1. Set Effect
        saved_effect = current_state.get('effect', "Static Solid")
        self.effect_var.set(saved_effect)
        
        # 2. Trigger UI update for effect (this sets defaults)
        self.on_effect_change(saved_effect)
        
        # 3. Overwrite defaults with actual saved values
        self.h_slider.set(current_state.get('h', 0))
        self.s_slider.set(current_state.get('s', 100))
        self.l_slider.set(current_state.get('v', 100))
        self.speed_slider.set(current_state.get('speed', 1.0))
        
        # Pulse/Breathing specific restoration
        if 'pulse_min' in current_state and hasattr(self, 'pulse_min_slider'):
             self.pulse_min_slider.set(current_state['pulse_min'])

        # Update labels/preview
        self.update_preview()
        
        # Restore Palette if needed
        saved_palette = current_state.get('palette', [])
        if saved_palette:
             self.app.custom_palette = saved_palette
             self.refresh_palette_ui()
             
        # Force sync to ensure UI matches Engine (overwriting any defaults set by on_effect_change)
        # Use after to allow UI to settle before syncing
        self.after(100, self.sync_engine_state)

    def build_color_mixer(self, parent):
        color_card = ctk.CTkFrame(parent, fg_color=self.app.theme["card"], corner_radius=15)
        color_card.grid(row=0, column=0, sticky="nsew", padx=(0, 15))
        ctk.CTkLabel(color_card, text=f"{Icons.PALETTE}  Colour Picker", font=("Segoe UI", 18, "bold"), text_color=self.app.theme["text"]).pack(pady=(25, 10))
        
        preview_row = ctk.CTkFrame(color_card, fg_color="transparent")
        preview_row.pack(pady=15)
        self.preview_box = ctk.CTkFrame(preview_row, width=80, height=80, corner_radius=40) 
        self.preview_box.pack(side="left", padx=15)
        self.hex_label = ctk.CTkLabel(preview_row, text="#FFFFFF", font=("Consolas", 24, "bold"), text_color=self.app.theme["text"])
        self.hex_label.pack(side="left", padx=15)

        self.h_label = ctk.CTkLabel(color_card, text="HUE:", font=("Segoe UI", 12, "bold"), text_color=self.app.theme["text_muted"])
        self.h_label.pack(anchor="w", padx=25, pady=(20, 0))
        self.h_slider = ctk.CTkSlider(color_card, from_=0, to=360, button_color=self.app.theme["accent"], progress_color=self.app.theme["accent"], command=self.trigger_sync)
        self.h_slider.set(240)
        self.h_slider.pack(fill="x", padx=25, pady=10)

        self.s_label = ctk.CTkLabel(color_card, text="Saturation:", font=("Segoe UI", 12, "bold"), text_color=self.app.theme["text_muted"])
        self.s_label.pack(anchor="w", padx=25, pady=(15, 0))
        self.s_slider = ctk.CTkSlider(color_card, from_=1, to=100, button_color=self.app.theme["accent"], progress_color=self.app.theme["accent"], command=self.trigger_sync)
        self.s_slider.set(100)
        self.s_slider.pack(fill="x", padx=25, pady=10)

        self.l_label = ctk.CTkLabel(color_card, text="Brightness:", font=("Segoe UI", 12, "bold"), text_color=self.app.theme["text_muted"])
        self.l_label.pack(anchor="w", padx=25, pady=(15, 0))
        self.l_slider = ctk.CTkSlider(color_card, from_=1, to=100, button_color=self.app.theme["accent"], progress_color=self.app.theme["accent"], command=self.trigger_sync)
        self.l_slider.set(80)
        self.l_slider.pack(fill="x", padx=25, pady=(10, 25))

    def build_effects_panel(self, parent):
        fx_card = ctk.CTkFrame(parent, fg_color=self.app.theme["card"], corner_radius=15)
        fx_card.grid(row=0, column=1, sticky="nsew", padx=(15, 0))
        ctk.CTkLabel(fx_card, text=f"{Icons.LIGHTBULB}  Effects", font=("Segoe UI", 18, "bold"), text_color=self.app.theme["text"]).pack(pady=(25, 10))
        
        self.effects = [
            "Static Solid", 
            "Breathing Pulse", 
            "Smooth Fade (Multi)", 
            "Strobe Flash", 
            "Ambient Pulse", 
            "Step Jump (Multi)", 
            "Custom Effect (Multi)",
            "RGB Spectrum Cycle"
        ]
        self.effect_var = ctk.StringVar(value=self.effects[0])
        self.effect_menu = ctk.CTkOptionMenu(fx_card, values=self.effects, variable=self.effect_var, width=280, height=35, fg_color=self.app.theme["input"], button_color=self.app.theme["input_border"], button_hover_color=self.app.theme["input_hover"], text_color=self.app.theme["text"], font=("Segoe UI", 13), command=self.on_effect_change)
        self.effect_menu.pack(pady=15)

        # Dynamic Speed Frame
        self.speed_frame = ctk.CTkFrame(fx_card, fg_color="transparent")
        
        self.speed_label_row = ctk.CTkFrame(self.speed_frame, fg_color="transparent")
        self.speed_label_row.pack(fill="x", pady=(15, 0))
        self.speed_title = ctk.CTkLabel(self.speed_label_row, text="Animation Speed", font=("Segoe UI", 12, "bold"), text_color=self.app.theme["text_muted"])
        self.speed_title.pack(side="left")
        self.speed_val_label = ctk.CTkLabel(self.speed_label_row, text="1.0x", font=("Consolas", 13, "bold"), text_color=self.app.theme["accent"])
        self.speed_val_label.pack(side="right")
        
        self.speed_slider = ctk.CTkSlider(self.speed_frame, from_=0.5, to=5.0, button_color=self.app.theme["accent"], progress_color=self.app.theme["accent"], command=self.trigger_sync)
        self.speed_slider.set(2.0)
        self.speed_slider.pack(fill="x", pady=10)

        # Pulse Specific Frame (Hidden by default)
        self.pulse_frame = ctk.CTkFrame(fx_card, fg_color="transparent")
        ctk.CTkLabel(self.pulse_frame, text="Pulse Brightness Range", font=("Segoe UI", 12, "bold"), text_color=self.app.theme["text_muted"]).pack(anchor="w", pady=(10, 0))
        self.pulse_min_slider = ctk.CTkSlider(self.pulse_frame, from_=0, to=100, button_color=self.app.theme["accent"], progress_color=self.app.theme["accent"], command=self.trigger_sync)
        self.pulse_min_slider.set(20)
        self.pulse_min_slider.pack(fill="x", pady=5)
        ctk.CTkLabel(self.pulse_frame, text="Min %", font=("Segoe UI", 10), text_color=self.app.theme["text_muted"]).pack(anchor="w")

        # Dynamic Palette Frame
        self.palette_frame = ctk.CTkFrame(fx_card, fg_color="transparent", corner_radius=10)
        ctk.CTkLabel(self.palette_frame, text=f"{Icons.PALETTE}  Custom Multi-Color Sequence", font=("Segoe UI", 12, "bold"), text_color=self.app.theme["text"]).pack(pady=(15, 10))
        
        # Color List Scrollable
        self.palette_list = ctk.CTkScrollableFrame(self.palette_frame, height=150, fg_color=self.app.theme["input"], label_text="Sequence Editor")
        self.palette_list.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Default Palettes for Visualization if user list is empty
        self.default_palettes = {
            "Smooth Fade (Multi)": [(0, 100, 100), (60, 100, 100), (120, 100, 100), (180, 100, 100), (240, 100, 100), (300, 100, 100)], # Rainbow
            "Step Jump (Multi)": [(0, 100, 100), (120, 100, 100), (240, 100, 100)], # RGB
            "Custom Effect (Multi)": [(0, 100, 100), (30, 100, 100), (200, 100, 100)],
            "RGB Spectrum Cycle": [(0, 100, 100), (60, 100, 100), (120, 100, 100), (180, 100, 100), (240, 100, 100), (300, 100, 100)]
        }
        
        # Tools
        btn_row = ctk.CTkFrame(self.palette_frame, fg_color="transparent")
        btn_row.pack(pady=10)
        ctk.CTkButton(btn_row, text=f"{Icons.ADD}  Add View", width=120, height=32, fg_color=self.app.theme["input_border"], hover_color=self.app.theme["input_hover"], text_color=self.app.theme["text"], font=("Segoe UI", 12), command=self.add_to_palette).pack(side="left", padx=5)
        # Clear is Danger -> White Text
        ctk.CTkButton(btn_row, text=f"{Icons.TRASH}  Clear", width=80, height=32, fg_color=self.app.theme["danger"], hover_color=self.app.theme["danger_hover"], text_color="#FFFFFF", font=("Segoe UI", 12), command=self.clear_palette).pack(side="left", padx=5)
        
    def trigger_sync(self, *_):
        # 1. Instant UI Feedback (Zero Lag)
        self.update_preview()
        
        # 2. Throttled Engine Sync (Prevents locking the thread)
        if hasattr(self, '_sync_timer') and self._sync_timer:
            self.after_cancel(self._sync_timer)
        self._sync_timer = self.after(100, self.sync_engine_state)

    def update_preview(self):
        h, s, v = int(self.h_slider.get()), int(self.s_slider.get()), int(self.l_slider.get())
        speed_val = round(self.speed_slider.get(), 1)
        
        # Format Speed based on context
        if "Pulse" in self.effect_var.get() or "Breathing" in self.effect_var.get():
             self.speed_val_label.configure(text=f"{speed_val}s")
        else:
             self.speed_val_label.configure(text=f"{speed_val}x")
        
        name = get_color_name(h, s)
        self.h_label.configure(text=f"HUE: {h}° — {name}")
        self.s_label.configure(text=f"Saturation: {s}%")
        self.l_label.configure(text=f"Brightness: {v}%")

        hex_code = hsv_to_hex(h, s, v)
        self.preview_box.configure(fg_color=hex_code)
        self.hex_label.configure(text=hex_code)

    def refresh_palette_ui(self):
        # Prevent crash if widget destroyed
        if not self.winfo_exists() or not self.palette_list.winfo_exists(): return
        
        for widget in self.palette_list.winfo_children(): widget.destroy()
        
        # Decide what to show: User colors OR Default colors for context
        display_palette = self.app.custom_palette
        is_default = False
        
        if not display_palette:
            current = self.effect_var.get()
            display_palette = self.default_palettes.get(current, [])
            is_default = True
            
        if is_default and display_palette:
            ctk.CTkLabel(self.palette_list, text="--- Default Pattern (Inactive) ---", font=("Segoe UI", 10, "italic"), text_color=self.app.theme["text_muted"]).pack(fill="x", pady=2)
            
        if not display_palette and not is_default:
            return

        for idx, color_data in enumerate(display_palette):
            # Support both (h,s,v) and (h,s,v,duration)
            if len(color_data) == 4: h,s,v,d = color_data
            else: h,s,v = color_data; d = 1000 # Default 1000ms
            
            row = ctk.CTkFrame(self.palette_list, fg_color="transparent")
            row.pack(fill="x", pady=2)
            
            # Color indicator
            color_hex = hsv_to_hex(h,s,v)
            ctk.CTkLabel(row, text="", width=20, height=20, fg_color=color_hex, corner_radius=5).pack(side="left", padx=5)
            
            # Text Info
            style_f = "italic" if is_default else "normal"
            ctk.CTkLabel(row, text=f"HSV: {h},{s},{v}", font=("Consolas", 11, style_f), text_color=self.app.theme["text"]).pack(side="left", padx=5)
            
            # Duration (Mock Editor)
            ctk.CTkLabel(row, text=f"{d}ms", font=("Consolas", 11, style_f), text_color=self.app.theme["text_muted"]).pack(side="left", padx=5)
    
    def on_effect_change(self, choice):
        if getattr(self, "current_effect", "") == choice: return
        self.current_effect = choice
        
        self.speed_frame.pack_forget()
        self.palette_frame.pack_forget()
        self.pulse_frame.pack_forget()

        if "Static" in choice: self.h_slider.set(280); self.s_slider.set(100); self.l_slider.set(80)
        elif "Breathing" in choice: self.h_slider.set(180); self.s_slider.set(100); self.l_slider.set(80)
        elif "Flash" in choice: self.h_slider.set(0); self.s_slider.set(100); self.l_slider.set(100)
        
        if "Static" not in choice: 
            self.speed_frame.pack(fill="x", padx=20, pady=5)
            
            # Dynamic Label for Pulse effects
            if "Pulse" in choice or "Breathing" in choice:
                 self.speed_title.configure(text="Cycle Duration (Seconds)")
                 self.speed_slider.configure(from_=0.5, to=10.0, number_of_steps=19) # 0.5s to 10s
                 self.speed_slider.set(2.0) # Reset to default 2s
                 
                 # Show Pulse Min/Max Controls
                 self.pulse_frame.pack(fill="x", padx=20, pady=10)
            else:
                 self.speed_title.configure(text="Animation Speed")
                 # number_of_steps needs to be non-zero for calculations in recent CTk versions if set
                 # Setting it to a large value simulates smooth behavior or removing it
                 self.speed_slider.configure(from_=0.5, to=5.0, number_of_steps=100) # Smooth-ish
                 self.speed_slider.set(2.0) # Reset or keep default? Let's reset to 2.0x as a safe default

        
        # Show palette for any multi-color effect (including "Multi-Color" and "Multi")
        if "Multi" in choice or "Cycle" in choice:
            self.palette_frame.pack(fill="x", padx=20, pady=10)
            self.refresh_palette_ui() # Refresh to show defaults if needed
            
        self.update_preview()
        self.sync_engine_state()
        
    def add_to_palette(self):
        if len(self.app.custom_palette) >= 20: return
        # Store as (h,s,v) to keep compatibility with engine for now, 
        # but I've added UI support for visualization. 
        # If I change to (h,s,v,d), I break engine. 
        # I'll stick to (h,s,v) but show default duration in UI.
        self.app.custom_palette.append((int(self.h_slider.get()), int(self.s_slider.get()), int(self.l_slider.get())))
        self.refresh_palette_ui()
        self.sync_engine_state()

    def clear_palette(self):
        self.app.custom_palette.clear()
        self.refresh_palette_ui()
        self.sync_engine_state()

    def sync_engine_state(self):
        if not self.winfo_exists(): return
        
        # Gather extra params for Pulse
        extra_data = {}
        if hasattr(self, 'pulse_min_slider') and self.pulse_min_slider.winfo_exists():
             extra_data['pulse_min'] = int(self.pulse_min_slider.get())

        self.app.engine.update_state(
            h=int(self.h_slider.get()),
            s=int(self.s_slider.get()),
            v=int(self.l_slider.get()),
            speed=self.speed_slider.get(),
            effect=self.effect_var.get(),
            palette=self.app.custom_palette.copy(),
            **extra_data
        )

