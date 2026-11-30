"""Generate high-resolution SVG, PNG, and multi-size ICO favicons for Recare."""
import os
from PIL import Image, ImageDraw

SVG_CONTENT = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <defs>
    <linearGradient id="recareGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#10b981" />
      <stop offset="100%" stop-color="#047857" />
    </linearGradient>
    <filter id="shadow" x="-10%" y="-10%" width="120%" height="120%">
      <feDropShadow dx="0" dy="2" stdDeviation="2" flood-opacity="0.25"/>
    </filter>
  </defs>
  <!-- Background rounded squircle -->
  <rect width="64" height="64" rx="16" fill="url(#recareGrad)" />
  <!-- Eye contour -->
  <path d="M 11 32 C 18 19, 46 19, 53 32 C 46 45, 18 45, 11 32 Z" 
        fill="none" 
        stroke="#ffffff" 
        stroke-width="5" 
        stroke-linecap="round" 
        stroke-linejoin="round" />
  <!-- Iris & Pupil -->
  <circle cx="32" cy="32" r="7.5" fill="#ffffff" />
  <circle cx="32" cy="32" r="3.8" fill="#047857" />
</svg>'''

def draw_logo(size: int) -> Image.Image:
    # Render at 4x for smooth supersampling
    scale = 4
    dim = size * scale
    img = Image.new("RGBA", (dim, dim), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Background rounded rectangle
    rx = int(dim * 0.25)
    # Emerald Gradient simulation (blend from #10b981 to #047857)
    # 10b981 = (16, 185, 129), 047857 = (4, 120, 87)
    mask = Image.new("L", (dim, dim), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.rounded_rectangle([0, 0, dim - 1, dim - 1], radius=rx, fill=255)

    base = Image.new("RGBA", (dim, dim), (0, 0, 0, 0))
    for y in range(dim):
        t = y / max(dim - 1, 1)
        r = int(16 * (1 - t) + 4 * t)
        g = int(185 * (1 - t) + 120 * t)
        b = int(129 * (1 - t) + 87 * t)
        for x in range(dim):
            diag_t = (x + y) / (2 * dim)
            dr = int(16 * (1 - diag_t) + 4 * diag_t)
            dg = int(185 * (1 - diag_t) + 120 * diag_t)
            db = int(129 * (1 - diag_t) + 87 * diag_t)
            base.putpixel((x, y), (dr, dg, db, 255))
    
    img.paste(base, (0, 0), mask)
    draw = ImageDraw.Draw(img)

    # 2. Eye contour
    # Approximate bezier curve points for eye
    cx, cy = dim / 2.0, dim / 2.0
    stroke_w = max(1, int(dim * 0.08))

    # Outer eye oval points
    eye_w = dim * 0.35
    eye_h = dim * 0.20
    # Top and bottom arcs
    draw.arc([cx - eye_w, cy - eye_h * 1.5, cx + eye_w, cy + eye_h * 1.5], start=25, end=155, fill=(255, 255, 255, 255), width=stroke_w)
    draw.arc([cx - eye_w, cy - eye_h * 1.5, cx + eye_w, cy + eye_h * 1.5], start=205, end=335, fill=(255, 255, 255, 255), width=stroke_w)

    # 3. Iris (White circle)
    iris_r = dim * 0.125
    draw.ellipse([cx - iris_r, cy - iris_r, cx + iris_r, cy + iris_r], fill=(255, 255, 255, 255))

    # 4. Pupil (Dark Emerald)
    pupil_r = dim * 0.065
    draw.ellipse([cx - pupil_r, cy - pupil_r, cx + pupil_r, cy + pupil_r], fill=(4, 120, 87, 255))

    # Downsample with Lanczos for anti-aliasing
    return img.resize((size, size), Image.Resampling.LANCZOS)

def main():
    root = "/home/ai-apostle/Projects/recare"
    targets = [
        os.path.join(root, "apps/extension/public"),
        os.path.join(root, "apps/web/public"),
        os.path.join(root, "backend/app/static"),
    ]

    # Generate images at standard sizes
    sizes = [16, 32, 48, 64, 128, 256]
    images = {s: draw_logo(s) for s in sizes}

    for target_dir in targets:
        os.makedirs(target_dir, exist_ok=True)
        
        # Save SVG
        svg_path = os.path.join(target_dir, "favicon.svg")
        with open(svg_path, "w", encoding="utf-8") as f:
            f.write(SVG_CONTENT)

        # Save main favicon PNG
        images[32].save(os.path.join(target_dir, "favicon.png"), format="PNG")
        images[128].save(os.path.join(target_dir, "logo.png"), format="PNG")

        # Save multi-size favicon.ico (16, 32, 48)
        ico_path = os.path.join(target_dir, "favicon.ico")
        images[32].save(
            ico_path,
            format="ICO",
            sizes=[(16, 16), (32, 32), (48, 48)],
            append_images=[images[16], images[48]],
        )

        # Save extension specific icons
        for s in [16, 32, 48, 128]:
            images[s].save(os.path.join(target_dir, f"icon-{s}.png"), format="PNG")

        print(f"Generated favicons and logos in: {target_dir}")

if __name__ == "__main__":
    main()
