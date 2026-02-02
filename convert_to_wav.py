"""Convert raw Lyria audio to proper WAV format."""
import wave
import struct

# Lyria audio specs (from Google's docs)
SAMPLE_RATE = 24000  # 24kHz
CHANNELS = 1  # Mono
SAMPLE_WIDTH = 2  # 16-bit

input_file = 'exports/lyria_20260202_132035.wav'
output_file = 'exports/jazz_music_proper.wav'

print(f'🔧 Converting {input_file} to proper WAV format...')

# Read raw audio data
with open(input_file, 'rb') as f:
    raw_audio = f.read()

print(f'   Raw data size: {len(raw_audio)} bytes')

# Create proper WAV file
with wave.open(output_file, 'wb') as wav:
    wav.setnchannels(CHANNELS)
    wav.setsampwidth(SAMPLE_WIDTH)
    wav.setframerate(SAMPLE_RATE)
    wav.writeframes(raw_audio)

print(f'✅ Created: {output_file}')
print(f'   Duration: {len(raw_audio) / (SAMPLE_RATE * CHANNELS * SAMPLE_WIDTH):.1f}s')
