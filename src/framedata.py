from dataclasses import dataclass, field
from typing import Optional
import torch


@dataclass
class FrameData:
    width: int
    height: int
    pixels: torch.Tensor
    motion_vectors: Optional[torch.Tensor] = None
