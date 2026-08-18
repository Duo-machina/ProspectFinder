"""
Settings package shim.
Django resolves `config.settings` to this package (due to the config/settings/
directory). Re-export the concrete settings from development (which imports base)
so INSTALLED_APPS and all settings resolve correctly.
"""
from .development import *