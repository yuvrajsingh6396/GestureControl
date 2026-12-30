
from pycaw.pycaw import AudioUtilities

class VolumeController:
    def __init__(self):
        device = AudioUtilities.GetSpeakers()
        self.volume = device.EndpointVolume

    def change(self, amount):
        current = self.volume.GetMasterVolumeLevelScalar()
        new_value = max(0.0, min(1.0, current + amount))
        self.volume.SetMasterVolumeLevelScalar(new_value, None)

    def get_volume(self):
        return round(
            self.volume.GetMasterVolumeLevelScalar() * 100
        )
