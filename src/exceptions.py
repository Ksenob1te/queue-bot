class AudioModuleException(Exception):
    """Base exception for audio module errors"""
    pass

class AudioSourcesException(AudioModuleException):
    """Raised when audio sources cannot be found or accessed"""
    pass

class SoundtrackException(AudioModuleException):
    """Raised when composing or exporting a Soundtrack fails"""
    pass

class CacheException(AudioModuleException):
    """Raised when cache operations fail"""
    pass
