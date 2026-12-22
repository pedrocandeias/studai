#include "Arduino.h"
#include "WiFi.h"
#include "Audio.h"     // For Google TTS and audio playback
#include "secrets.h"      // WiFi and API keys (see secrets.example.h)

// Pins for MAX98357A (Audio Output)
#define I2S_BCLK D4   // Bit Clock
#define I2S_LRC  D5    // Left/Right Clock
#define I2S_DOUT D7   // Data Out

Audio audio; // Audio instance

// WiFi credentials
const char* ssid = SECRET_WIFI_SSID;
const char* password = SECRET_WIFI_PASSWORD;

// TTS text and language
const char* tts_text = "Banana";
const char* tts_language = "pt"; // Portuguese language for Google TTS

void setup() {
  Serial.begin(115200);

  // Connect to WiFi
  Serial.println("Connecting to WiFi...");
  WiFi.disconnect();
  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi connected!");

  // Initialize I2S for audio playback
  audio.setPinout(I2S_BCLK, I2S_LRC, I2S_DOUT);
  audio.setVolume(50); // Set volume (0-100)

  // Start playback for the first time
  audio.connecttospeech(tts_text, tts_language);
}

void loop() {
  // Check and restart playback when finished
  if (!audio.isRunning()) {
    Serial.println("Restarting TTS playback...");
    audio.connecttospeech(tts_text, tts_language);
  }

  // Handle audio processing
  audio.loop();
}

/*
// Optional: Debug callback for audio information
void audio_info(const char *info) {
  Serial.print("audio_info: ");
  Serial.println(info);
}
*/