import platform
import time
import threading

class AudioAlerter:
    def __init__(self):
        self.should_play = False
        self.thread = None
        self.is_muted = False

    def _play_loop(self):
        while self.should_play:
            if not self.is_muted:
                try:
                    # Windows specific simple beep
                    import winsound
                    # Frequency 1000Hz, Duration 500ms
                    winsound.Beep(1000, 500)
                    time.sleep(0.5)
                except ImportError:
                    # Fallback for non-windows (though user is on windows)
                    print("\a") # terminal bell
                    time.sleep(1)
            else:
                time.sleep(1) # Wait while muted

    def start_alarm(self):
        if not self.should_play:
            self.should_play = True
            self.thread = threading.Thread(target=self._play_loop, daemon=True)
            self.thread.start()

    def stop_alarm(self):
        self.should_play = False
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=1.0)
    
    def mute(self, mute_on=True):
        self.is_muted = mute_on

if __name__ == "__main__":
    print("Testing Audio...")
    alerter = AudioAlerter()
    alerter.start_alarm()
    print("Playing...")
    time.sleep(2)
    print("Muting...")
    alerter.mute(True)
    time.sleep(2)
    print("Unmuting...")
    alerter.mute(False)
    time.sleep(2)
    alerter.stop_alarm()
    print("Stopped.")
