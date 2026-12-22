#define BUTTON_PIN D0
#define LED_PIN D1
// Variables will change:
int lastState = HIGH;      // the previous state from the input pin
int currentState;          // the current reading from the input pin
unsigned long lastDebounceTime = 0; // timestamp of the last debounce
unsigned long debounceDelay = 50;   // debounce delay in milliseconds

void setup() {
  // initialize serial communication at 9600 bits per second:
  Serial.begin(115200);
  Serial.println("Initializing system...");
  // initialize the pushbutton pin as an pull-up input
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  // read the state of the switch/button:
  int reading = digitalRead(BUTTON_PIN);
      digitalWrite(LED_PIN, HIGH);
  // Check if the button state has changed
  if (reading != lastState) {
    lastDebounceTime = millis(); // reset the debounce timer
  }

  // If the time since the last state change is greater than debounceDelay
  if ((millis() - lastDebounceTime) > debounceDelay) {
    // If the button state has changed
    if (reading != currentState) {
      currentState = reading;

      // Only print on state changes
      if (currentState == LOW) {
         digitalWrite(LED_PIN, HIGH);
        Serial.println("The button is pressed");
      } else if (currentState == HIGH) {
        Serial.println("The button is released");
           digitalWrite(LED_PIN, LOW);
      }
    }
  }

  // Save the reading as the last state
  lastState = reading;
}
