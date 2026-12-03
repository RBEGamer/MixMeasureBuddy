from ledring import ledring
from menu_entry import menu_entry
from settings import MAX_LED_COUNT
from system_command import system_command
from ui import ui


class menu_entry_led_count(menu_entry):
    def __init__(self):
        super().__init__("LED COUNT")

    def preview(self):
        ui().show_recipe_information(self.name, "{} ring LEDs".format(ledring().led_count))

    def activate(self):
        self._pending_count = ledring().led_count
        self._show_edit()

    def teardown(self):
        pass

    def _show_edit(self):
        ui().show_recipe_information(self.name, "{} LEDs. Turn to edit. Press to save.".format(self._pending_count))

    def update(self, command):
        if command.type != system_command.COMMAND_TYPE_NAVIGATION:
            return

        if command.action == system_command.NAVIGATION_ENTER:
            ring = ledring()
            try:
                ring.set_led_count(self._pending_count)
            except (OSError, ValueError, MemoryError) as error:
                print("Unable to save LED count:", error)
                ui().show_recipe_information("SAVE FAILED", "Press to retry")
                return
            ring.set_neopixel_full_hsv(ring.COLOR_PRESET_HSV_H__BLUE)
            ui().show_recipe_information("LED COUNT SAVED", "{} LEDs. Hold to exit.".format(ring.led_count))
            return

        if command.action == system_command.NAVIGATION_RIGHT:
            count = min(self._pending_count + 1, MAX_LED_COUNT)
        elif command.action == system_command.NAVIGATION_LEFT:
            count = max(self._pending_count - 1, 1)
        else:
            return

        if count != self._pending_count:
            self._pending_count = count
            self._show_edit()
