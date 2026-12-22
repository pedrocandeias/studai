#include "ESP_I2S.h"       // For audio recording
#include "FS.h"            // File system
#include "SD.h"            // SD card handling
#include <WiFi.h>          // WiFi connection
#include <HTTPClient.h>    // HTTP requests
#include <ArduinoJson.h>   // JSON handling
#include "Audio.h"         // For Google TTS and audio playback
#include <time.h>
#include "secrets.h"      // WiFi and API keys (see secrets.example.h)

// Pins for MAX98357A (Audio Output)
#define I2S_BCLK D4   // Bit Clock
#define I2S_LRC  D5   // Left/Right Clock
#define I2S_DOUT D7   // Data Out

// Pin for the button
#define BUTTON_PIN D0

#define WHITE_LED_PIN D3

// WiFi credentials
const char* ssid = SECRET_WIFI_SSID;
const char* password = SECRET_WIFI_PASSWORD;

// Deepgram API for transcription
const char* DEEPGRAM_API_URL = "https://api.deepgram.com/v1/listen?language=pt";
const char* DEEPGRAM_API_KEY = SECRET_DEEPGRAM_API_KEY;

// OpenAI ChatGPT API
const char* CHATGPT_API_URL = "https://api.openai.com/v1/chat/completions";
const char* OPENAI_API_KEY = SECRET_OPENAI_API_KEY;

Audio audio; // Instance for audio playback
const char* tts_language = "pt-pt"; // Portuguese language for Google TTS

// Recording state variables
bool isRecording = false; // Indicates whether recording is in progress

void setup() {
  // Initialize serial communication
  Serial.begin(115200);
  Serial.println("Initializing system...");

  // Initialize LED
  pinMode(WHITE_LED_PIN, OUTPUT);
  digitalWrite(WHITE_LED_PIN, LOW); // Ensure the LED is off initially
  
  // Initialize button pin
  pinMode(BUTTON_PIN, INPUT_PULLUP);

  // Connect to WiFi
  connectToWiFi();

  // Initialize SD card
  Serial.println("Initializing SD card...");
  if (!SD.begin(21)) {  // Adjust the SD card CS pin if needed
    Serial.println("Failed to initialize SD card!");
    while (1);
  }
  Serial.println("SD card initialized.");

  // Initialize time with 5-second timeout
  initializeTimeWithTimeout();

  // Seed the random number generator just in case we need random filenames
  // A better entropy source than analogRead(0) can be used, but this is a simple approach.
  randomSeed(analogRead(0));

  // Set up I2S for audio playback
  audio.setPinout(I2S_BCLK, I2S_LRC, I2S_DOUT);
  audio.setVolume(50); // Set playback volume (0-100)

  Serial.println("System initialized.");
}

void loop() {
  // Check button state
  int buttonState = digitalRead(BUTTON_PIN);
  if (buttonState == LOW && !isRecording) {
    // Button pressed and not currently recording
    Serial.println("Button pressed. Starting recording...");
    isRecording = true;
    startRecording();
    isRecording = false;
  }
}

void startRecording() {
  uint8_t *wav_buffer;
  size_t wav_size;

  turnOnLED(); // Turn LED on

  // Record audio using ESP_I2S
  I2SClass i2s;
  i2s.setPinsPdmRx(42, 41); // Adjust for microphone input pins
  Serial.println("Initializing I2S for recording...");
  if (!i2s.begin(I2S_MODE_PDM_RX, 16000, I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_MONO)) {
    Serial.println("Failed to initialize I2S for recording!");
    flashLED(10000); // Flash for 10 seconds for error
    return;
  }

  Serial.println("Recording audio...");
  wav_buffer = i2s.recordWAV(5, &wav_size); // 5 seconds recording
  if (!wav_buffer) {
    Serial.println("Failed to record audio!");
    flashLED(10000); // Flash for 10 seconds for error
    return;
  }

  // Generate unique filename (using either time or fallback)
  String filename = generateFilename(); 
  Serial.println("Generated filename: " + filename);

  // Save to SD card
  if (saveToSDCard(filename, wav_buffer, wav_size)) {
    Serial.println("Recording saved to SD card: " + filename);

    // Transcribe audio using Deepgram
    Serial.println("Sending audio to Deepgram for transcription...");
    flashLED(3000); // Flash for 3 seconds during processing
    String transcription = transcribeAudioWithDeepgram(filename);
    if (!transcription.isEmpty()) {
      Serial.println("Transcription: " + transcription);

      // Query ChatGPT
      Serial.println("Querying ChatGPT with transcription...");
      String chatResponse = queryChatGPT(transcription);
      if (!chatResponse.isEmpty()) {
        Serial.println("ChatGPT Response: " + chatResponse);

        // Play response using Google TTS
        Serial.println("Playing TTS response...");
        turnOnLED(); // Turn LED on
        audio.connecttospeech(chatResponse.c_str(), tts_language);
        while (audio.isRunning()) {
          audio.loop();
        }
        Serial.println("TTS playback complete.");
      } else {
        Serial.println("No response from ChatGPT.");
        turnOffLED(); // Turn LED off on error
        flashLED(10000); // Flash for 10 seconds for error
      }
    } else {
      audio.connecttospeech("Não consegui entender. Tenta outra vez.", tts_language);
      Serial.println("Transcription failed or returned empty.");
      turnOffLED(); // Turn LED off on error
      flashLED(10000); // Flash for 10 seconds for error
    }
  } else {
    Serial.println("Failed to save recording to SD card.");
    turnOffLED(); // Turn LED off on error
    flashLED(10000); // Flash for 10 seconds for error
  }

  free(wav_buffer); // Free the buffer memory allocated by recordWAV
  turnOffLED();
}

// Function to connect to WiFi
void connectToWiFi() {
  Serial.println("Connecting to WiFi...");
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi connected!");
}

// Function to initialize time with a 5-second timeout
void initializeTimeWithTimeout() {
  Serial.println("Fetching time from NTP with 5-second timeout...");
  configTime(0, 0, "pool.ntp.org");

  unsigned long start = millis();
  while (time(nullptr) < 100000 && (millis() - start < 5000)) {
    delay(500);
    Serial.print(".");
  }
  Serial.println();

  if (time(nullptr) < 100000) {
    Serial.println("Time not synchronized (NTP did not respond within 5s).");
  } else {
    Serial.println("Time synchronized!");
  }
}

void turnOnLED() {
  digitalWrite(WHITE_LED_PIN, HIGH);
}

void turnOffLED() {
  digitalWrite(WHITE_LED_PIN, LOW);
}

void flashLED(int durationMs) {
  for (int i = 0; i < durationMs / 200; i++) { // Flash every 200 ms
    digitalWrite(WHITE_LED_PIN, HIGH);
    delay(100);
    digitalWrite(WHITE_LED_PIN, LOW);
    delay(100);
  }
}

// Function to save audio data to the SD card
bool saveToSDCard(const String &filename, uint8_t *buffer, size_t size) {
  File file = SD.open(filename, FILE_WRITE);
  if (!file) {
    flashLED(10000); // Flash for 10 seconds for error
    Serial.println("Failed to open file for writing!");
    return false;
  }

  if (file.write(buffer, size) != size) {
    flashLED(10000); // Flash for 10 seconds for error
    Serial.println("Failed to write audio data to file!");
    file.close();
    return false;
  }

  file.close();
  flashLED(3000); // Flash for 3 seconds during processing
  Serial.println("Audio data successfully written to SD card.");
  return true;
}

// Function to transcribe audio using Deepgram
String transcribeAudioWithDeepgram(const String &filename) {
  File audioFile = SD.open(filename, FILE_READ);
  if (!audioFile) {
    flashLED(10000); // Flash for 10 seconds for error
    Serial.println("Failed to open audio file for transcription.");
    return "";
  }

  HTTPClient http;
  http.begin(DEEPGRAM_API_URL);
  http.addHeader("Authorization", "Token " + String(DEEPGRAM_API_KEY));
  http.addHeader("Content-Type", "audio/wav");

  Serial.println("Sending POST request to Deepgram...");
  int httpResponseCode = http.sendRequest("POST", &audioFile, audioFile.size());
  audioFile.close();

  if (httpResponseCode == 200) {
    Serial.println("Received successful response from Deepgram.");
    String response = http.getString();
    http.end();

    // Parse transcription from JSON response
    DynamicJsonDocument doc(1024);
    deserializeJson(doc, response);
    String transcript = doc["results"]["channels"][0]["alternatives"][0]["transcript"].as<String>();
    Serial.println("Transcription received: " + transcript);
    return transcript;
  } else {
    Serial.printf("Deepgram transcription failed, HTTP code: %d\n", httpResponseCode);
    String errorResponse = http.getString();
    flashLED(10000); // Flash for 10 seconds for error
    Serial.println("Error Response: " + errorResponse);
    http.end();
    return "";
  }
}

// Function to generate a filename based on time, with fallback to random
String generateFilename() {
  time_t now = time(nullptr);

  // If time was never set (NTP didn't respond in time), now will be < 100000
  if (now < 100000) {
    // Generate a random-based filename
    long randNum = random(100000, 999999);
    return "/recording_" + String(randNum) + ".wav";
  } else {
    // Use the actual date/time
    struct tm timeinfo;
    localtime_r(&now, &timeinfo);

    char filename[32]; // Buffer for the formatted filename
    strftime(filename, sizeof(filename) - 4, "/recording_%Y-%m-%d_%H-%M-%S", &timeinfo);
    strcat(filename, ".wav"); // Append ".wav"

    return String(filename);
  }
}

// Function to query ChatGPT
String queryChatGPT(const String &inputText) {
  HTTPClient http;
  http.begin(CHATGPT_API_URL);
  http.addHeader("Authorization", "Bearer " + String(OPENAI_API_KEY));
  http.addHeader("Content-Type", "application/json");

  // Create JSON payload for ChatGPT API
  DynamicJsonDocument request(1024);
  request["model"] = "gpt-3.5-turbo";
  JsonArray messages = request.createNestedArray("messages");
  JsonObject userMessage = messages.createNestedObject();
  userMessage["role"] = "user";
  userMessage["content"] = inputText;

  String payload;
  serializeJson(request, payload);

  Serial.println("Sending POST request to ChatGPT...");
  int httpResponseCode = http.POST(payload);

  if (httpResponseCode == 200) {
    Serial.println("Received successful response from ChatGPT.");
    String response = http.getString();
    http.end();

    // Parse ChatGPT response
    DynamicJsonDocument doc(1024);
    deserializeJson(doc, response);
    String chatResponse = doc["choices"][0]["message"]["content"].as<String>();
    Serial.println("ChatGPT Response received: " + chatResponse);
    return chatResponse;
  } else {
    Serial.printf("ChatGPT query failed, HTTP code: %d\n", httpResponseCode);
    String errorResponse = http.getString();
    flashLED(10000); // Flash for 10 seconds for error
    Serial.println("Error Response: " + errorResponse);
    http.end();
    return "";
  }
}
