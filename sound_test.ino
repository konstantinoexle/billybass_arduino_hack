#include <SoftwareSerial.h>
#include <DFRobotDFPlayerMini.h>

SoftwareSerial mySerial(10, 11);
DFRobotDFPlayerMini player;

void setup() {
  Serial.begin(115200);
  mySerial.begin(9600);

  delay(2000);

  Serial.println("BOOTED");
  Serial.println("Starting DFPlayer...");

  if (!player.begin(mySerial)) {
    Serial.println("DFPlayer NOT detected");
  } else {
    Serial.println("DFPlayer online");
    player.volume(15);
    Serial.println("PLAYING TRACK 1");
    player.play(1);

    

    Serial.println("PLAY command sent");
  }
}

void loop() {
}
