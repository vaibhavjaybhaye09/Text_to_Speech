from django.shortcuts import render
from django.conf import settings
from gtts import gTTS
import os, subprocess, textwrap
from datetime import datetime

def split_text(text, max_length=1000):
    return textwrap.wrap(text, max_length)

def index(request):
    return render(request, "index.html")

def convert_text(request):
    if request.method == "POST":
        text = request.POST.get("text", "").strip()
        language = request.POST.get("language", "en")

        if not text:
            return render(request, "index.html", {"error": "Please enter text."})

        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        audio_dir = os.path.join(settings.MEDIA_ROOT, "audio")
        temp_dir = os.path.join(audio_dir, f"temp_{timestamp}")

        os.makedirs(audio_dir, exist_ok=True)
        os.makedirs(temp_dir, exist_ok=True)

        final_output = os.path.join(audio_dir, f"tts_{timestamp}.mp3")
        file_list = os.path.join(temp_dir, "inputs.txt")

        chunks = split_text(text, 1000)

        with open(file_list, "w", encoding="utf-8") as f:
            for i, chunk in enumerate(chunks):
                chunk_path = os.path.join(temp_dir, f"chunk_{i}.mp3")
                tts = gTTS(chunk, lang=language)
                tts.save(chunk_path)

                # FIX: Windows-safe path for ffmpeg
                safe_path = chunk_path.replace("\\", "/")
                f.write(f"file '{safe_path}'\n")


        # Merge all chunks
      # FULL PATH TO FFMPEG — your exact path
            ffmpeg_path = r"C:\\ffmpeg-8.0-essentials_build\\bin\\ffmpeg.exe"
       # C:\Users\cg636\Downloads\ffmpeg-8.0-essentials_build\ffmpeg-8.0-essentials_build\bin
            merge_cmd = [
              ffmpeg_path, "-f", "concat", "-safe", "0",
              "-i", file_list, "-c", "copy", final_output
             ]

        subprocess.run(merge_cmd)

        # Cleanup
        for file in os.listdir(temp_dir):
            os.remove(os.path.join(temp_dir, file))
        os.rmdir(temp_dir)

        return render(request, "index.html", {
            "success": "Your MP3 is ready.",
            "audio_url": settings.MEDIA_URL + "audio/" + os.path.basename(final_output)
        })

    return render(request, "index.html")
