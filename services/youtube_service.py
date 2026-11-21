import os
import logging
from typing import List, Dict, Any

from googleapiclient.http import build_http

logger = logging.getLogger(__name__)


class YouTubeService:
    def __init__(self):
        self.api_key = os.environ.get("YOUTUBE_API_KEY")
        self.youtube = None
        self._initialize()

    def _initialize(self):
        if not self.api_key:
            logger.warning("YOUTUBE_API_KEY missing. YouTube Service disabled.")
            return

        try:
            from googleapiclient.discovery import build
            self.youtube = build("youtube", "v3", developerKey=self.api_key)
            logger.info("YouTubeService initialized successfully.")
        except Exception as e:
            logger.error(f"YouTubeService initialization failed: {e}")

    def search_videos(self, vehicle_desc: str, symptom: str, max_results: int = 2) -> List[Dict[str, Any]]:
        if not self.youtube:
            logger.warning("YouTube API not available, returning empty results.")
            return []

        query = f"{vehicle_desc} {symptom} repair tutorial"

        try:
            # httplib2 connections are not thread-safe, so each request gets its own.
            search_response = self.youtube.search().list(
                q=query,
                part="snippet",
                type="video",
                maxResults=max_results,
                relevanceLanguage="en",
                safeSearch="moderate"
            ).execute(http=build_http())

            videos = []
            for item in search_response.get("items", []):
                video_id = item["id"]["videoId"]
                snippet = item["snippet"]
                videos.append({
                    "video_id": video_id,
                    "title": snippet["title"],
                    "thumbnail": snippet["thumbnails"]["medium"]["url"],
                    "channel": snippet["channelTitle"],
                    "url": f"https://www.youtube.com/watch?v={video_id}"
                })

            logger.info(f"Found {len(videos)} YouTube videos for: {query}")
            return videos

        except Exception as e:
            logger.error(f"YouTube search failed: {e}")
            return []
