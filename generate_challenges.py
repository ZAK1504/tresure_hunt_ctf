"""Generate 5 phone-solvable medium-difficulty treasure hunt challenges.

Outputs in the current directory:
  1. challenge1_transmission.wav  (Audio Morse -> Hex -> Caesar)
  2. challenge2_shadows.png       (Low-contrast image -> Reverse + Caesar)
  3. challenge3_spectrogram.wav   (Audio Spectrogram -> Vigenere)
  4. challenge4_qr_puzzle.png     (Scrambled 2x2 QR -> Base64 -> Atbash)
  5. challenge5_artifact.png      (Pigpen Symbols -> 3-Rail Fence)

Customize the 5 answers in the CONFIG block below and re-run to regenerate.
"""

from __future__ import annotations

import base64
import json
import math
import os
import wave
from pathlib import Path

import numpy as np
import qrcode
from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# CONFIG: Customize your 5 clue words here (uppercase A-Z only)
# ---------------------------------------------------------------------------
CONFIG = {
    "ch1_word": "ORACLE",
    "ch1_caesar_shift": 6,
    "ch2_word": "SOLARIS",
    "ch2_caesar_shift": 7,
    "ch3_word": "VORTEX",
    "ch3_vigenere_key": "ECHO",
    "ch4_word": "PHOENIX",
    "ch5_word": "CITADEL",
    "ch5_rails": 3,
}

OUT_DIR = Path(__file__).resolve().parent / "public" / "challenges"
OUT_DIR.mkdir(parents=True, exist_ok=True)

MORSE_TABLE = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".",
    "F": "..-.", "G": "--.", "H": "....", "I": "..", "J": ".---",
    "K": "-.-", "L": ".-..", "M": "--", "N": "-.", "O": "---",
    "P": ".--.", "Q": "--.-", "R": ".-.", "S": "...", "T": "-",
    "U": "..-", "V": "...-", "W": ".--", "X": "-..-", "Y": "-.--",
    "Z": "--..",
    "0": "-----", "1": ".----", "2": "..---", "3": "...--", "4": "....-",
    "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----.",
}


# ---------------------------------------------------------------------------
# Cipher Helpers
# ---------------------------------------------------------------------------
def caesar_encrypt(text: str, shift: int) -> str:
    """Shift uppercase ASCII letters by `shift` positions."""
    return "".join(
        chr((ord(c) - 65 + shift) % 26 + 65) if "A" <= c <= "Z" else c
        for c in text.upper()
    )


def vigenere_encrypt(text: str, key: str) -> str:
    """Encrypt uppercase ASCII letters using Vigenere cipher."""
    key_shifts = [ord(k) - 65 for k in key.upper() if "A" <= k <= "Z"]
    out = []
    idx = 0
    for c in text.upper():
        if "A" <= c <= "Z":
            out.append(chr((ord(c) - 65 + key_shifts[idx % len(key_shifts)]) % 26 + 65))
            idx += 1
        else:
            out.append(c)
    return "".join(out)


def atbash_transform(text: str) -> str:
    """Apply symmetric Atbash (A<->Z, B<->Y, ...) to uppercase letters."""
    return "".join(
        chr(90 - (ord(c) - 65)) if "A" <= c <= "Z" else c
        for c in text.upper()
    )


def rail_fence_encrypt(text: str, rails: int) -> str:
    """Encrypt text using a zig-zag Rail Fence cipher."""
    if rails <= 1:
        return text
    buckets = [[] for _ in range(rails)]
    rail, step = 0, 1
    for ch in text:
        buckets[rail].append(ch)
        if rail == 0:
            step = 1
        elif rail == rails - 1:
            step = -1
        rail += step
    return "".join("".join(row) for row in buckets)


def load_font(size: int, bold: bool = True) -> ImageFont.ImageFont:
    """Load a crisp TrueType font on Windows/Linux/macOS with safe fallback."""
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/consolab.ttf" if bold else "C:/Windows/Fonts/consola.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "DejaVuSans-Bold.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def save_wav_mono(path: Path, samples: np.ndarray, sample_rate: int = 22050) -> None:
    """Normalize float samples in [-1, 1] and save as 16-bit PCM mono WAV."""
    peak = np.max(np.abs(samples))
    if peak > 0:
        samples = samples / peak * 0.85
    pcm = (np.clip(samples, -1.0, 1.0) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())


# ---------------------------------------------------------------------------
# Challenge 1: Audio Morse -> Hex -> Caesar
# ---------------------------------------------------------------------------
def build_challenge_1() -> dict:
    word = CONFIG["ch1_word"].upper()
    shift = CONFIG["ch1_caesar_shift"]
    caesar_text = caesar_encrypt(word, shift)
    hex_payload = " ".join(f"{ord(c):02X}" for c in caesar_text)

    sr = 22050
    freq = 750.0
    dit = 0.085  # ~14 WPM: clear for human ear & mobile Morse decoders
    dah = 3 * dit
    intra_gap = dit
    char_gap = 3.5 * dit
    word_gap = 7.5 * dit

    def tone(dur: float) -> np.ndarray:
        n = int(sr * dur)
        t = np.arange(n) / sr
        sig = np.sin(2 * np.pi * freq * t)
        ramp = min(int(0.008 * sr), n // 4)
        if ramp > 0:
            env = np.ones(n)
            env[:ramp] = np.linspace(0, 1, ramp)
            env[-ramp:] = np.linspace(1, 0, ramp)
            sig *= env
        return sig

    def silence(dur: float) -> np.ndarray:
        return np.zeros(int(sr * dur))

    chunks = [silence(0.6)]
    words = hex_payload.split(" ")
    for w_idx, token in enumerate(words):
        for c_idx, ch in enumerate(token):
            code = MORSE_TABLE[ch]
            for s_idx, sym in enumerate(code):
                chunks.append(tone(dit if sym == "." else dah))
                if s_idx < len(code) - 1:
                    chunks.append(silence(intra_gap))
            if c_idx < len(token) - 1:
                chunks.append(silence(char_gap))
        if w_idx < len(words) - 1:
            chunks.append(silence(word_gap))
    chunks.append(silence(0.6))

    audio = np.concatenate(chunks)
    out_path = OUT_DIR / "challenge1_transmission.wav"
    save_wav_mono(out_path, audio, sr)
    return {
        "file": out_path.name,
        "morse_decoded": hex_payload,
        "hex_decoded": caesar_text,
        "answer": word,
        "duration_s": round(len(audio) / sr, 2),
    }


# ---------------------------------------------------------------------------
# Challenge 2: Dark Contrast Image -> Clock Shift + Reverse + Caesar
# ---------------------------------------------------------------------------
def build_challenge_2() -> dict:
    word = CONFIG["ch2_word"].upper()
    shift = CONFIG["ch2_caesar_shift"]
    reversed_word = word[::-1]
    cipher_text = caesar_encrypt(reversed_word, shift)

    w, h = 900, 600
    rng = np.random.default_rng(42)
    # Dark textured base (values 2..8) so normal brightness looks pitch dark
    base = rng.integers(2, 9, size=(h, w, 3), dtype=np.uint8)
    img = Image.fromarray(base, mode="RGB")

    # Draw hidden layer on a binary mask, then blend subtle +10 intensity
    mask = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(mask)

    # Analog clock showing exact hour = shift (7 o'clock)
    cx, cy, radius = 450, 195, 110
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), outline=255, width=6)
    for hr in range(12):
        ang = math.radians(hr * 30 - 90)
        r_in = radius - (20 if hr % 3 == 0 else 12)
        r_out = radius - 4
        draw.line(
            (cx + r_in * math.cos(ang), cy + r_in * math.sin(ang),
             cx + r_out * math.cos(ang), cy + r_out * math.sin(ang)),
            fill=255,
            width=5 if hr % 3 == 0 else 3,
        )
    # Label 12, 3, 6, 9 for zero ambiguity
    f_num = load_font(22, bold=True)
    for label, hr in [("12", 0), ("3", 3), ("6", 6), ("9", 9)]:
        ang = math.radians(hr * 30 - 90)
        tx = cx + (radius - 36) * math.cos(ang)
        ty = cy + (radius - 36) * math.sin(ang)
        draw.text((tx, ty), label, fill=255, font=f_num, anchor="mm")

    # Minute hand -> 12, Hour hand -> `shift`
    min_ang = math.radians(-90)
    hr_ang = math.radians(shift * 30 - 90)
    draw.line((cx, cy, cx + 78 * math.cos(min_ang), cy + 78 * math.sin(min_ang)), fill=255, width=5)
    draw.line((cx, cy, cx + 52 * math.cos(hr_ang), cy + 52 * math.sin(hr_ang)), fill=255, width=8)
    draw.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=255)

    # Hidden cipher text & reverse arrow cue
    f_big = load_font(72, bold=True)
    f_small = load_font(30, bold=True)
    draw.text((cx, 390), cipher_text, fill=255, font=f_big, anchor="mm")
    draw.text((cx, 470), "<< MIRRORED BACKWARDS <<", fill=255, font=f_small, anchor="mm")

    # Composite subtle +6 luminance boost where mask > 128 (invisible normally, pops on boost)
    arr = np.array(img, dtype=np.int16)
    m_arr = np.array(mask) > 128
    arr[m_arr] += 6
    final_img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")

    out_path = OUT_DIR / "challenge2_shadows.png"
    final_img.save(out_path)
    return {
        "file": out_path.name,
        "hidden_cipher": cipher_text,
        "clock_shift": shift,
        "after_caesar": reversed_word,
        "answer": word,
    }


# ---------------------------------------------------------------------------
# Challenge 3: Audio Spectrogram -> Vigenere
# ---------------------------------------------------------------------------
def build_challenge_3() -> dict:
    word = CONFIG["ch3_word"].upper()
    key = CONFIG["ch3_vigenere_key"].upper()
    cipher_text = vigenere_encrypt(word, key)

    sr = 22050
    duration = 8.5
    n_samples = int(sr * duration)

    # Render two crisp lines on an image canvas whose rows map to frequencies
    w_px, h_px = 380, 220
    canvas = Image.new("L", (w_px, h_px), 0)
    draw = ImageDraw.Draw(canvas)
    f_top = load_font(62, bold=True)
    f_bot = load_font(48, bold=True)
    draw.text((w_px // 2, 58), cipher_text, fill=255, font=f_top, anchor="mm")
    draw.text((w_px // 2, 165), f"KEY:{key}", fill=255, font=f_bot, anchor="mm")

    # Crop horizontal black padding so sound spans cleanly from ~0.6s to ~7.9s
    bbox = canvas.getbbox()
    if bbox:
        canvas = canvas.crop((max(0, bbox[0] - 8), 0, min(w_px, bbox[2] + 8), h_px))
        w_px = canvas.width

    # Flip vertically so row 0 = lowest frequency, row -1 = highest frequency
    grid = np.array(canvas, dtype=np.float64)[::-1, :] / 255.0

    # Map pixel rows to 950 Hz .. 4400 Hz (safe for phone speakers & web spectrograms)
    f_min, f_max = 950.0, 4400.0
    freqs = np.linspace(f_min, f_max, h_px)

    # Synthesize by interpolating amplitude envelope per frequency bin across time
    t = np.arange(n_samples) / sr
    col_times = np.linspace(0.5, duration - 0.5, w_px)
    rng = np.random.default_rng(7)
    audio = np.zeros(n_samples, dtype=np.float64)

    for row in range(h_px):
        row_vals = grid[row]
        if np.max(row_vals) < 0.05:
            continue
        env = np.interp(t, col_times, row_vals, left=0.0, right=0.0)
        phase = rng.uniform(0, 2 * np.pi)
        audio += env * np.sin(2 * np.pi * freqs[row] * t + phase)

    out_path = OUT_DIR / "challenge3_spectrogram.wav"
    save_wav_mono(out_path, audio, sr)
    return {
        "file": out_path.name,
        "spectrogram_top": cipher_text,
        "spectrogram_bottom": f"KEY:{key}",
        "answer": word,
        "duration_s": duration,
    }


# ---------------------------------------------------------------------------
# Challenge 4: Scrambled 2x2 QR -> Base64 -> Atbash
# ---------------------------------------------------------------------------
def build_challenge_4() -> dict:
    word = CONFIG["ch4_word"].upper()
    atbash_cipher = atbash_transform(word)
    plain_payload = f"STAGE 2: {atbash_cipher} | RULE: Z=A, Y=B"
    b64_payload = base64.b64encode(plain_payload.encode("ascii")).decode("ascii")

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=16,
        border=4,
    )
    qr.add_data(b64_payload)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white").convert("RGB")

    # Ensure even width/height for exact 2x2 quadrant split
    qw, qh = qr_img.size
    if qw % 2 != 0 or qh % 2 != 0:
        qr_img = qr_img.resize((qw + qw % 2, qh + qh % 2), Image.NEAREST)
        qw, qh = qr_img.size

    hw, hh = qw // 2, qh // 2
    # Original quadrants: TL, TR, BL, BR
    tl = qr_img.crop((0, 0, hw, hh))
    tr = qr_img.crop((hw, 0, qw, hh))
    bl = qr_img.crop((0, hh, hw, qh))
    br = qr_img.crop((hw, hh, qw, qh))

    # Shuffle positions & rotate each tile deterministically
    # Layout: [BR rot 90] [BL rot 180] / [TR rot 270] [TL rot 90]
    tiles = [
        (br.rotate(90, expand=True), "TILE 1"),
        (bl.rotate(180, expand=True), "TILE 2"),
        (tr.rotate(270, expand=True), "TILE 3"),
        (tl.rotate(90, expand=True), "TILE 4"),
    ]

    gap = 24
    header_h = 84
    canvas_w = qw + gap * 3
    canvas_h = qh + gap * 3 + header_h
    canvas = Image.new("RGB", (canvas_w, canvas_h), (24, 28, 38))
    draw = ImageDraw.Draw(canvas)

    f_title = load_font(26, bold=True)
    f_sub = load_font(16, bold=False)
    draw.text((canvas_w // 2, 28), "REASSEMBLE & ROTATE THE 4 TILES TO SCAN", fill=(235, 240, 250), font=f_title, anchor="mm")
    draw.text((canvas_w // 2, 58), "(Hint: 3 corners share the big square finder mark)", fill=(150, 175, 215), font=f_sub, anchor="mm")

    positions = [
        (gap, header_h + gap),
        (gap * 2 + hw, header_h + gap),
        (gap, header_h + gap * 2 + hh),
        (gap * 2 + hw, header_h + gap * 2 + hh),
    ]
    for (tile_img, _), (px, py) in zip(tiles, positions):
        canvas.paste(tile_img, (px, py))
        draw.rectangle((px - 2, py - 2, px + hw + 1, py + hh + 1), outline=(90, 140, 220), width=2)

    out_path = OUT_DIR / "challenge4_qr_puzzle.png"
    canvas.save(out_path)
    return {
        "file": out_path.name,
        "qr_base64": b64_payload,
        "qr_decoded": plain_payload,
        "atbash_cipher": atbash_cipher,
        "answer": word,
        "tile_size": (hw, hh),
    }


# ---------------------------------------------------------------------------
# Challenge 5: Pigpen Cipher Card -> 3-Rail Fence
# ---------------------------------------------------------------------------
def draw_pigpen_glyph(draw: ImageDraw.ImageDraw, ch: str, cx: int, cy: int, size: int, color: tuple) -> None:
    """Draw standard Freemason Pigpen symbol centered at (cx, cy)."""
    r = size // 2
    w = max(4, size // 11)
    ch = ch.upper()

    # Grid 1 (A-I) and Grid 2 (J-R, dotted)
    if "A" <= ch <= "R":
        idx = ord(ch) - (65 if ch <= "I" else 74)
        dotted = ch >= "J"
        row, col = divmod(idx, 3)
        # Draw walls open on outer edges of 3x3 tic-tac-toe grid
        if row > 0:
            draw.line((cx - r, cy - r, cx + r, cy - r), fill=color, width=w)
        if row < 2:
            draw.line((cx - r, cy + r, cx + r, cy + r), fill=color, width=w)
        if col > 0:
            draw.line((cx - r, cy - r, cx - r, cy + r), fill=color, width=w)
        if col < 2:
            draw.line((cx + r, cy - r, cx + r, cy + r), fill=color, width=w)
        if dotted:
            dr = max(4, size // 10)
            draw.ellipse((cx - dr, cy - dr, cx + dr, cy + dr), fill=color)
        return

    # X-grid 1 (S-V) and X-grid 2 (W-Z, dotted)
    # Standard orientation: top=S/W, left=T/X, right=U/Y, bottom=V/Z
    x_map = {"S": 0, "T": 1, "U": 2, "V": 3, "W": 0, "X": 1, "Y": 2, "Z": 3}
    pos = x_map[ch]
    dotted = ch >= "W"
    if pos == 0:  # top V opening upward
        draw.line((cx - r, cy - r, cx, cy + r), fill=color, width=w)
        draw.line((cx + r, cy - r, cx, cy + r), fill=color, width=w)
        dy = -r // 3
        dx = 0
    elif pos == 1:  # left > opening left
        draw.line((cx - r, cy - r, cx + r, cy), fill=color, width=w)
        draw.line((cx - r, cy + r, cx + r, cy), fill=color, width=w)
        dx, dy = -r // 3, 0
    elif pos == 2:  # right < opening right
        draw.line((cx + r, cy - r, cx - r, cy), fill=color, width=w)
        draw.line((cx + r, cy + r, cx - r, cy), fill=color, width=w)
        dx, dy = r // 3, 0
    else:  # bottom ^ opening downward
        draw.line((cx - r, cy + r, cx, cy - r), fill=color, width=w)
        draw.line((cx + r, cy + r, cx, cy - r), fill=color, width=w)
        dx, dy = 0, r // 3

    if dotted:
        dr = max(4, size // 10)
        draw.ellipse((cx + dx - dr, cy + dy - dr, cx + dx + dr, cy + dy + dr), fill=color)


def build_challenge_5() -> dict:
    word = CONFIG["ch5_word"].upper()
    rails = CONFIG["ch5_rails"]
    pigpen_text = rail_fence_encrypt(word, rails)

    w, h = 960, 540
    img = Image.new("RGB", (w, h), (245, 239, 224))
    draw = ImageDraw.Draw(img)

    ink = (42, 34, 28)
    accent = (135, 62, 35)
    muted = (150, 138, 120)

    # Decorative border
    draw.rectangle((18, 18, w - 18, h - 18), outline=ink, width=4)
    draw.rectangle((28, 28, w - 28, h - 28), outline=accent, width=2)

    f_title = load_font(32, bold=True)
    f_sub = load_font(20, bold=False)
    draw.text((w // 2, 72), "THE ALCHEMIST'S SEAL", fill=ink, font=f_title, anchor="mm")
    draw.text((w // 2, 112), "Read the ancient symbols left to right, then follow the rails below.", fill=accent, font=f_sub, anchor="mm")

    # Draw Pigpen glyphs evenly spaced
    n = len(pigpen_text)
    glyph_size = 76
    spacing = min(115, (w - 140) // max(n, 1))
    start_x = w // 2 - (n - 1) * spacing // 2
    gy = 235
    for i, ch in enumerate(pigpen_text):
        gx = start_x + i * spacing
        draw_pigpen_glyph(draw, ch, gx, gy, glyph_size, ink)

    # Draw 3-rail zig-zag hint diagram at bottom
    rail_top = 355
    rail_gap = 42
    rx1, rx2 = 220, w - 220
    for r in range(rails):
        ry = rail_top + r * rail_gap
        # Dashed rail line
        for x in range(rx1, rx2, 22):
            draw.line((x, ry, min(x + 12, rx2), ry), fill=muted, width=2)
    # Zig-zag path across the 3 rails
    pts = []
    steps = max(len(word) - 1, 4)
    for s in range(steps + 1):
        px = rx1 + (rx2 - rx1) * s // steps
        cycle = s % (2 * (rails - 1))
        r_idx = cycle if cycle < rails else 2 * (rails - 1) - cycle
        pts.append((px, rail_top + r_idx * rail_gap))
    draw.line(pts, fill=accent, width=4)
    for px, py in pts:
        draw.ellipse((px - 6, py - 6, px + 6, py + 6), fill=ink)

    draw.text((w // 2, 488), f"{rails} RAILS", fill=ink, font=f_sub, anchor="mm")

    out_path = OUT_DIR / "challenge5_artifact.png"
    img.save(out_path)
    return {
        "file": out_path.name,
        "pigpen_letters": pigpen_text,
        "rails": rails,
        "answer": word,
    }


def main() -> None:
    results = {
        "Challenge 1": build_challenge_1(),
        "Challenge 2": build_challenge_2(),
        "Challenge 3": build_challenge_3(),
        "Challenge 4": build_challenge_4(),
        "Challenge 5": build_challenge_5(),
    }
    for name, info in results.items():
        print(f"=== {name} ===")
        for k, v in info.items():
            print(f"  {k}: {v}")

    # Keep api/_answers.json in sync with CONFIG
    answers_path = Path(__file__).resolve().parent / "api" / "_answers.json"
    answers_path.parent.mkdir(parents=True, exist_ok=True)
    existing = {}
    if answers_path.exists():
        existing = json.loads(answers_path.read_text(encoding="utf-8"))
    synced = {}
    for idx in range(1, 6):
        key = f"ch{idx}"
        word = CONFIG[f"ch{idx}_word"].upper()
        prev_msg = existing.get(key, {}).get(
            "clue_message",
            f"CORRECT! Show this to your Clue Master to claim Clue #{idx}.",
        )
        synced[key] = {"answer": word, "clue_message": prev_msg}
    answers_path.write_text(json.dumps(synced, indent=2) + "\n", encoding="utf-8")
    print(f"Synced answers to {answers_path}")


if __name__ == "__main__":
    main()
