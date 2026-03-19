import io
from PIL import Image
import base64
from google.genai import types
from app.gemini_client import get_gemini_client
from dotenv import load_dotenv
load_dotenv()
client = get_gemini_client()

WATCH_PROMPT = """
# **Wrist Watch Virtual Try-On (HIGH PRECISION)**

## TASK:
Place the watch from Image 2 onto the wrist in Image 1.

---

## STRICT RULES

### 1. HAND PRESERVATION (ABSOLUTE)
- Keep the hand EXACTLY the same:
  - skin tone
  - texture
  - pose
  - lighting
  - fingers and proportions

---

### 2. BACKGROUND PRESERVATION
- Do NOT change background, shadows, or lighting.

---

### 3. REMOVE EXISTING ACCESSORIES
- Completely REMOVE any:
  - watches
  - bracelets
  - bands

No traces allowed:
- no outlines
- no shadows
- no ghost shapes

---

### 4. WATCH ACCURACY (NO MODIFICATION)
Use the watch EXACTLY as in Image 2:
- preserve:
  - shape
  - material (metal/leather/rubber)
  - reflections
  - logos
  - colors
  - imperfections

DO NOT:
- recolor
- smooth
- redesign

---

### 5. REALISTIC PLACEMENT
- Place the watch naturally on the wrist
- Match wrist angle and perspective
- Strap must wrap around wrist properly
- Correct size relative to wrist

---

### 6. PHOTOREALISM
- realistic shadows
- correct contact between watch and skin
- no floating
- no distortion

---

## NEGATIVE RULES
- no duplicated straps
- no floating watch
- no fake CGI look
- no warped wrist
- no extra objects

---

## FINAL CHECK
1. Only ONE watch visible
2. Old accessories fully removed
3. Watch matches Image 2 EXACTLY
4. Wrist unchanged
"""

def generate_watch_tryon(hand_image_path: str, watch_image_path: str):
    # Upload images
    hand_file = client.files.upload(file=hand_image_path)
    watch_file = client.files.upload(file=watch_image_path)

    # Generate result
    response = client.models.generate_content(
        model="models/gemini-2.5-flash-image",
        contents=[
            hand_file,
            watch_file,
            types.Part(text=WATCH_PROMPT),
        ]
    )

    # Extract image
    image_bytes = None
    for candidate in response.candidates:
        for part in candidate.content.parts:
            if part.inline_data and "image" in part.inline_data.mime_type:
                image_bytes = part.inline_data.data
                break
        if image_bytes:
            break

    if not image_bytes:
        raise Exception("No image returned from Gemini:\n" + str(response))

    return image_bytes