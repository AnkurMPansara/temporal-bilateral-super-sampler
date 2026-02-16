import subprocess
import json
from videometadata import VideoMetadata

class VideoReader:
    def __init__(self, filePath="", is_cuda_supported=False):
        self.source = open(filePath, "rb")
        self.videoMetadata = self.getVideoMetadata()
        self.validateMetadata(self.videoMetadata)
        self.pointer = 0
        self.device = "cuda" if is_cuda_supported else "cpu"

    def getVideoMetadata(self, filePath=""):
        #Using ffmpeg probe to get metadata
        cmd = [
            "ffprobe",
            "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            "-show_streams",
            str(filePath)
        ]

        try:
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                check=True
            )
        except subprocess.CalledProcessError as e:
            raise RuntimeError("Unexpected error during metadata probe") from e
        except FileNotFoundError as e:
            raise RuntimeError("Unexpected error: ffprobe not found") from e
        except Exception as e:
            raise RuntimeError("Unexpected probe failure") from e

        try:
            data = json.loads(result.stdout)
        except json.JSONDecodeError as e:
            raise RuntimeError("Unexpected error: invalid probe output") from e
        fmt = data["format"]

        metadata = VideoMetadata(
            filename=fmt.get("filename", ""),
            format_name=fmt.get("format_name", ""),
            duration=float(fmt.get("duration", 0)),
            size=int(fmt.get("size", 0)),
            bitrate=int(fmt["bit_rate"]) if "bit_rate" in fmt else None
        )

        for stream in data.get("streams", []):

            if stream.get("codec_type") == "video":
                fps = 0.0
                if stream.get("r_frame_rate") and stream["r_frame_rate"] != "0/0":
                    num, den = stream["r_frame_rate"].split("/")
                    fps = float(num) / float(den) if float(den) != 0 else 0.0

                metadata.video_codecs.append(stream.get("codec_name"))
                metadata.widths.append(stream.get("width", 0))
                metadata.heights.append(stream.get("height", 0))
                metadata.fps.append(fps)
                metadata.pixel_formats.append(stream.get("pix_fmt"))
                metadata.video_bitrates.append(
                    int(stream["bit_rate"]) if "bit_rate" in stream else None
                )

            elif stream.get("codec_type") == "audio":
                metadata.audio_codecs.append(stream.get("codec_name"))
                metadata.channels.append(stream.get("channels", 0))
                metadata.sample_rates.append(int(stream.get("sample_rate", 0)))
                metadata.audio_bitrates.append(
                    int(stream["bit_rate"]) if "bit_rate" in stream else None
                )

        metadata.tags = fmt.get("tags", {})

        return metadata
    
    def validateMetadata(self, videoMetadata):
        #Validate metata of the video to check if everything is supported
        print("----- VIDEO METADATA -----")
        print("File:", videoMetadata.filename)
        print("Format:", videoMetadata.format_name)
        print("Duration:", videoMetadata.duration)
        print("Size:", videoMetadata.size)
        print("Bitrate:", videoMetadata.bitrate)
        print()

        print("Video Streams:")
        for i in range(len(videoMetadata.video_codecs)):
            print(f"  Stream {i}")
            print("    Codec:", videoMetadata.video_codecs[i])
            print("    Resolution:", videoMetadata.widths[i], "x", videoMetadata.heights[i])
            print("    FPS:", videoMetadata.fps[i])
            print("    Pixel Format:", videoMetadata.pixel_formats[i])
            print("    Bitrate:", videoMetadata.video_bitrates[i])

        print("\nAudio Streams:")
        for i in range(len(videoMetadata.audio_codecs)):
            print(f"  Stream {i}")
            print("    Codec:", videoMetadata.audio_codecs[i])
            print("    Channels:", videoMetadata.channels[i])
            print("    Sample Rate:", videoMetadata.sample_rates[i])
            print("    Bitrate:", videoMetadata.audio_bitrates[i])

        print("\nTags:", videoMetadata.tags)
        print("--------------------------\n")

        SUPPORTED_VIDEO_CODECS = {"h264", "hevc", "vp9", "av1", "mpeg4"}
        SUPPORTED_AUDIO_CODECS = {"aac", "mp3", "opus", "vorbis", "pcm_s16le"}

        # video codec check
        for codec in videoMetadata.video_codecs:
            if codec not in SUPPORTED_VIDEO_CODECS:
                raise NotImplementedError(f"Unsupported video codec: {codec}")

        # audio codec check
        for codec in videoMetadata.audio_codecs:
            if codec not in SUPPORTED_AUDIO_CODECS:
                raise NotImplementedError(f"Unsupported audio codec: {codec}")

        # sanity checks
        if videoMetadata.duration <= 0:
            raise RuntimeError("Invalid duration detected")

        if any(w <= 0 or h <= 0 for w, h in zip(videoMetadata.widths, videoMetadata.heights)):
            raise RuntimeError("Invalid resolution detected")

        if any(f <= 0 for f in videoMetadata.fps):
            raise RuntimeError("Invalid FPS detected")

        return True
