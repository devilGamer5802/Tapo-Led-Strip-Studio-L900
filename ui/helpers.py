import colorsys

def get_color_name(h, s):
    if s < 15: return "White / Frost"
    if h < 15 or h >= 345: return "Vivid Red"
    elif h < 45: return "Sunset Orange"
    elif h < 75: return "Lemon Yellow"
    elif h < 165: return "Neon Green"
    elif h < 210: return "Ice Cyan"
    elif h < 285: return "Deep Blue"
    else: return "Cyberpunk Pink"

def hsv_to_hex(h, s, v):
    r, g, b = colorsys.hsv_to_rgb(h/360.0, s/100.0, v/100.0)
    return f"#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}".upper()
