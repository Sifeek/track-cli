"""trackscli — пакет для обработки музыкальных треков и плейлистов."""

__version__ = "1.0.0"

from .analyzers import MusicAnalyzer
from .pipeline import TrackPipeline

__all__ = ["MusicAnalyzer", "TrackPipeline", "__version__"]