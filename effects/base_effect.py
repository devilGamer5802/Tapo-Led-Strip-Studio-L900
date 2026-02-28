from abc import ABC, abstractmethod
import asyncio

class BaseEffect(ABC):
    @abstractmethod
    async def run(self, device, state_manager, color_cache):
        """
        Main execution loop for the effect.
        
        Args:
            device: The Tapo device object
            state_manager: Object capable of checking current UI state/interrupts
            color_cache: Function or object to apply color with caching (avoiding duplicate API calls)
        """
        pass

    async def smart_sleep(self, duration, state_manager):
        if duration <= 0: return
        intervals = max(1, int(duration / 0.05))
        for _ in range(intervals):
            if not state_manager.is_running() or state_manager.has_effect_changed(): 
                break
            if state_manager.has_settings_changed():
                state_manager.acknowledge_settings_change()
                break # Break sleep to apply new settings immediately
            await asyncio.sleep(0.05)
