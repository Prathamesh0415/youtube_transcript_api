from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from youtube_transcript_api import (
    YouTubeTranscriptApi, 
    TranscriptsDisabled, 
    NoTranscriptFound
)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"message": "YouTube Transcript API is running"}

@app.get("/transcript/{video_id}")
# def get_transcript(
#     video_id: str,
#    response_format: str = Query("json", description="json | text")
# ):
#     ytt_api = YouTubeTranscriptApi()
#     fetched_transcript = ytt_api.fetch(video_id)
#     print(fetched_transcript)
def get_transcript(
    video_id: str,
    response_format: str = Query("json", description="json | text")
):
    if response_format not in ("json", "text"):
        raise HTTPException(status_code=400, detail="Invalid format")

    try:
        # This is the correct method call for the standard library
        ytt_api = YouTubeTranscriptApi()
        transcript_list = ytt_api.fetch(
            video_id, 
            languages=["en", "hi"]
        )

        if response_format == "text":
            full_text = " ".join(item["text"] for item in transcript_list)
            return {"video_id": video_id, "transcript": full_text}

        return {"video_id": video_id, "transcript": transcript_list}

    except TranscriptsDisabled:
        raise HTTPException(403, "Subtitles are disabled for this video")
    except NoTranscriptFound:
        raise HTTPException(404, "No transcript found for this video")
    except Exception as e:
        # Log the actual error to console for debugging
        print(f"Error: {e}") 
        raise HTTPException(500, f"Internal Server Error: {str(e)}")