import requests
from PIL import Image, ImageDraw, ImageFont
from datetime import datetime
import os

GOOGLE_API_KEY = "AIzaSyCFTQakurFsk6sJAIjqLJdEHmG6deeKkPU"


def geo_overlay(photo_path, lat, lon, case_id, address):

    # ---------- STATIC MAP ----------
    map_url = (
        "https://maps.googleapis.com/maps/api/staticmap?"
        f"center={lat},{lon}"
        "&zoom=18"
        "&size=400x300"
        "&maptype=roadmap"
        f"&markers=color:red|{lat},{lon}"
        f"&key={GOOGLE_API_KEY}"
    )

    map_file = "temp_map.png"

    response = requests.get(map_url)

    with open(map_file, "wb") as f:
        f.write(response.content)

    # ---------- OPEN IMAGES ----------
    photo = Image.open(photo_path).convert("RGB")
    map_img = Image.open(map_file).convert("RGB")
    map_img = map_img.resize((400, 300))

    # ---------- CANVAS HEIGHT FIX ----------
    # 300 for map + 120 for text area
    canvas_height = photo.height + 420

    final = Image.new("RGB", (photo.width, canvas_height), "black")

    final.paste(photo, (0, 0))
    final.paste(map_img, (photo.width - 400, photo.height))

    # ---------- DRAW ----------
    draw = ImageDraw.Draw(final)

    try:
        font = ImageFont.truetype("arial.ttf", 18)
    except:
        font = ImageFont.load_default()

    now = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

    # ---------- ADDRESS WRAP ----------
    def wrap_text(text, width=45):
        words = text.split()
        lines = []
        line = ""

        for word in words:
            if len(line + word) <= width:
                line += word + " "
            else:
                lines.append(line)
                line = word + " "

        lines.append(line)
        return lines   # return LIST not string


    wrapped_address = wrap_text(address, 45)

    # ---------- TEXT LINES ----------
    lines = [
        f"Case ID : {case_id}",
        f"Lat : {lat}",
        f"Lon : {lon}",
        f"Date & Time : {now}",
        "Address :"
    ] + wrapped_address

    # ---------- TEXT POSITION ----------
    y = photo.height + 10

    for line in lines:
        draw.text((10, y), line, fill="white", font=font)
        y += 25

    # ---------- SAVE ----------
    output_path = photo_path.replace(".png", "_overlay.png")
    final.save(output_path)

    os.remove(map_file)