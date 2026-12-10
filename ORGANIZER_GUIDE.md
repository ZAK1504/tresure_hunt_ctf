# Treasure Hunt Organizer Guide & Answer Key

All 5 challenges are **medium difficulty**, multi-layered, and **100% solvable using only a smartphone** (no laptop or Linux tools required).

---

## Quick Answer Key

| # | Challenge | File to Send | Intermediate Steps | Final Answer |
|---|---|---|---|---|
| 1 | The Intercepted Signal | `challenge1_transmission.wav` | Morse → `55 58 47 49 52 4B` → Hex → `UXGIRK` → Caesar (-6) | **`ORACLE`** |
| 2 | Hidden in the Dark | `challenge2_shadows.png` | Boost Brightness/Contrast → Clock `7` + `ZPYHSVZ` → Caesar (-7) `SIRALOS` → Reverse | **`SOLARIS`** |
| 3 | Echoes in the Static | `challenge3_spectrogram.wav` | Spectrogram → `ZQYHIZ` + `KEY:ECHO` → Vigenère decrypt | **`VORTEX`** |
| 4 | The Shattered Seal | `challenge4_qr_puzzle.png` | Reassemble 2×2 QR → Base64 `U1RBR0UgMjogS1NMVk1SQyB8IFJVTEU6IFo9QSwgWT1C` → `STAGE 2: KSLVMRC \| RULE: Z=A, Y=B` → Atbash | **`PHOENIX`** |
| 5 | The Alchemist's Ledger | `challenge5_artifact.png` | Pigpen Symbols → `CDIAETL` → 3-Rail Fence decrypt | **`CITADEL`** |

---

## Want to Change the Secret Words Before the Event?

Open `generate_challenges.py`, edit the `CONFIG` dictionary at the top (e.g., change `"ORACLE"` to `"LIBRARY"` or `"FOUNTAIN"`—uppercase A–Z letters only), and run:

```bash
python generate_challenges.py
```

All 5 `.wav` and `.png` files will be regenerated immediately! *(If you change words, update your expected answers accordingly—the script prints every intermediate step and final answer when run.)*

---

## Detailed Phone Walkthroughs & Graduated Hints

### Challenge 1 — `challenge1_transmission.wav` → **`ORACLE`**
- **Layer 1 (Audio Morse):**
  - *How players solve on phone:* Upload the `.wav` file to a free mobile Morse audio decoder (e.g., `morsecode.world/international/translator.html` → Audio Decoder, or `dcode.fr/morse-code`), or listen & tap it out (~14 WPM).
  - Decodes to: `55 58 47 49 52 4B`
- **Layer 2 (Hex to ASCII):**
  - *How players solve on phone:* Open `cyberchef.org` or `rapidtables.com/convert/number/hex-to-ascii.html` and paste `55 58 47 49 52 4B`.
  - Decodes to: `UXGIRK`
- **Layer 3 (Caesar Cipher):**
  - *How players solve on phone:* Open `dcode.fr/caesar-cipher` → paste `UXGIRK` → tap **Brute-force / Decrypt** (shift `-6` / `+20`).
  - Result: **`ORACLE`**
- **Hints (only give if stuck):**
  - *Hint 1:* "Those beeps are Morse code—decode them into numbers and letters first, then notice they come in pairs."
  - *Hint 2:* "Pairs like `55 58 47...` are Hexadecimal ASCII. Once you convert Hex to text, shift the alphabet."

---

### Challenge 2 — `challenge2_shadows.png` → **`SOLARIS`**
- **Layer 1 (Brightness / Exposure Boost):**
  - *How players solve on phone:* Open the image in their built-in Phone Gallery / Photos app → **Edit** → crank **Brightness / Exposure / Shadows / Contrast** up to max.
  - Reveals: An analog clock pointing to **7:00**, the text **`ZPYHSVZ`**, and **`<< MIRRORED BACKWARDS <<`**.
- **Layer 2 (Caesar Shift by 7):**
  - *How players solve on phone:* Shift `ZPYHSVZ` back by `7` on `dcode.fr/caesar-cipher` (or count back 7 letters per character).
  - Gives: `SIRALOS`
- **Layer 3 (Reverse):**
  - Reverse `SIRALOS` backwards → **`SOLARIS`**
- **Hints (only give if stuck):**
  - *Hint 1:* "The image isn't actually blank. Try editing the photo right inside your phone's gallery!"
  - *Hint 2:* "The clock tells you the shift number (`7`), and the bottom text tells you to read the decrypted word backwards."

---

### Challenge 3 — `challenge3_spectrogram.wav` → **`VORTEX`**
- **Layer 1 (Audio Spectrogram):**
  - *How players solve on phone:* Open a browser spectrogram tool on their phone (e.g., `convert.ing-now.com/audio-spectrogram-creator/` or `dcode.fr/spectral-analysis` or **Spectroid** app on Android while another phone plays the audio).
  - Visualizes two stacked lines in frequency vs. time:
    - Top: **`ZQYHIZ`**
    - Bottom: **`KEY:ECHO`**
- **Layer 2 (Vigenère Cipher):**
  - *How players solve on phone:* Open `dcode.fr/vigenere-cipher`, enter ciphertext `ZQYHIZ` and key `ECHO`, tap Decrypt.
  - Result: **`VORTEX`**
- **Hints (only give if stuck):**
  - *Hint 1:* "Search for an online 'audio spectrogram viewer' on your phone and upload the `.wav` file to see the sound."
  - *Hint 2:* "Use the `KEY` shown in the lower frequencies with a Vigenère cipher decoder."

---

### Challenge 4 — `challenge4_qr_puzzle.png` → **`PHOENIX`**
- **Layer 1 (Reassemble & Rotate 2×2 QR Code):**
  - *How players solve on phone:* Use the 3 big square finder patterns to orient the corners (Top-Left, Top-Right, Bottom-Left) and place the remaining alignment-square tile in the Bottom-Right. Teams can either:
    - Screenshot/crop the 4 squares, rotate them in their phone gallery, and combine in a 2×2 photo collage, **or**
    - Quickly sketch/trace the 4 rotated blocks cleanly on paper and scan with a phone camera!
  - Tile solutions:
    - **Top-Left tile** = Bottom-Right piece in image (rotate 90° clockwise)
    - **Top-Right tile** = Bottom-Left piece in image (rotate 90° counter-clockwise / 270° clockwise)
    - **Bottom-Left tile** = Top-Right piece in image (rotate 180°)
    - **Bottom-Right tile** = Top-Left piece in image (rotate 90° clockwise)
- **Layer 2 (Base64 Decode):**
  - Scanning the reassembled QR gives: `U1RBR0UgMjogS1NMVk1SQyB8IFJVTEU6IFo9QSwgWT1C`
  - Decode Base64 on phone (`base64decode.org` or `cyberchef.org`) → `STAGE 2: KSLVMRC | RULE: Z=A, Y=B`
- **Layer 3 (Atbash Cipher):**
  - Flip the alphabet (`A↔Z, B↔Y, C↔X...`) on `KSLVMRC` (e.g., `dcode.fr/atbash-cipher`) → **`PHOENIX`**
- **Hints (only give if stuck):**
  - *Hint 1:* "Three corners of every QR code have big squares, and the fourth corner has a smaller square near the inside. Use those to rotate and arrange the 4 tiles."
  - *Hint 2:* "Strings ending in `=` or `==` are Base64. Decode it, then flip the alphabet (`A↔Z`)."

---

### Challenge 5 — `challenge5_artifact.png` → **`CITADEL`**
- **Layer 1 (Pigpen / Freemason Cipher):**
  - *How players solve on phone:* Search "tic tac toe symbol cipher" or "Pigpen cipher" on Google / `dcode.fr/pigpen-cipher` and match the 7 symbols left-to-right.
  - Translates to: **`CDIAETL`**
- **Layer 2 (3-Rail Fence Cipher):**
  - *How players solve on phone:* The zig-zag across 3 dashed lines (`3 RAILS`) indicates a **Rail Fence Cipher** with 3 rails. Open `dcode.fr/rail-fence-cipher`, enter `CDIAETL` with `3` rails, tap Decrypt.
  - Result: **`CITADEL`**
- **Hints (only give if stuck):**
  - *Hint 1:* "Those geometric shapes with and without dots are a famous classic cipher called the **Pigpen** (or Freemason) cipher."
  - *Hint 2:* "Once you have `CDIAETL`, look up a **Rail Fence cipher** decoder and set it to `3` rails."
