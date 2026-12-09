"""
Sound Module

Plays a sound file in the background.

Public API:
    - SoundInterface: contract
    - SoundError: raised when the sound cannot be played
    - CommandPlayer: runs an audio player program

Usage:
    from sound import CommandPlayer

    player = CommandPlayer(["ffplay", "-nodisp", "-autoexit", "{sound}"])
    player.play(Path("countdown.mp3"))  # returns at once
"""

from sound.command_player import CommandPlayer
from sound.interface import SoundError, SoundInterface

__all__ = ["CommandPlayer", "SoundError", "SoundInterface"]
