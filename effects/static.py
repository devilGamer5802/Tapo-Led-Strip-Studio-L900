import asyncio
from .base_effect import BaseEffect

class StaticEffect(BaseEffect):
    async def run(self, device, state_manager, color_cache):
        # Static just sets the color once and waits.
        # It needs to monitor for color changes in the UI though.
        
        # Increase delay on start to ensure previous effect/command cleared
        await asyncio.sleep(0.5)
        
        loop_count = 0
        while state_manager.is_running():
            # Get current target from UI
            h, s, v = state_manager.get_current_hsv()
            
            # Apply
            await color_cache.apply(device, h, s, v)
            
            # Use small sleep to allow interrupts but not spam API
            await self.smart_sleep(0.5, state_manager)
            
            loop_count += 1
            # Reliability heartbeat: Force re-send every ~5 seconds (10 loops)
            # This handles cases where device was offline or missed a packet
            if loop_count >= 10:
                color_cache.reset()
                loop_count = 0
            
            # If state changed (e.g. user moved slider), the loop continues and reapplies new color immediately
            if state_manager.has_effect_changed():
               return # Return to engine so it can update state and restart effect
