import asyncio
import threading
from tapo import ApiClient

class HardwareController:
    def __init__(self, get_config_callback, status_callback, stop_engine_callback, state_callback=None):
        self.get_config = get_config_callback
        self.update_status = status_callback
        self.stop_engine = stop_engine_callback
        self.state_callback = state_callback

    def quick_command(self, action):
        config = self.get_config()
        if not config.get("email"): return
        
        self.update_status("Sending override...", "warning")
        threading.Thread(target=self._async_quick, args=(action, config), daemon=True).start()

    def _async_quick(self, action, config):
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result_state = loop.run_until_complete(self._execute_quick(action, config))
            self.update_status("Override Success!", "success")
            if hasattr(self, 'state_callback') and self.state_callback:
                 self.state_callback(result_state)
        except Exception as e:
            self.update_status(f"Failed: {e}", "danger")

    async def _execute_quick(self, action, config):
        client = ApiClient(config["email"], config["password"])
        device = await client.l900(config["ip"])
        state = None
        
        if action == 'on': 
            await device.on()
            state = True
        elif action == 'off': 
            if self.stop_engine:
                self.stop_engine()
            await device.off()
            state = False
        elif action == 'toggle':
            info = await device.get_device_info_json()
            if info.get('device_on', False):
                if self.stop_engine:
                    self.stop_engine()
                await device.off()
                state = False
            else:
                await device.on()
                state = True
        elif action == 'reboot':
            if self.stop_engine:
                self.stop_engine()
            # Delay of 2-3 seconds recommended to allow response before reboot
            await device.device_reboot(delay_s=2)
        elif action == 'reset':
            if self.stop_engine:
                self.stop_engine()
            await device.device_reset()
            
        return state

    def fetch_data(self, action, callback):
        config = self.get_config()
        if not config.get("email"): 
            callback(None, "No Tapo credentials configured.")
            return
        threading.Thread(target=self._async_fetch, args=(action, config, callback), daemon=True).start()

    def _async_fetch(self, action, config, callback):
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            res = loop.run_until_complete(self._execute_fetch(action, config))
            # Use after(0) equivalent if possible, but callback handles it or we just call it
            callback(res, None)
        except Exception as e:
            callback(None, str(e))

    async def _execute_fetch(self, action, config):
        client = ApiClient(config["email"], config["password"])
        device = await client.l900(config["ip"])
        if action == 'info':
            return await device.get_device_info_json()
        elif action == 'usage':
            return await device.get_device_usage()
