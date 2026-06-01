import wave
import numpy as np
import struct
import serial
import time

class WavToMotorParser:
    def __init__(self, serial_port='/dev/ttyACM0', baud_rate=9600, sensitivity=1.0):
        """
        Initialize the parser with Arduino serial connection.
        
        Args:
            serial_port: Serial port for Arduino connection
            baud_rate: Baud rate for serial communication
            sensitivity: Sensitivity multiplier for motor control (0.0-1.0)
        """
        self.ser = serial.Serial(serial_port, baud_rate, timeout=1)
        self.sensitivity = sensitivity
        time.sleep(2)  # Wait for Arduino to initialize
    
    def read_wav_file(self, filepath):
        """
        Read WAV file and extract audio frames.
        
        Args:
            filepath: Path to WAV file
            
        Returns:
            tuple: (frames, frame_rate, n_channels, sample_width)
        """
        with wave.open(filepath, 'rb') as wav_file:
            n_channels = wav_file.getnchannels()
            sample_width = wav_file.getsampwidth()
            frame_rate = wav_file.getframerate()
            n_frames = wav_file.getnframes()
            
            frames = wav_file.readframes(n_frames)
            
        return frames, frame_rate, n_channels, sample_width
    
    def extract_volume_levels(self, frames, sample_width, n_channels, window_size=2048):
        """
        Extract volume levels from audio frames in chunks.
        
        Args:
            frames: Raw audio frames
            sample_width: Bytes per sample
            n_channels: Number of audio channels
            window_size: Number of samples per volume calculation
            
        Returns:
            list: Volume levels (0-255)
        """
        volume_levels = []
        
        # Convert bytes to numpy array of audio samples
        audio_data = np.frombuffer(frames, dtype=np.int16)
        
        # If stereo, take average of both channels
        if n_channels == 2:
            audio_data = audio_data.reshape(-1, 2)
            audio_data = np.mean(audio_data, axis=1)
        
        # Calculate volume in windows
        for i in range(0, len(audio_data), window_size):
            chunk = audio_data[i:i + window_size]
            if len(chunk) > 0:
                # RMS (Root Mean Square) for volume calculation
                rms = np.sqrt(np.mean(chunk ** 2))
                # Normalize to 0-255 range
                volume = int(min(255, (rms / 32768) * 255 * self.sensitivity))
                volume_levels.append(volume)
        
        return volume_levels
    
    def send_motor_command(self, motor1_speed, motor2_speed):
        """
        Send motor control command to Arduino.
        
        Args:
            motor1_speed: Speed for motor 1 (0-255)
            motor2_speed: Speed for motor 2 (0-255)
        """
        motor1_speed = max(0, min(255, int(motor1_speed)))
        motor2_speed = max(0, min(255, int(motor2_speed)))
        
        # Format: "M<motor1>,<motor2>\n"
        command = f"M{motor1_speed},{motor2_speed}\n"
        self.ser.write(command.encode())
    
    def apply_motor_control(self, volume_levels, delay_ms=50):
        """
        Apply motor control based on volume levels.
        
        Args:
            volume_levels: List of volume levels (0-255)
            delay_ms: Delay between motor commands in milliseconds
        """
        for volume in volume_levels:
            # Motor 1: Direct volume control
            motor1 = volume
            
            # Motor 2: Offset/delayed response for variation
            motor2 = max(0, volume - 50)
            
            self.send_motor_command(motor1, motor2)
            time.sleep(delay_ms / 1000.0)
    
    def parse_wav_to_motors(self, filepath, delay_ms=50):
        """
        Main function to parse WAV file and control motors.
        
        Args:
            filepath: Path to WAV file
            delay_ms: Delay between motor commands in milliseconds
        """
        print(f"Reading WAV file: {filepath}")
        frames, frame_rate, n_channels, sample_width = self.read_wav_file(filepath)
        
        print(f"Sample rate: {frame_rate} Hz, Channels: {n_channels}")
        
        volume_levels = self.extract_volume_levels(frames, sample_width, n_channels)
        
        print(f"Extracted {len(volume_levels)} volume levels")
        print("Starting motor control...")
        
        self.apply_motor_control(volume_levels, delay_ms)
        
        print("Motor control completed")
    
    def close(self):
        """Close serial connection."""
        if self.ser.is_open:
            self.ser.close()


if __name__ == "__main__":
    # Example usage
    try:
        parser = WavToMotorParser(serial_port='/dev/ttyACM0', baud_rate=9600, sensitivity=0.8)
        parser.parse_wav_to_motors('audio.wav', delay_ms=50)
        parser.close()
    except Exception as e:
        print(f"Error: {e}")
