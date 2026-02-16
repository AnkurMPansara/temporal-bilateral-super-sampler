from dataclasses import dataclass, field
from typing import List, Optional, Dict


@dataclass
class VideoMetadata:
    # container info
    filename: str
    format_name: str
    duration: float
    size: int
    bitrate: Optional[int]

    # video streams
    video_codecs: List[str] = field(default_factory=list)
    widths: List[int] = field(default_factory=list)
    heights: List[int] = field(default_factory=list)
    fps: List[float] = field(default_factory=list)
    pixel_formats: List[Optional[str]] = field(default_factory=list)
    video_bitrates: List[Optional[int]] = field(default_factory=list)

    # audio streams
    audio_codecs: List[str] = field(default_factory=list)
    channels: List[int] = field(default_factory=list)
    sample_rates: List[int] = field(default_factory=list)
    audio_bitrates: List[Optional[int]] = field(default_factory=list)

    # optional raw metadata
    tags: Dict[str, str] = field(default_factory=dict)