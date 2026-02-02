"""Create a simple audio visualization image."""
import wave
import struct
from PIL import Image, ImageDraw

print('🎨 Creating audio visualization...')

# Read audio file
audio_file = 'exports/lyria_20260202_132035.wav'
with wave.open(audio_file, 'rb') as wf:
    frames = wf.readframes(wf.getnframes())
    sample_rate = wf.getframerate()
    duration = wf.getnframes() / sample_rate
    print(f'   Duration: {duration:.1f}s, Sample rate: {sample_rate}Hz')

# Create visualization image
width, height = 1280, 720
img = Image.new('RGB', (width, height), color=(20, 20, 40))
draw = ImageDraw.Draw(img)

# Draw title
draw.text((50, 50), 'AI Generated Jazz Music', fill=(200, 200, 255))
draw.text((50, 100), 'Smooth Jazz Piano Trio - Google Lyria', fill=(150, 150, 200))

# Draw waveform
samples = struct.unpack(f'{len(frames)//2}h', frames)
step = max(1, len(samples) // width)
for x in range(width):
    idx = x * step
    if idx < len(samples):
        y = height//2 + samples[idx] // 500
        draw.line([(x, height//2), (x, y)], fill=(100, 200, 255), width=1)

img.save('exports/music_viz.png')
print('✅ Saved: exports/music_viz.png')
