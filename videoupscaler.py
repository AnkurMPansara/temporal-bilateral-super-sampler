import subprocess
from pathlib import Path
from src.videoreader import VideoReader

class VideoSuperSampler:

    def __init__(self):
        #Check cuda supportability
        try:
            subprocess.run(["nvidia-smi"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.is_cuda_supported = True
        except:
            self.is_cude_supported = False
            print(f"No CUDA supported GPU found, process will run on CPU...")
    
    def videoReader(self, filePath=""):
        if not filePath or str(filePath).strip() == "":
            #empty path for source video
            raise ValueError("Empty path provided!")
        #Creates a reader to load source video
        path = Path(filePath)
        if path.exists():
            if path.is_file():
                SUPPORTED_VIDEO_FORMATS = {".mp4"}
                fileType = path.suffix.lower()
                
                if fileType not in SUPPORTED_VIDEO_FORMATS:
                    #Unsupported File Type
                    raise NotImplementedError("This video format is not supported")
                
                reader = VideoReader(filePath, self.is_cuda_supported)
            else:
                #Path provided is not a file
                raise IsADirectoryError("Please provide a valid location for source video!")
        else:
            #Invalid path provided
            raise FileNotFoundError(("File in provided location does not exist"))