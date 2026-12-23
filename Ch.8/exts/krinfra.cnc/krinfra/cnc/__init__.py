"""Load the Kit adapter only inside Kit so that the NC engine is testable in Python."""
try:
    import omni.ext
except ImportError:
    pass
else:
    from .extension import Extension
