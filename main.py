from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, NoTranscriptFound

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace "*" with your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"message": "YouTube Transcript API is running"}

app.get("/transcript/{video_id}")
def get_transcript(
    video_id: str, 
    format: str = Query("json", description="Response format: 'json' or 'text'")
):
    try:
        # Fetch the transcript
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
        
        # logical fork based on requested format
        if format == "text":
            # Combine all lines into a single string
            full_text = " ".join([item['text'] for item in transcript_list])
            return {"video_id": video_id, "transcript": full_text}
        
        # Default: Return the full JSON list with timestamps
        return {"video_id": video_id, "transcript": transcript_list}

    except TranscriptsDisabled:
        raise HTTPException(status_code=403, detail="Subtitles are disabled for this video.")
    except NoTranscriptFound:
        raise HTTPException(status_code=404, detail="No transcript found for this video.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))