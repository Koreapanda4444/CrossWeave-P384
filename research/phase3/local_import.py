"""Load local research modules without colliding with historical module names."""
import importlib.util
import pathlib
import sys


def module(name):
    key='crossweave_phase3_'+name
    if key not in sys.modules:
        path=pathlib.Path(__file__).with_name(name+'.py')
        spec=importlib.util.spec_from_file_location(key,path);obj=importlib.util.module_from_spec(spec)
        sys.modules[key]=obj;spec.loader.exec_module(obj)
    return sys.modules[key]
