
import pyautogui

class MouseController:

    def __init__(self):
        self.screen_w, self.screen_h = pyautogui.size()
        self.x = self.screen_w / 2
        self.y = self.screen_h / 2
        self.dragging = False

    def move(self, hand):
        target_x = hand[8].x * self.screen_w
        target_y = hand[8].y * self.screen_h

        self.x = 0.8 * self.x + 0.2 * target_x
        self.y = 0.8 * self.y + 0.2 * target_y

        pyautogui.moveTo(int(self.x), int(self.y))

    def click(self):
        pyautogui.click()

    def double_click(self):
        pyautogui.doubleClick(interval=0.15)

    def right_click(self):
        pyautogui.rightClick()

    def scroll(self, amount):
        pyautogui.scroll(amount)

    def start_drag(self):
        if not self.dragging:
            pyautogui.mouseDown()
            self.dragging = True

    def stop_drag(self):
        if self.dragging:
            pyautogui.mouseUp()
            self.dragging = False
