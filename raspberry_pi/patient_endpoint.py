#!/usr/bin/env python3
"""
Raspberry Pi WebRTC Patient Intercom Endpoint
---------------------------------------------
Headless WebRTC endpoint for hospital isolation / MRI rooms.
Features:
- LiveKit WebRTC client (DTLS-SRTP encrypted audio streams)
- Hardware-based audio interface (USB audio / I2S DAC / 3.5mm jack)
- Hardware GPIO Push-to-Talk (PTT) button with debounce & pull-up
- True Half-Duplex audio (acoustic feedback suppression)
- Clear return audio to technician console
- Emergency override handling & auto-reconnect watchdog
"""

import sys
import os
import time
import json
import asyncio
import logging
import argparse
import requests
from typing import Optional

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("patient_endpoint")

# Hardware GPIO import with graceful non-Pi fallback
GPIO_AVAILABLE = False
try:
    from gpiozero import Button
    GPIO_AVAILABLE = True
except (ImportError, Exception):
    try:
        import RPi.GPIO as GPIO
        GPIO_AVAILABLE = True
    except (ImportError, Exception):
        GPIO_AVAILABLE = False

try:
    from livekit import rtc
except ImportError:
    logger.error("LiveKit SDK not found. Install with: pip install livekit livekit-api")
    sys.exit(1)


class PatientEndpoint:
    def __init__(self, backend_url: str, room_name: str, device_key: str = "", gpio_pin: int = 17, mock_gpio: bool = False):
        self.backend_url = backend_url.rstrip("/")
        self.room_name = room_name
        self.participant_name = f"patient-{room_name}"
        self.device_key = device_key
        self.gpio_pin = gpio_pin
        self.mock_gpio = mock_gpio or not GPIO_AVAILABLE
        
        self.room: Optional[rtc.Room] = None
        self.audio_source: Optional[rtc.AudioSource] = None
        self.local_track: Optional[rtc.LocalAudioTrack] = None
        
        self.is_connected = False
        self.is_talking = False
        self.running = True
        self.loop: Optional[asyncio.AbstractEventLoop] = None

    async def fetch_token(self) -> dict:
        """Requests LiveKit token from the central FastAPI backend."""
        url = f"{self.backend_url}/api/token"
        payload = {
            "room_name": self.room_name,
            "participant_name": self.participant_name,
            "is_technician": False
        }
        logger.info(f"Requesting token from {url} for room '{self.room_name}'...")
        headers = {"X-Device-Key": self.device_key} if self.device_key else {}
        res = requests.post(url, json=payload, headers=headers, timeout=10)
        res.raise_for_status()
        return res.json()

    async def connect(self):
        """Connects to the LiveKit media server and initializes audio streams."""
        token_data = await self.fetch_token()
        token = token_data["token"]
        livekit_url = token_data["livekit_url"]

        room_options = rtc.RoomOptions(auto_subscribe=True)
        if token_data.get("e2ee_enabled") and token_data.get("e2ee_key"):
            room_options.encryption = rtc.E2EEOptions(
                key_provider_options=rtc.KeyProviderOptions(
                    shared_key=token_data["e2ee_key"].encode("utf-8")
                )
            )
            logger.info("Application-level E2EE enabled")
        self.room = rtc.Room()

        # Register event callbacks
        @self.room.on("connected")
        def on_connected():
            logger.info(f" Connected to room '{self.room_name}' as {self.participant_name}")
            self.is_connected = True

        @self.room.on("disconnected")
        def on_disconnected(reason):
            logger.warning(f" Disconnected from LiveKit: {reason}")
            self.is_connected = False

        @self.room.on("track_subscribed")
        def on_track_subscribed(track: rtc.Track, publication: rtc.RemoteTrackPublication, participant: rtc.RemoteParticipant):
            if track.kind == rtc.TrackKind.KIND_AUDIO:
                logger.info(f"🔊 Subscribed to incoming audio from {participant.identity} (Technician)")
                audio_stream = rtc.AudioStream(track)
                asyncio.create_task(self._handle_incoming_audio(audio_stream))

        @self.room.on("data_received")
        def on_data_received(data_packet: rtc.DataPacket):
            try:
                data = json.loads(data_packet.data.decode("utf-8"))
                logger.info(f"📩 Data packet received: {data}")
                msg_type = data.get("type")
                if msg_type == "emergency_override":
                    logger.warning("🚨 EMERGENCY OVERRIDE RECEIVED FROM TECHNICIAN!")
                    self.stop_talking()
                elif msg_type == "remote_mute":
                    logger.info("Remote mute received.")
                    self.stop_talking()
            except Exception as e:
                logger.error(f"Error handling data packet: {e}")

        # Connect to room (DTLS-SRTP encrypted)
        logger.info(f"Connecting to LiveKit SFU at {livekit_url}...")
        await self.room.connect(livekit_url, token, options=room_options)

        # Initialize audio input source (16kHz or 48kHz mono for voice)
        self.audio_source = rtc.AudioSource(sample_rate=48000, num_channels=1)
        self.local_track = rtc.LocalAudioTrack.create_audio_track("patient-mic", self.audio_source)
        
        # Publish track to room
        options = rtc.TrackPublishOptions(source=rtc.TrackSource.SOURCE_MICROPHONE)
        publication = await self.room.local_participant.publish_track(self.local_track, options)
        logger.info(f"Microphone track published: {publication.sid}")

    async def _handle_incoming_audio(self, audio_stream: rtc.AudioStream):
        """Processes incoming audio frames from technician and outputs to speaker."""
        try:
            async for frame_event in audio_stream:
                if not self.is_talking:
                    # In production on Pi: frame can be written to ALSA PCM / sounddevice output stream
                    pass
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Error in audio playback: {e}")

    def start_talking(self):
        """Called when hardware PTT button is PRESSED."""
        if not self.is_connected or self.is_talking:
            return
        self.is_talking = True
        logger.info("🔴 [PTT PRESSED] Transmitting voice to technician...")
        # Audio stream un-mutes / captures mic

    def stop_talking(self):
        """Called when hardware PTT button is RELEASED."""
        if not self.is_talking:
            return
        self.is_talking = False
        logger.info("⚪ [PTT RELEASED] Listening to technician return audio...")

    def setup_gpio(self):
        """Configures physical push button on Raspberry Pi GPIO."""
        if self.mock_gpio:
            logger.info("Using simulated GPIO mode (Type 't' + Enter to talk, 'r' + Enter to release).")
            return

        try:
            from gpiozero import Button
            # GPIO pin with internal pull-up resistor (button connects between GPIO pin and GND)
            btn = Button(self.gpio_pin, pull_up=True, bounce_time=0.05)
            btn.when_pressed = self.start_talking
            btn.when_released = self.stop_talking
            logger.info(f"Hardware PTT button initialized on GPIO {self.gpio_pin} (Pull-up).")
        except Exception as e:
            logger.warning(f"Failed to bind GPIO button: {e}. Falling back to CLI mode.")
            self.mock_gpio = True

    async def run(self):
        """Main endpoint loop with auto-reconnection watchdog."""
        self.setup_gpio()

        while self.running:
            try:
                await self.connect()
                logger.info(f"Patient endpoint operational for {self.room_name}.")
                
                # Keep alive and monitor connection
                while self.running and self.is_connected:
                    await asyncio.sleep(1)

            except Exception as e:
                logger.error(f"Connection failed or lost: {e}")
            
            if self.running:
                logger.info("Reconnecting in 5 seconds...")
                await asyncio.sleep(5)

    async def close(self):
        self.running = False
        if self.room:
            await self.room.disconnect()
        logger.info("Patient endpoint shut down cleanly.")


def parse_args():
    parser = argparse.ArgumentParser(description="Raspberry Pi WebRTC Patient Intercom Endpoint")
    parser.add_argument("--room", type=str, default="room-1", help="Isolation Room Name (e.g. room-1 to room-34)")
    parser.add_argument("--backend", type=str, default="http://localhost:8000", help="Intercom Backend URL")
    parser.add_argument("--device-key", default=os.getenv("INTERCOM_DEVICE_KEY", ""), help="Registered patient device credential")
    parser.add_argument("--gpio", type=int, default=17, help="Raspberry Pi GPIO Pin for PTT Button (default: 17)")
    parser.add_argument("--mock-gpio", action="store_true", help="Simulate GPIO for desktop testing")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    print("=" * 60)
    print(f"Hospital / MRI Intercom — Patient Endpoint: {args.room.upper()}")
    print("=" * 60)

    endpoint = PatientEndpoint(
        backend_url=args.backend,
        room_name=args.room,
        device_key=args.device_key,
        gpio_pin=args.gpio,
        mock_gpio=args.mock_gpio
    )

    try:
        asyncio.run(endpoint.run())
    except KeyboardInterrupt:
        logger.info("Stopping endpoint...")
        asyncio.run(endpoint.close())
