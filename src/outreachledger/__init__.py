"""Offline outreach-packet validation and generation."""

from .build import BuildError, BuildResult, build_packet
from .check import CheckReport, check_document

__all__ = ["BuildError", "BuildResult", "CheckReport", "build_packet", "check_document"]

__version__ = "0.1.0"
