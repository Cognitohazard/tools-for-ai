#!/usr/bin/env python3
"""
YouTube Transcript Extractor
A reusable script for extracting transcripts from YouTube videos

Usage:
    python3 youtube_transcript_extractor.py

Requirements:
    pip3 install youtube-transcript-api yt-dlp

Features:
    - Extract transcripts from multiple YouTube videos
    - Get video IDs from channel URLs automatically
    - Save transcripts in multiple formats (TXT, JSON)
    - Handle errors gracefully
    - Progress tracking
"""

from youtube_transcript_api import YouTubeTranscriptApi
import json
import time
import sys

def get_channel_video_ids(channel_url, count=5):
    """
    Get the latest video IDs from a YouTube channel
    
    Args:
        channel_url: YouTube channel URL
        count: Number of videos to retrieve
        
    Returns:
        List of tuples (video_id, title)
    """
    import subprocess
    
    try:
        cmd = f'yt-dlp --flat-playlist --print "%(id)s|%(title)s" "{channel_url}" 2>/dev/null | head -{count}'
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        videos = []
        for line in result.stdout.strip().split('\n'):
            if '|' in line:
                video_id, title = line.split('|', 1)
                videos.append((video_id, title))
        
        return videos
    except Exception as e:
        print(f"Error getting video IDs: {e}")
        return []

def extract_transcript(video_id, save_path=None):
    """
    Extract transcript from a YouTube video
    
    Args:
        video_id: YouTube video ID
        save_path: Optional path to save transcript
        
    Returns:
        Full transcript text as string
    """
    try:
        api = YouTubeTranscriptApi()
        transcript = api.fetch(video_id)
        
        # Combine all transcript segments
        full_text = ""
        for entry in transcript:
            full_text += entry.text + " "
        
        # Save if path provided
        if save_path:
            with open(save_path, "w") as f:
                f.write(full_text)
        
        return full_text
    
    except Exception as e:
        print(f"Error extracting transcript for {video_id}: {e}")
        return None

def extract_multiple_transcripts(video_dict, output_dir="/home/ubuntu"):
    """
    Extract transcripts from multiple videos
    
    Args:
        video_dict: Dictionary of {title: video_id}
        output_dir: Directory to save transcripts
        
    Returns:
        Dictionary of {title: transcript_data}
    """
    api = YouTubeTranscriptApi()
    all_transcripts = {}
    success_count = 0
    fail_count = 0
    
    print("=" * 70)
    print(f"EXTRACTING TRANSCRIPTS FROM {len(video_dict)} VIDEOS")
    print("=" * 70)
    
    for i, (title, video_id) in enumerate(video_dict.items(), 1):
        try:
            print(f"\n[{i}/{len(video_dict)}] Extracting: {title}")
            print(f"Video ID: {video_id}")
            
            transcript = api.fetch(video_id)
            
            # Combine all transcript segments
            full_text = ""
            for entry in transcript:
                full_text += entry.text + " "
            
            all_transcripts[title] = {
                "video_id": video_id,
                "transcript": full_text,
                "length": len(full_text)
            }
            
            # Save individual file
            filename = f"{output_dir}/transcript_{video_id}.txt"
            with open(filename, "w") as f:
                f.write(f"Title: {title}\n")
                f.write(f"Video ID: {video_id}\n")
                f.write(f"Length: {len(full_text)} characters\n\n")
                f.write(full_text)
            
            print(f"✓ Success! Length: {len(full_text):,} characters")
            success_count += 1
            
            # Be nice to YouTube's servers
            time.sleep(1)
            
        except Exception as e:
            print(f"✗ Error: {e}")
            fail_count += 1
    
    print("\n" + "=" * 70)
    print(f"EXTRACTION COMPLETE")
    print(f"Success: {success_count}/{len(video_dict)} videos")
    print(f"Failed: {fail_count}/{len(video_dict)} videos")
    print("=" * 70)
    
    # Save combined JSON
    json_path = f"{output_dir}/all_transcripts.json"
    with open(json_path, "w") as f:
        json.dump(all_transcripts, f, indent=2)
    
    print(f"\nAll transcripts saved to: {json_path}")
    print(f"Individual files saved to: {output_dir}/transcript_<video_id>.txt")
    
    return all_transcripts

def seconds_to_timestamp(seconds):
    """Convert seconds to MM:SS or HH:MM:SS format"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    
    if hours > 0:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    else:
        return f"{minutes}:{secs:02d}"

# Example usage
if __name__ == "__main__":
    # Example: Extract from Joseph Carlson channels
    videos = {
        "rickroll": "dQw4w9WgXcQ",
    }
    
    # Extract all transcripts
    results = extract_multiple_transcripts(videos)
    
    print(f"\n\nTotal characters extracted: {sum(d['length'] for d in results.values()):,}")
