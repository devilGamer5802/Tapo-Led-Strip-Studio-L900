import time
import datetime
import threading

class Scheduler:
    def __init__(self, get_enabled_callback, get_time_callback, get_action_callback, execute_action_callback, update_log_callback):
        self.get_enabled = get_enabled_callback
        self.get_time = get_time_callback
        self.get_action = get_action_callback
        self.execute_action = execute_action_callback
        self.update_log = update_log_callback
        self.running = True

    def start(self):
        threading.Thread(target=self._loop, daemon=True).start()

    def _loop(self):
        last_triggered = ""
        while self.running:
            if self.get_enabled():
                now_obj = datetime.datetime.now()
                now_str = now_obj.strftime("%H:%M:%S")
                target_str = self.get_time()
                
                # Check HH:MM:SS or HH:MM
                target_fmt = "%H:%M:%S"
                if len(target_str.split(":")) == 2:
                     target_fmt = "%H:%M"
                     now_str = now_obj.strftime("%H:%M") # Compare minutes if seconds omitted
                
                if now_str == target_str and now_str != last_triggered:
                    last_triggered = now_str
                    action = self.get_action()
                    self.update_log(f"Timer Triggered at {now_str}!", "success")
                    self.execute_action(action)
                elif now_str != last_triggered:
                    # Calculate countdown
                    try:
                        # Parse target time
                        target_dt = datetime.datetime.strptime(target_str, target_fmt).replace(year=now_obj.year, month=now_obj.month, day=now_obj.day)
                        
                        # Calculate time diff
                        delta = target_dt - now_obj
                        
                        # If target time is earlier today (e.g. now is 20:00, target 19:00), assume tomorrow
                        if delta.total_seconds() < 0:
                            target_dt += datetime.timedelta(days=1)
                            delta = target_dt - now_obj

                        seconds_diff = int(delta.total_seconds())
                        hours, remainder = divmod(seconds_diff, 3600)
                        minutes, seconds = divmod(remainder, 60)
                        
                        self.update_log(f"Target: {target_str} (in {hours}h {minutes}m {seconds}s)", "text_muted")
                    except Exception:
                        self.update_log(f"Waiting for {target_str}...", "text_muted")
            else:
                self.update_log("Timer is offline.", "text_muted")
            time.sleep(1) # Check every second for precision
