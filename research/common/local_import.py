"""Resolve registered model helpers through the qualified research packages."""
from importlib import import_module
from research.common.layout import module_name

def module(name):
    return import_module(module_name(name, 'research/phase3'))
