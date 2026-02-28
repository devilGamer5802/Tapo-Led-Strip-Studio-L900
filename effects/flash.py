import asyncio
from .base_effect import BaseEffect

class FlashEffect(BaseEffect):
    async def run(self, device, state_manager, color_cache):
        while state_manager.is_running():
            if state_manager.has_effect_changed(): break

            live_h, live_s, live_b = state_manager.get_current_hsv()
            speed = state_manager.get_speed()
            
            # ON State
            await color_cache.apply(device, live_h, live_s, live_b)
            # Speed slider controls how fast it strobes. 
            # 0.1 / speed gives variable delay
            await self.smart_sleep(0.1 / max(0.1, speed), state_manager)
            
            if state_manager.has_effect_changed(): break

            # DIM State (Not fully off, to prevent aggressive relay clicking or connection drops)
            # L900 handles extremely low brightness better than repeated on/off
            await color_cache.apply(device, live_h, live_s, 1) 
            await self.smart_sleep(0.1 / max(0.1, speed), state_manager)
