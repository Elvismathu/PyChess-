# PyChess Updates - Theme-Aware Glowing Border Animation 🌟

## New Visual Features Added

### 🎆 Animated Theme-Aware Glowing Border
A stunning **animated glowing border** now surrounds the chess board with colors that **automatically adapt to your current theme**!

#### Key Features:
- **🎨 Theme Integration**: Glow colors automatically match and enhance your current theme
- **Pulsing Animation**: The glow pulses smoothly using a sine wave function
- **Multi-layer Glow**: 8 layers of semi-transparent borders create a realistic blur/glow effect
- **Adaptive Sizing**: Glow width scales automatically based on board size (works in both windowed and fullscreen)
- **Smart Color Extraction**: Intelligently blends theme's highlight colors for harmonious effects
- **Brightness Enhancement**: Automatically brightens and saturates colors for vibrant glow
- **Always Active**: The glow is always visible during gameplay, including:
  - Main game loop
  - During AI thinking
  - When dragging pieces
  - In both windowed and fullscreen modes

#### How Theme-Aware Colors Work:
The glow system intelligently extracts colors from your current theme:
1. **Extracts** the light and dark trace colors (highlight colors)
2. **Blends** them together for a harmonious base color
3. **Enhances** brightness (40% boost) for visibility
4. **Boosts** saturation (20% boost) for vibrancy
5. **Pulses** between enhanced and base colors smoothly

**Examples of Theme-Specific Glows:**
- **Green Theme** → Golden-yellow glow
- **Brown Theme** → Warm amber glow
- **Blue Theme** → Cool cyan-blue glow
- **Gray Theme** → Teal-blue glow
- **Pink Rose** → Deep burgundy glow
- **Moss** → Bright golden-yellow glow
- **Orange** → Turquoise-teal glow
- **Persian** → Olive-green glow
- **Royal** → Soft peach-bone glow
- **Lake** → Vibrant golden glow
- **Olive** → Champagne-cream glow
- **Black Olive** → Soft lavender glow
- **Mint** → Deep wine-red glow

Each theme gets its own unique, complementary glow color!

#### Technical Details:
- **Animation Speed**: Configurable via `self.glow_time += 0.05` (increase for faster, decrease for slower)
- **Glow Layers**: 8 layers with varying transparency create depth
- **Border Thickness**: Dynamically calculated as 15% of square size
- **Performance**: Optimized rendering with alpha blending

### 🎨 13 Color Themes
Previously added 9 new beautiful color palettes (see THEMES_GUIDE.md):
1. Green (original)
2. Brown (original)
3. Blue (original)  
4. Gray (original)
5. Pink Rose & Citron & Black Bean
6. Moss & Mustard & Eggshell
7. Orange & Jet & Moonstone
8. Persian Orange & Platinum & Dark Moss
9. Royal Blue & Powder Blue & Bone
10. Lake Blue & Flame & Saffron
11. Olive & Ecru & Champagne
12. Black Olive & Pearl & Lilac
13. Mint & White Smoke & Claret

## How to Customize

### Adjust Animation Speed
In `main.py`, line ~298:
```python
self.glow_time += 0.05  # Change this value
# 0.03 = slower, smoother
# 0.08 = faster, more energetic
```

### Override Theme Colors (Optional)
If you want a fixed color instead of theme-aware colors, modify the `draw_glowing_border` method (~line 154-195).

**Replace the theme extraction section with:**
```python
# Fixed color example (uncomment to use)
# glow_bright = (255, 0, 255)    # Bright magenta
# glow_dark = (200, 0, 200)      # Dark magenta
# glow_color = glow_bright  # Remove theme logic
```

**Fixed Color Suggestions:**
- Electric Blue: `(0, 180, 255)` and `(0, 120, 200)`
- Neon Green: `(0, 255, 100)` and `(0, 200, 80)`
- Golden: `(255, 215, 0)` and `(200, 165, 0)`
- Cyan: `(0, 255, 255)` and `(0, 200, 200)`
- Purple: `(148, 0, 211)` and `(100, 0, 150)`
- Hot Pink: `(255, 105, 180)` and `(200, 80, 140)`

### Adjust Brightness Enhancement
In the `draw_glowing_border` method (~line 177):
```python
glow_bright = enhance_brightness((blend_r, blend_g, blend_b), 1.4)
# Change 1.4 to higher (brighter) or lower (dimmer)
# 1.2 = subtle, 1.6 = very bright
```

### Adjust Saturation Boost
In the `boost_saturation` function (~line 190):
```python
boost = 1.2
# Change 1.2 to adjust saturation intensity
# 1.0 = no boost, 1.5 = very saturated
```

### Adjust Glow Intensity
In the `draw_glowing_border` method (~line 176):
```python
alpha = int(30 + (pulse * 40)) * (i / num_layers)
# First number (30): Base transparency
# Second number (40): Pulse variation range
# Increase both for brighter glow
```

### Change Number of Glow Layers
In the `draw_glowing_border` method (~line 172):
```python
num_layers = 8  # More layers = smoother glow (but slower)
                # Fewer layers = sharper glow (but faster)
```

## Controls Reminder
- **'t'** - Cycle through 13 color themes
- **'a'** - Toggle PVP/AI mode
- **'3'/'4'** - Set AI depth
- **'r'** - Reset game
- **'f'** - Fullscreen mode
- **'w'** - Windowed mode
- **'Esc'/'F11'** - Exit fullscreen

## Performance Notes
- The glowing border uses alpha blending and multiple layers
- On older systems, reduce `num_layers` from 8 to 4-5 for better performance
- The effect is optimized to scale with board size
- No noticeable performance impact on modern hardware

## Files Modified
1. `src/main.py`:
   - Added `self.glow_time` variable for animation timing
   - Added `draw_glowing_border()` method with **theme-aware color extraction**
   - Color extraction from `theme.trace.light` and `theme.trace.dark`
   - Brightness enhancement algorithm (40% boost)
   - Saturation boosting algorithm (20% boost)
   - Integrated glow rendering in main loop and AI thinking screen

## Technical Implementation Details

### Color Extraction Algorithm:
```
1. Extract theme.trace.light and theme.trace.dark (RGB or hex)
2. Parse hex to RGB if needed
3. Blend: avg_color = (light + dark) / 2
4. Enhance brightness: bright = avg_color * 1.4
5. Boost saturation: increase dominant channel, reduce others
6. Pulse: interpolate between base and bright based on sine wave
```

### Performance:
- Theme color extraction happens once per frame
- Color parsing handles both RGB tuples and hex strings
- Optimized to reuse the same algorithm for all 13 themes
- No performance impact compared to fixed-color version

---

**Enjoy your visually enhanced PyChess experience with theme-synchronized glowing borders!** 🎮✨
