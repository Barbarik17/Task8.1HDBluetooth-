import asyncio
import time
from bleak import BleakClient, BleakScanner
import RPi.GPIO as GPIO

LED = 12  # pin


GPIO.setmode(GPIO.BOARD)
GPIO.setup(LED, GPIO.OUT)


SERVICE = "180C"
CHAR = "2A6E"


class LightMonitor:
    def __init__(self, led_pin, char_uuid):
        self.led_pin = led_pin
        self.char_uuid = char_uuid

    def on_data(self, sender, data):
        lux = int.from_bytes(data, "little", signed=True)
        print(f"Lux: {lux}")

        if lux < 50:
            GPIO.output(self.led_pin, GPIO.LOW)
            time.sleep(0.5)
        elif lux < 200:
            GPIO.output(self.led_pin, GPIO.HIGH)
            time.sleep(0.5)
            GPIO.output(self.led_pin, GPIO.LOW)
            time.sleep(0.5)
        else:
            GPIO.output(self.led_pin, GPIO.HIGH)
            time.sleep(0.1)
            GPIO.output(self.led_pin, GPIO.LOW)
            time.sleep(0.1)

    async def run(self):
        print("Scanning for Arduino...")
        devices = await BleakScanner.discover()
        target = next((d for d in devices if "Nano33_BH1750" in d.name), None)
        if not target:
            print("Arduino not found")
            return
        print(f"Connecting to {target.name}")
        async with BleakClient(target.address) as client:
            print("Connected!")
            await client.start_notify(self.char_uuid, self.on_data)
            while True:
                await asyncio.sleep(1)


async def main():
    monitor = LightMonitor(LED, CHAR)
    await monitor.run()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Stopped")
    finally:
        GPIO.cleanup()
