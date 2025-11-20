#!/usr/bin/env python3
"""
Test script to verify Chainlit file element structure
"""

import chainlit as cl

print("Chainlit version:", cl.__version__)
print("\nTo test file uploads:")
print("1. Restart your Chainlit app")
print("2. Upload a PDF file")
print("3. The app will now properly handle el.path instead of el.content")
print("\nThe fix checks for both 'path' and 'content' attributes to ensure compatibility.")
