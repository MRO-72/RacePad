import asyncio
import json
import websockets
from pynput.keyboard import Controller, Key

kb = Controller()

# نگاشت دکمه‌ها به کلیدهای کیبورد (قابل تنظیم برای Forza و ETS2)
KEY_MAP = {
    "speed": "w",        # گاز
    "brake": "s",        # ترمز
    "gear_up": "e",      # دنده بالا
    "gear_down": "q",    # دنده پایین
    "horn": "h",         # بوق
    "lights": "l",       # چراغ
    "cam": "c",          # دوربین
    "up": Key.up,
    "down": Key.down,
    "left": Key.left,
    "right": Key.right,
    "a": Key.enter,
    "b": Key.esc,
}

active_keys = set()

def set_key(key, pressed):
    if key is None:
        return
    if pressed and key not in active_keys:
        kb.press(key)
        active_keys.add(key)
    elif not pressed and key in active_keys:
        kb.release(key)
        active_keys.discard(key)

async def handler(websocket):
    print("گوشی متصل شد!")
    try:
        async for message in websocket:
            data = json.loads(message)
            t = data.get("type")

            if t == "steer":
                val = data.get("value", 0.0)  # -1 چپ، +1 راست
                if val < -0.15:
                    set_key("a", True)
                    set_key("d", False)
                elif val > 0.15:
                    set_key("d", True)
                    set_key("a", False)
                else:
                    set_key("a", False)
                    set_key("d", False)

            elif t == "axis":
                axis = data.get("axis")
                val = data.get("value", 0.0)
                if axis == "speed":
                    set_key("w", val > 0.1)
                elif axis == "brake":
                    set_key("s", val > 0.1)
                elif axis == "hbrake":
                    set_key(Key.space, val > 0.2)

            elif t == "btn":
                key = KEY_MAP.get(data.get("key"))
                set_key(key, bool(data.get("pressed")))
    except websockets.exceptions.ConnectionClosed:
        print("اتصال گوشی قطع شد.")
        for k in list(active_keys):
            set_key(k, False)

async def main():
    async with websockets.serve(handler, "0.0.0.0", 8765):
        print("سرور RacePad روی پورت 8765 آماده است...")
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())