
#include <Wire.h>
#include <ESP32Servo.h>

#include <FastLED.h>

#define LED_PIN 3
#define NUM_LEDS 12

CRGB leds[NUM_LEDS];

// LED colors
#define COLOR_IDLE     leds.Color(30, 30, 30)
#define COLOR_FORWARD  leds.Color(0, 150, 255)
#define COLOR_BACK     leds.Color(255, 150, 0)
#define COLOR_LEFT     leds.Color(0, 0, 255)
#define COLOR_RIGHT    leds.Color(0, 255, 0)
#define COLOR_LOWER    leds.Color(255, 60, 0)
#define COLOR_RAISE    leds.Color(180, 0, 255)
#define COLOR_BOTH     leds.Color(255, 0, 0)

// -------------------------
// Pin assignments
// -------------------------

#define MOTOR_UP_PIN    20
#define MOTOR_DOWN_PIN  21

#define SERVO_FB_PIN    4
#define SERVO_LR_PIN    5

#define NUNCHUCK_SDA    6
#define NUNCHUCK_SCL    7

#define NUNCHUCK_ADDRESS 0x52

// -------------------------
// Servo configuration
// -------------------------

Servo servoFB;
Servo servoLR;

int fbPosition = 90;
int lrPosition = 90;

const int SERVO_MIN = 10;
const int SERVO_MAX = 170;

const int JOY_CENTER = 128;
const int JOY_DEADZONE = 25;

const unsigned long SERVO_STEP_INTERVAL = 20;
const unsigned long DEBUG_INTERVAL = 100;

unsigned long lastServoStep = 0;
unsigned long lastDebug = 0;

// -------------------------
// Nunchuck data
// -------------------------

int joyX = 128;
int joyY = 128;

bool buttonC = false;
bool buttonZ = false;

uint8_t rawData[6];

unsigned long readErrors = 0;

// -------------------------
// Debug helper
// -------------------------

void printDebug() {
  Serial.printf(
    "[INPUT] Joy X:%3d Y:%3d | C:%s Z:%s | ",
    joyX,
    joyY,
    buttonC ? "DOWN" : "UP",
    buttonZ ? "DOWN" : "UP"
  );

  Serial.printf(
    "Servo FB:%3d LR:%3d | ",
    fbPosition,
    lrPosition
  );

  if (buttonC && !buttonZ) {
    Serial.println("Motor: LOWER");
  }
  else if (buttonZ && !buttonC) {
    Serial.println("Motor: RAISE");
  }
  else {
    Serial.println("Motor: STOP");
  }
}

// -------------------------
// Initialize Nunchuck
// -------------------------

void initNunchuck() {

  Wire.begin(NUNCHUCK_SDA, NUNCHUCK_SCL);
  Wire.setClock(100000);

  Serial.println("[I2C] Initializing Wii Nunchuck...");

  Wire.beginTransmission(NUNCHUCK_ADDRESS);
  Wire.write(0xF0);
  Wire.write(0x55);

  uint8_t error = Wire.endTransmission();

  Serial.printf("[I2C] Init step 1: %s (error %d)\n",
                error == 0 ? "OK" : "FAILED", error);

  delay(10);

  Wire.beginTransmission(NUNCHUCK_ADDRESS);
  Wire.write(0xFB);
  Wire.write(0x00);

  error = Wire.endTransmission();

  Serial.printf("[I2C] Init step 2: %s (error %d)\n",
                error == 0 ? "OK" : "FAILED", error);

  delay(10);
}

// -------------------------
// Read Nunchuck
// -------------------------

bool readNunchuck() {

  Wire.requestFrom(NUNCHUCK_ADDRESS, 6);

  if (Wire.available() < 6) {
    while (Wire.available()) Wire.read();

    readErrors++;
    return false;
  }

  for (int i = 0; i < 6; i++) {
    rawData[i] = Wire.read();
  }

  joyX = rawData[0];
  joyY = rawData[1];

  buttonC = !(rawData[5] & 0x02);
  buttonZ = !(rawData[5] & 0x01);

  Wire.beginTransmission(NUNCHUCK_ADDRESS);
  Wire.write(0x00);

  uint8_t error = Wire.endTransmission();

  if (error != 0) {
    readErrors++;
  }

  return true;
}

void updateLEDs() {

  CRGB color = CRGB(30, 30, 30); // Idle

  bool forward  = joyY > JOY_CENTER + JOY_DEADZONE;
  bool backward = joyY < JOY_CENTER - JOY_DEADZONE;

  bool right = joyX > JOY_CENTER + JOY_DEADZONE;
  bool left  = joyX < JOY_CENTER - JOY_DEADZONE;

  // Claw movement
  if (buttonC && buttonZ) {
    color = CRGB::Red;
  }
  else if (buttonC) {
    color = CRGB::Orange;
  }
  else if (buttonZ) {
    color = CRGB::Purple;
  }

  // Joystick movement
  else if (forward && right) {
    color = CRGB::Cyan;
  }
  else if (forward && left) {
    color = CRGB::Magenta;
  }
  else if (backward && right) {
    color = CRGB::Yellow;
  }
  else if (backward && left) {
    color = CRGB::Pink;
  }
  else if (forward) {
    color = CRGB::Blue;
  }
  else if (backward) {
    color = CRGB::Yellow;
  }
  else if (left) {
    color = CRGB::Blue;
  }
  else if (right) {
    color = CRGB::Green;
  }

  // Update all LEDs
  fill_solid(leds, NUM_LEDS, color);
  FastLED.show();
}

// -------------------------
// Setup
// -------------------------

void setup() {

  Serial.begin(115200);
  delay(1000);

  
  Serial.println("[LED] 12-pixel ARGB array initialized");

  Serial.println();
  Serial.println("================================");
  Serial.println(" ESP32-C3 CLAW MACHINE CONTROL");
  Serial.println("================================");

  pinMode(MOTOR_UP_PIN, OUTPUT);
  pinMode(MOTOR_DOWN_PIN, OUTPUT);

  digitalWrite(MOTOR_UP_PIN, LOW);
  digitalWrite(MOTOR_DOWN_PIN, LOW);

  Serial.println("[MOTOR] GPIO 20/21 initialized");

  servoFB.setPeriodHertz(50);
  servoLR.setPeriodHertz(50);

  servoFB.attach(SERVO_FB_PIN, 500, 2500);
  servoLR.attach(SERVO_LR_PIN, 500, 2500);

  servoFB.write(fbPosition);
  servoLR.write(lrPosition);

  Serial.println("[SERVO] Forward/back servo initialized");
  Serial.println("[SERVO] Left/right servo initialized");

  initNunchuck();

 Serial.println("[LED] Initialize LED array");
  // Initialize ARGB array
  Serial.println("[LED] Initializing LED array");
  
  FastLED.addLeds<WS2812B, LED_PIN, GRB>(leds, NUM_LEDS);
  FastLED.setBrightness(40);
  
  fill_solid(leds, NUM_LEDS, CRGB::Black);
  FastLED.show();
  
  Serial.println("[LED] Initialized successfully");

  Serial.println("[SYSTEM] Controller ready");
  Serial.println();
}

// -------------------------
// Main loop
// -------------------------

void loop() {
  // Update LED indication
  updateLEDs();

  if (!readNunchuck()) {

    digitalWrite(MOTOR_UP_PIN, LOW);
    digitalWrite(MOTOR_DOWN_PIN, LOW);

    static unsigned long lastErrorPrint = 0;

    if (millis() - lastErrorPrint >= 1000) {
      lastErrorPrint = millis();

      Serial.printf(
        "[ERROR] Nunchuck read failed! Total errors: %lu\n",
        readErrors
      );
      // Communication failure: indicate red
      fill_solid(leds, NUM_LEDS, CRGB::Red);
      FastLED.show();
    }

    delay(5);
    return;
  }

  unsigned long now = millis();

  // -------------------------
  // Joystick control
  // -------------------------

  if (now - lastServoStep >= SERVO_STEP_INTERVAL) {

    lastServoStep = now;

    if (joyY > JOY_CENTER + JOY_DEADZONE) {
      fbPosition++;
    }
    else if (joyY < JOY_CENTER - JOY_DEADZONE) {
      fbPosition--;
    }

    if (joyX > JOY_CENTER + JOY_DEADZONE) {
      lrPosition++;
    }
    else if (joyX < JOY_CENTER - JOY_DEADZONE) {
      lrPosition--;
    }

    fbPosition = constrain(fbPosition, SERVO_MIN, SERVO_MAX);
    lrPosition = constrain(lrPosition, SERVO_MIN, SERVO_MAX);

    servoFB.write(fbPosition);
    servoLR.write(lrPosition);
  }

  // -------------------------
  // Claw motor control
  // -------------------------

  if (buttonC && !buttonZ) {

    digitalWrite(MOTOR_UP_PIN, HIGH);
    digitalWrite(MOTOR_DOWN_PIN, LOW);

  }
  else if (buttonZ && !buttonC) {

    digitalWrite(MOTOR_UP_PIN, LOW);
    digitalWrite(MOTOR_DOWN_PIN, HIGH);

  }
  else {

    digitalWrite(MOTOR_UP_PIN, LOW);
    digitalWrite(MOTOR_DOWN_PIN, LOW);
  }

  // -------------------------
  // UART debug output
  // -------------------------

  if (now - lastDebug >= DEBUG_INTERVAL) {

    lastDebug = now;

    printDebug();
  }

  delay(5);
}
