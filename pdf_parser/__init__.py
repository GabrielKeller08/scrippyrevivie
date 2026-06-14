"""
PDF Parser module for extracting FDS (Safety Data Sheet) data from PDF files.

This module provides PDF parsing capabilities for FDS documents following
NBR 14725:2023 Brazilian Safety Data Sheet standard.
"""

from pdf_parser.parsers.fds_parser import FDSParser
from pdf_parser.models.fds_models import FDSCompleta

__all__ = ['FDSParser', 'FDSCompleta']
__version__ = '1.0.0'
