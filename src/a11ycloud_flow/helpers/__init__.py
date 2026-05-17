from .carousel_controls import assert_carousel_controls, check_carousel_controls
from .reduced_motion import assert_reduced_motion, check_reduced_motion

"""
Accessibility Helpers for Selenium WebDriver.

This module provides reusable accessibility testing functions
that integrate directly with Selenium tests.

Usage:
    from helpers import (
        check_accessible_names,
        verify_keyboard_navigation,
        check_focus_visible
    )

For SeleniumConf live demo, use:
    from helpers.demo_essentials import *
"""

from .accessible_names import (
    assert_all_interactive_elements_named,
    check_accessible_names,
)
from .color_contrast import assert_color_contrast, check_color_contrast
from .focus_appearance import assert_focus_appearance, check_focus_appearance
from .focus_manager import assert_focus_visible, check_focus_visible
from .form_help_error import assert_form_help_error, check_form_help_error
from .heading_structure import assert_heading_structure, check_heading_structure
from .keyboard_navigator import (
    assert_keyboard_accessible,
    assert_no_focus_trap,
    check_focus_trap,
    verify_keyboard_navigation,
)
from .target_size import assert_target_size, check_target_size
from .aria_patterns import assert_aria_patterns, check_aria_patterns
from .state_sensitive_contrast import (
    assert_state_sensitive_contrast,
    check_state_sensitive_contrast,
)

__all__ = [
    # Accessible names (WCAG 2.1/2.2 4.1.2)
    "check_accessible_names",
    "assert_all_interactive_elements_named",
    # Color contrast (WCAG 1.4.3)
    "check_color_contrast",
    "assert_color_contrast",
    # Keyboard navigation (WCAG 2.1.1, 2.1.2)
    "verify_keyboard_navigation",
    "assert_keyboard_accessible",
    "check_focus_trap",
    "assert_no_focus_trap",
    # Focus visible (WCAG 2.4.7)
    "check_focus_visible",
    "assert_focus_visible",
    # Focus appearance (WCAG 2.4.7, 2.4.11, 2.4.12)
    "check_focus_appearance",
    "assert_focus_appearance",
    # Target size (WCAG 2.5.5)
    "check_target_size",
    "assert_target_size",
    # Heading structure (WCAG 2.4.6)
    "check_heading_structure",
    "assert_heading_structure",
    # Form help/error association (WCAG 2.1/2.2 3.3.1, 3.3.2, 3.3.3)
    "check_form_help_error",
    "assert_form_help_error",
    # Carousel controls (WCAG 2.2.2, 2.2.3)
    "check_carousel_controls",
    "assert_carousel_controls",
    # Reduced motion (WCAG 2.1/2.2 2.3.3)
    "check_reduced_motion",
    "assert_reduced_motion",
    # ARIA patterns and advanced checks
    "check_aria_patterns",
    "assert_aria_patterns",
    # State-sensitive contrast (focus/hover states)
    "check_state_sensitive_contrast",
    "assert_state_sensitive_contrast",
]
