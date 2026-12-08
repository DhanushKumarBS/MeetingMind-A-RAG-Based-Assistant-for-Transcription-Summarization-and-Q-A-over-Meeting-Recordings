import os
import static_ffmpeg
import threading
from hashlib import sha256

static_ffmpeg.add_paths(weak=True)

import yt_dlp
from pydub import AudioSegment

DOWNLOAD_DIR = 'downloades'
os.makedirs(DOWNLOAD_DIR,exist_ok = True)
_process_lock = threading.RLock()
_download_cache = {}
_chunk_cache = {}

def download_youtube_audio(url :str) ->str:
    if url in _download_cache:
        cached_path = _download_cache[url]
        if os.path.isfile(cached_path) and os.path.getsize(cached_path) > 44:
            return cached_path

    with _process_lock:
        if url in _download_cache:
            return _download_cache[url]

        source_id = sha256(url.encode("utf-8")).hexdigest()[:12]
        wav_path = os.path.join(DOWNLOAD_DIR, f"{source_id}.wav")
        if os.path.isfile(wav_path) and os.path.getsize(wav_path) > 44:
            _download_cache[url] = wav_path
            return wav_path

        output_path = os.path.join(DOWNLOAD_DIR, f"{source_id}.%(ext)s")
        ydl_opts = {
            "format": "bestaudio/best",
            "outtmpl": output_path,
            "overwrites": False,
            "nopart": True,
            "postprocessors": [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "wav",
                    "preferredquality": "192",
                }
            ],
            "quiet": True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.extract_info(url, download=True)

        if not os.path.isfile(wav_path) or os.path.getsize(wav_path) <= 44:
            raise RuntimeError("YouTube audio download did not produce a valid WAV file.")

        _download_cache[url] = wav_path
        return wav_path



def convert_to_wav(input_path: str) -> str:
    """Convert any audio/video file to WAV format using pydub."""
    output_path = os.path.splitext(input_path)[0] + "_converted.wav"
    audio = AudioSegment.from_file(input_path)
    audio = audio.set_channels(1).set_frame_rate(16000) #16khz
    audio.export(output_path, format="wav")
    return output_path



def chunk_audio(wav_path : str , chunk_minutes : int = 10) -> list:
    with _process_lock:
        audio = AudioSegment.from_wav(wav_path)
        if len(audio) == 0:
            raise RuntimeError("The audio file is empty or could not be decoded.")

        chunk_ms = chunk_minutes * 60 * 1000
        chunks = []

        for i, start in enumerate(range(0, len(audio), chunk_ms)):
            chunk = audio[start: start + chunk_ms]
            chunk_path = f"{wav_path}_chunk_{i}.wav"
            if len(chunk) == 0:
                raise RuntimeError(f"Generated an empty audio chunk at index {i}.")
            chunk.export(chunk_path, format="wav")
            chunks.append(chunk_path)

        return chunks

def process_input(source: str) -> list:
    if source in _chunk_cache:
        return _chunk_cache[source]

    with _process_lock:
        if source in _chunk_cache:
            return _chunk_cache[source]

        if source.startswith("http://") or source.startswith("https://"):
            print("Detected YouTube URL. Downloading audio...")
            wav_path = download_youtube_audio(source)
        else:
            print("Detected local file. Converting to WAV...")
            wav_path = convert_to_wav(source)

        print("Chunking audio...")
        chunks = chunk_audio(wav_path)
        print(f"Audio ready — {len(chunks)} chunk(s) created.")
        _chunk_cache[source] = chunks
        return chunks


