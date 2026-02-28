import asyncio
from .base_effect import BaseEffect

class CustomEffect1(BaseEffect):
    async def run(self, device, state_manager, color_cache):
        while state_manager.is_running():
            if state_manager.has_effect_changed(): break
            
            speed = state_manager.get_speed()
            # Default Ant Esports palette if none provided
            palette = state_manager.get_palette()
            if not palette:
                 # Fallback logic from original code: specific colors based on simple logic or hardcoded
                 live_h, live_s, live_b = state_manager.get_current_hsv()
                 palette = [
                     (0, 100, live_b), (240, 100, live_b), (120, 100, live_b), 
                     (300, 100, live_b), (180, 100, live_b), (90, 100, live_b), (0, 1, live_b)
                 ]

            # Loop through the palette
            for i in range(len(palette)):
                if not state_manager.is_running() or state_manager.has_effect_changed(): 
                    break
                    
                h1, s1, b1 = palette[i]
                h2, s2, b2 = palette[(i + 1) % len(palette)]
                
                # 5-step fade between colors
                for step_val in range(1, 6):
                    if not state_manager.is_running() or state_manager.has_effect_changed(): 
                        break
                        
                    fraction = step_val / 5.0
                    dist = (h2 - h1 + 180) % 360 - 180
                    curr_h = (h1 + dist * fraction) % 360
                    curr_s = s1 + (s2 - s1) * fraction
                    curr_b = b1 + (b2 - b1) * fraction
                    
                    await color_cache.apply(device, curr_h, curr_s, curr_b)
                    await self.smart_sleep(0.05, state_manager)
                    
                if not state_manager.is_running() or state_manager.has_effect_changed(): 
                    break
                
                # Hold the color
                await color_cache.apply(device, h2, s2, b2)
                await self.smart_sleep(3.5 / max(0.1, speed), state_manager)
