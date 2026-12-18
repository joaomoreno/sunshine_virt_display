"""Tests for src/daemon/daemon.py"""

import pytest
from unittest.mock import patch, MagicMock

from src.daemon import daemon


class TestDaemonSanitizeArgs:
    def test_sanitize_empty_sunshine_vars(self):
        # Empty string values sent when Sunshine env vars SUNSHINE_CLIENT_WIDTH etc are empty
        raw = ["--connect", "--width", "", "--height", "", "--refresh-rate", ""]
        sanitized = daemon._sanitize_args(raw)
        assert sanitized == ["--connect"]

    def test_sanitize_valid_args(self):
        raw = ["--connect", "--width", "1920", "--height", "1080", "--refresh-rate", "60"]
        sanitized = daemon._sanitize_args(raw)
        assert sanitized == ["--connect", "--width", "1920", "--height", "1080", "--refresh-rate", "60"]

    def test_sanitize_partial_empty_vars(self):
        raw = ["--connect", "--width", "2560", "--height", "", "--refresh-rate", "120"]
        sanitized = daemon._sanitize_args(raw)
        assert sanitized == ["--connect", "--width", "2560", "--refresh-rate", "120"]

    def test_sanitize_invalid_int_values(self):
        raw = ["--connect", "--width", "abc", "--height", "-10", "--refresh-rate", "0"]
        sanitized = daemon._sanitize_args(raw)
        assert sanitized == ["--connect"]

    def test_sanitize_device_flag(self):
        raw = ["--connect", "-d", "card1", "--width", "1920", "--height", "1080"]
        sanitized = daemon._sanitize_args(raw)
        assert sanitized == ["--connect", "-d", "card1", "--width", "1920", "--height", "1080"]

    def test_sanitize_disconnect(self):
        raw = ["--disconnect"]
        sanitized = daemon._sanitize_args(raw)
        assert sanitized == ["--disconnect"]


class TestDaemonHandleCommand:
    @patch("src.display.connect", return_value=True)
    @patch("src.daemon.daemon._get_sunshine_pid", return_value=None)
    def test_handle_command_empty_sunshine_vars_uses_defaults(self, mock_pid, mock_connect):
        # When MacBook connects with empty env vars, should fall back to 1920x1080@60Hz
        raw = ["--connect", "--width", "", "--height", "", "--refresh-rate", ""]
        daemon._handle_command(raw)
        mock_connect.assert_called_once_with(1920, 1080, 60, device=None)

    @patch("src.display.connect", return_value=True)
    @patch("src.daemon.daemon._get_sunshine_pid", return_value=None)
    def test_handle_command_explicit_resolution(self, mock_pid, mock_connect):
        raw = ["--connect", "--width", "2560", "--height", "1440", "--refresh-rate", "144"]
        daemon._handle_command(raw)
        mock_connect.assert_called_once_with(2560, 1440, 144, device=None)

    @patch("src.display.connect", return_value=True)
    @patch("src.daemon.daemon._get_sunshine_pid", return_value=None)
    def test_handle_command_partial_resolution(self, mock_pid, mock_connect):
        raw = ["--connect", "--width", "3840"]
        daemon._handle_command(raw)
        mock_connect.assert_called_once_with(3840, 1080, 60, device=None)

    @patch("src.display.disconnect", return_value=True)
    def test_handle_command_disconnect(self, mock_disconnect):
        raw = ["--disconnect"]
        daemon._handle_command(raw)
        mock_disconnect.assert_called_once()
