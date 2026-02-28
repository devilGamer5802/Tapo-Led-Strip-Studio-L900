import asyncio
import math
from .base_effect import BaseEffect

class PulseEffect(BaseEffect):
    async def run(self, device, state_manager, color_cache):
        step = 0
        while state_manager.is_running():
            if state_manager.has_effect_changed(): break
            
            live_h, live_s, live_b = state_manager.get_current_hsv()
            
            # Pulse Customization
            # "speed" from UI is now duration in seconds (0.5s to 10s)
            duration = state_manager.get_speed()
            if duration <= 0: duration = 2.0
            
            # min_val is the minimum brightness floor (1-100)
            min_val = state_manager.get_pulse_min()
            
            floor = min_val
            ceil = live_b
            
            # Ensure floor doesn't exceed ceiling
            if floor >= ceil:
                floor = max(1, ceil - 10) # Fallback to shallow pulse if misconfigured
            
            # Calculate angular frequency based on duration
            # time = step * 0.05 (approx loop time)
            # sin(2 * pi * time / duration)
            
            b = floor + (ceil - floor) * ((math.sin(step * 0.05 * 2 * math.pi / duration) + 1) / 2)
            
            await color_cache.apply(device, live_h, live_s, b)
            step += 1
            await self.smart_sleep(0.05, state_manager)
