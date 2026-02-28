import asyncio
from .base_effect import BaseEffect

class StepJumpEffect(BaseEffect):
    async def run(self, device, state_manager, color_cache):
        # Default jump palette
        default_palette = [
            (0, 100, 100), (120, 100, 100), (240, 100, 100)
        ]

        while state_manager.is_running():
            if state_manager.has_effect_changed(): break

            speed = state_manager.get_speed()
             # Dynamic Palette Loading
            palette = state_manager.get_palette()
            if not palette or len(palette) < 2:
                live_b = state_manager.get_current_hsv()[2]
                palette = [(h, s, live_b) for h, s, _ in default_palette]

            for h, s, b in palette:
                if not state_manager.is_running() or state_manager.has_effect_changed(): break
                
                # Instant transition
                await color_cache.apply(device, h, s, b)
                
                # Hold time dictated by speed
                # Base 2.0 seconds divided by speed multiplier
                wait_time = 2.0 / max(0.1, speed)
                await self.smart_sleep(wait_time, state_manager)
