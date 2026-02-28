import asyncio
from .base_effect import BaseEffect

class ColorCycleEffect(BaseEffect):
    async def run(self, device, state_manager, color_cache):
        # The requested pattern:
        # Red (0) -> Yellow/RG (60) -> Green (120) -> Cyan/GB (180) -> Blue (240) -> Magenta/RB (300) -> Red (360/0)
        # This is essentially a smooth sweep across the entire Hue spectrum.
        
        step = 0
        
        while state_manager.is_running():
            if state_manager.has_effect_changed(): break

            # Get current brightness and saturation from UI
            _, live_s, live_b = state_manager.get_current_hsv()
            speed = state_manager.get_speed()
            
            # Calculate current Hue based on step and speed
            # speed multiplier controls how fast we move through the 360 degrees
            # 1.0 speed = ~1 degree per step
            hue_increment = speed * 1.5
            
            curr_h = int((step * hue_increment) % 360)
            
            await color_cache.apply(device, curr_h, live_s, live_b)
            step += 1
            
            # 50ms delay for smooth 20fps transition
            await self.smart_sleep(0.05, state_manager)
