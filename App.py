
import json
import threading
import urllib.request

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget

DEFAULT_RATE = 0.3668  # 1 INR -> THB offline fallback

Window.clearcolor = (0.96, 0.96, 0.96, 1)  # Flat light gray


class CurrencyApp(App):
    def build(self):
        self.title = "INR / THB"
        self.rate = DEFAULT_RATE
        self._updating = False

        root = BoxLayout(orientation="vertical", padding=dp(24), spacing=dp(14))

        self.rate_label = Label(
            text=f"1 INR = {self.rate:.4f} THB  |  1 THB = {1 / self.rate:.2f} INR",
            size_hint_y=None,
            height=dp(30),
            font_size=sp(14),
            color=(0.4, 0.4, 0.4, 1),
            halign="left",
            valign="middle",
        )
        self.rate_label.bind(size=self.rate_label.setter("text_size"))
        root.add_widget(self.rate_label)

        root.add_widget(self._make_label("INR (Rupee)"))
        self.inr_input = self._make_input("0")
        self.inr_input.bind(text=self.on_inr_change)
        root.add_widget(self.inr_input)

        root.add_widget(self._make_label("THB (Baht)"))
        self.thb_input = self._make_input("0")
        self.thb_input.bind(text=self.on_thb_change)
        root.add_widget(self.thb_input)

        clear_btn = Button(
            text="Clear",
            size_hint_y=None,
            height=dp(48),
            font_size=sp(16),
            background_normal="",
            background_down="",
            background_color=(0.88, 0.88, 0.88, 1),
            color=(0.1, 0.1, 0.1, 1),
        )
        clear_btn.bind(on_press=self.clear_all)
        root.add_widget(clear_btn)

        root.add_widget(Widget())  # Keeps inputs near the top, above keyboard

        threading.Thread(target=self._fetch_live_rate, daemon=True).start()
        return root

    def _make_label(self, text):
        lbl = Label(
            text=text,
            size_hint_y=None,
            height=dp(22),
            font_size=sp(15),
            color=(0.15, 0.15, 0.15, 1),
            halign="left",
            valign="bottom",
        )
        lbl.bind(size=lbl.setter("text_size"))
        return lbl

    def _make_input(self, hint):
        return TextInput(
            hint_text=hint,
            multiline=False,
            input_filter="float",
            size_hint_y=None,
            height=dp(56),
            font_size=sp(24),
            padding=[dp(14), dp(14)],
            background_normal="",
            background_active="",
            background_color=(1, 1, 1, 1),
            foreground_color=(0.08, 0.08, 0.08, 1),
            hint_text_color=(0.65, 0.65, 0.65, 1),
            cursor_color=(0.08, 0.08, 0.08, 1),
        )

    def on_inr_change(self, _instance, value):
        if self._updating:
            return
        self._updating = True
        try:
            self.thb_input.text = f"{float(value) * self.rate:.2f}" if value not in ("", ".", "-", "-.") else ""
        except ValueError:
            self.thb_input.text = ""
        self._updating = False

    def on_thb_change(self, _instance, value):
        if self._updating:
            return
        self._updating = True
        try:
            self.inr_input.text = f"{float(value) / self.rate:.2f}" if value not in ("", ".", "-", "-.") else ""
        except ValueError:
            self.inr_input.text = ""
        self._updating = False

    def clear_all(self, _instance):
        self._updating = True
        self.inr_input.text = ""
        self.thb_input.text = ""
        self._updating = False

    def _fetch_live_rate(self):
        try:
            with urllib.request.urlopen("https://open.er-api.com/v6/latest/INR", timeout=4) as res:
                new_rate = json.loads(res.read())["rates"]["THB"]
            Clock.schedule_once(lambda _dt: self._apply_rate(new_rate))
        except Exception:
            pass

    def _apply_rate(self, new_rate):
        self.rate = new_rate
        self.rate_label.text = f"1 INR = {self.rate:.4f} THB  |  1 THB = {1 / self.rate:.2f} INR (live)"
        if self.inr_input.text:
            self.on_inr_change(self.inr_input, self.inr_input.text)


if __name__ == "__main__":
    CurrencyApp().run()
