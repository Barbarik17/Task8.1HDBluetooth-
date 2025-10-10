#include <Wire.h>
#include <BH1750.h>
#include <ArduinoBLE.h>

// Instantiate the light sensor
BH1750 lightSensor;

// BLE service and characteristic (same UUIDs as your original)
BLEService lightSvc("180C");
BLEIntCharacteristic luxChar("2A6E", BLERead | BLENotify);

// Helper to initialize BLE safely
bool initBLE() {
  if (!BLE.begin()) {
    Serial.println("BLE startup failed");
    return false;
  }
  return true;
}

void setup() {
  Serial.begin(9600);
  Wire.begin();

  // Initialize BH1750 sensor
  if (!lightSensor.begin()) {
    Serial.println("BH1750 init error");
    while (true);
  }

  // Initialize BLE
  if (!initBLE()) {
    Serial.println("BLE error");
    while (true);
  }

  // Configure BLE advertising
  BLE.setLocalName("Nano33_BH1750");
  BLE.setAdvertisedService(lightSvc);
  lightSvc.addCharacteristic(luxChar);
  BLE.addService(lightSvc);

  // Start with a known value
  luxChar.writeValue(0);
  BLE.advertise();

  Serial.println("System ready. Waiting for a central device...");
}

void publishLux(int value) {
  // Send updated lux value to central device
  luxChar.writeValue(value);
  Serial.print("Lux updated: ");
  Serial.println(value);
}

void loop() {
  // Check for a connected central
  BLEDevice central = BLE.central();

  if (central) {
    Serial.println("Central connected");
    while (central.connected()) {
      // Read ambient light and push over BLE
      int currentLux = lightSensor.readLightLevel();
      Serial.print("Lux: ");
      Serial.println(currentLux);

      publishLux(currentLux);
      delay(1000);
    }
    Serial.println("Central disconnected");
  }
}
