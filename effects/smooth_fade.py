import asyncio
from .base_effect import BaseEffect

class SmoothFadeEffect(BaseEffect):
    async def run(self, device, state_manager, color_cache):
        # Optimization for L900 (RGB Strips):
        # L900 strips can sometimes jitter if Hue wraps around 360->0.
        # We need to calculate shortest path in HS space.
        
        step = 0
        
        # Default smooth rainbow palette if empty
        default_palette = [
            (0, 100, 100), (60, 100, 100), (120, 100, 100), 
            (180, 100, 100), (240, 100, 100), (300, 100, 100)
        ]

        while state_manager.is_running():
            if state_manager.has_effect_changed(): break

            speed = state_manager.get_speed()
            # Dynamic Palette Loading
            palette = state_manager.get_palette()
            if not palette or len(palette) < 2:
                # If custom palette is too small, use default rainbow overlaid with current Brightness
                live_b = state_manager.get_current_hsv()[2]
                palette = [(h, s, live_b) for h, s, _ in default_palette]
            
            # Calculate current transition
            # Slower speed multiplier for fade to be ultra smooth
            eff_speed = speed * 0.5 
            
            idx = int((step * eff_speed * 0.05) % len(palette))
            next_idx = (idx + 1) % len(palette)
            fraction = (step * eff_speed * 0.05) % 1
            
            h1, s1, b1 = palette[idx]
            h2, s2, b2 = palette[next_idx]
            
            # Shortest path logic for Hue (Circular)
            curr_h, curr_s, curr_b = self.interpolate_hsv(h1, s1, b1, h2, s2, b2, fraction)
            
            await color_cache.apply(device, curr_h, curr_s, curr_b)
            step += 1
            
            # 80ms delay for smoothness vs network congestion trade-off
            await self.smart_sleep(0.08, state_manager)

    def interpolate_hsv(self, h1, s1, b1, h2, s2, b2, fraction):
        # Hue is circular (0-360)
        dist = (h2 - h1 + 180) % 360 - 180
        h_delta = dist * fraction
        h_final = (h1 + h_delta) % 360
        
        s_final = s1 + (s2 - s1) * fraction
        b_final = b1 + (b2 - b1) * fraction
        
        return h_final, s_final, b_final
