"""Create a simple cover art for the music."""
from PIL import Image, ImageDraw, ImageFont

print('🎨 Creating music cover art...')

# Create image
width, height = 1280, 720
img = Image.new('RGB', (width, height), color=(15, 25, 45))
draw = ImageDraw.Draw(img)

# Gradient background
for y in range(height):
    r = int(15 + (y / height) * 40)
    g = int(25 + (y / height) * 60)
    b = int(45 + (y / height) * 80)
    draw.line([(0, y), (width, y)], fill=(r, g, b))

# Add decorative elements (circles for musical notes effect)
import random
random.seed(42)
for _ in range(50):
    x = random.randint(0, width)
    y = random.randint(0, height)
    r = random.randint(5, 30)
    alpha = random.randint(20, 80)
    color = (100, 150, 255, alpha)
    draw.ellipse([x-r, y-r, x+r, y+r], outline=(100, 150, 255), width=2)

# Add text
try:
    font_large = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 80)
    font_medium = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 40)
    font_small = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 30)
except:
    font_large = font_medium = font_small = None

# Title
draw.text((width//2, 200), 'AI GENERATED JAZZ', fill=(200, 220, 255), 
          font=font_large, anchor='mm')
draw.text((width//2, 300), 'Smooth Jazz Piano Trio', fill=(150, 180, 220), 
          font=font_medium, anchor='mm')

# Details
draw.text((width//2, 450), 'Generated with Google Lyria', fill=(120, 150, 200), 
          font=font_small, anchor='mm')
draw.text((width//2, 500), 'Duration: 20 seconds | BPM: ~95', fill=(100, 130, 180), 
          font=font_small, anchor='mm')
draw.text((width//2, 550), 'Prompt: "Smooth jazz piano trio, relaxed mood"', fill=(100, 130, 180), 
          font=font_small, anchor='mm')

# Save
output = 'exports/music_cover.png'
img.save(output)
print(f'✅ Saved: {output}')
print('\n💡 Alternative video creation options:')
print('   1. Upload audio + image to YouTube (creates video automatically)')
print('   2. Use online tools: Kapwing, Canva, Adobe Express (free tiers)')
print('   3. Upload to YouTube Studio with static image')
