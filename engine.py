import asyncio
from tapo import ApiClient

# Import Effects
from effects.static import StaticEffect
from effects.breathing import BreathingEffect
from effects.smooth_fade import SmoothFadeEffect
from effects.flash import FlashEffect
from effects.pulse import PulseEffect
from effects.step_jump import StepJumpEffect
from effects.custom_effect_1 import CustomEffect1
from effects.color_cycle import ColorCycleEffect

class ColorCache:
    def __init__(self):
        self.last_h = -1
        self.last_s = -1
        self.last_b = -1

    async def apply(self, device, h, s, b):
        """Strict integer conversion to prevent Tapo API crashes"""
        h = int(h) % 360 # Ensure Hue is always 0-359
        s = int(max(1, min(100, s))) # Saturation must be 1-100
        b = int(max(1, min(100, b))) # Brightness must be 1-100
        
        try:
            if self.last_h != h or self.last_s != s:
                await device.set_hue_saturation(h, s)
                self.last_h = h
                self.last_s = s
            
            if self.last_b != b:
                await device.set_brightness(b)
                self.last_b = b
        except Exception as e:
            # Network drops happen, don't crash the whole engine
            print(f"Network/API Error applying color: {e}")
            self.reset() # Force resend on next tick

    def reset(self):
        self.last_h = -1
        self.last_s = -1
        self.last_b = -1


class StateManager:
    """Interface for the Effect to query current UI state safely"""
    def __init__(self, engine):
        self.engine = engine

    def is_running(self):
        return self.engine.running

    def has_effect_changed(self):
        return self.engine.effect_changed

    def has_settings_changed(self):
        return self.engine.settings_changed

    def acknowledge_settings_change(self):
        self.engine.settings_changed = False

    def get_palette(self):
        return self.engine.ui_state.get('palette', [])

    def get_current_hsv(self):
        return (
            self.engine.ui_state.get('h', 0),
            self.engine.ui_state.get('s', 100),
            self.engine.ui_state.get('v', 100)
        )
        
    def get_speed(self):
        return self.engine.ui_state.get('speed', 1.0)

    def get_pulse_min(self):
        return self.engine.ui_state.get('pulse_min', 1)

class TapoEngine:
    def __init__(self):
        self.running = False
        self.effect_changed = False
        self.settings_changed = False
        self.loop = None
        self.config = {}
        
        self.ui_state = {
            'h': 0, 's': 100, 'v': 100,
            'speed': 1.0,
            'effect': "Static",
            'palette': []
        }
        
        self.color_cache = ColorCache()
        self.state_manager = StateManager(self)
        self.on_stop_callback = None
        
        # Initialize effects map
        self.effects = {
            "Static Solid": StaticEffect(),
            "Breathing Pulse": BreathingEffect(),
            "Smooth Fade (Multi)": SmoothFadeEffect(),
            "Strobe Flash": FlashEffect(),
            "Ambient Pulse": PulseEffect(),
            "Step Jump (Multi)": StepJumpEffect(),
            "Custom Effect (Multi)": CustomEffect1(),
            "RGB Spectrum Cycle": ColorCycleEffect()
        }

    def set_config(self, config):
        self.config = config

    def update_state(self, h, s, v, speed, effect, palette, **kwargs):
        # Check if relevant state changed to trigger interrupts
        if self.ui_state.get('effect') != effect:
            self.effect_changed = True
        
        # Check if settings changed
        if (self.ui_state.get('speed') != speed or 
            self.ui_state.get('palette') != palette or
            self.ui_state.get('h') != h or
            self.ui_state.get('s') != s or
            self.ui_state.get('v') != v):
            self.settings_changed = True
            
        self.ui_state.update({
            'h': h, 's': s, 'v': v,
            'speed': speed,
            'effect': effect,
            'palette': palette
        })
        
        # Merge extra params from kwargs (like pulse_min)
        if kwargs:
             self.ui_state.update(kwargs)
             self.settings_changed = True

    def start(self):
        if self.running: return
        self.running = True
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        self.loop.run_until_complete(self._engine_loop())

    def stop(self):
        self.running = False
        if self.on_stop_callback:
            self.on_stop_callback()

    async def _engine_loop(self):
        try:
            if not self.config.get("email") or not self.config.get("password") or not self.config.get("ip"):
                print("Engine Error: Missing Tapo credentials or IP.")
                self.running = False
                if self.on_stop_callback:
                    self.on_stop_callback()
                return

            client = ApiClient(self.config["email"], self.config["password"])
            device = await client.l900(self.config["ip"])
            await device.on()
            
            # Wait for device to initialize after turning on
            # Some devices ignore color commands sent immediately after power-on
            await asyncio.sleep(1.5) 
            
            self.color_cache.reset()

            while self.running:
                if self.effect_changed:
                    self.effect_changed = False
                self.settings_changed = False
                
                effect_name = self.ui_state['effect']

                # Dispatch to Effect Class
                if effect_name in self.effects:
                    await self.effects[effect_name].run(device, self.state_manager, self.color_cache)
                else:
                    # Fallback if unknown effect selected
                    await asyncio.sleep(0.5)

        except Exception as e:
            print(f"Engine Crash: {e}")
            await asyncio.sleep(5) # Cooldown before retry
            self.running = False
            if self.on_stop_callback:
                self.on_stop_callback()
