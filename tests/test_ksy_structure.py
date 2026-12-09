"""
Structural checks for every decoder, including those without frame tests:
each ksy compiles to a module whose class the package exports, and every
`:field` path starts at an attribute the generated class really defines.
"""

import inspect
import pathlib
import re

import pytest

from satnogsdecoders import decoder

KSY_DIR = pathlib.Path(__file__).resolve().parent.parent / 'ksy'
META_ID = re.compile(r'^meta:[ \t]*\n(?:.*\n)*?[ \t]+id:[ \t]*(\S+)', re.M)


def _meta_id(path):
    match = META_ID.search(path.read_text(encoding='utf-8'))
    assert match, f'{path.name}: no meta id'
    return match.group(1)


KSY_IDS = sorted(_meta_id(p) for p in KSY_DIR.glob('*.ksy'))


def _class_name(module_name):
    return module_name.capitalize().replace('_', '')


@pytest.mark.parametrize('ksy_id', KSY_IDS)
def test_decoder_class_is_exported(ksy_id):
    """
    Every ksy file yields a decoder class reachable from the package
    """
    assert hasattr(decoder, _class_name(ksy_id))


@pytest.mark.parametrize('ksy_id', KSY_IDS)
def test_field_paths_start_at_real_attributes(ksy_id):
    """
    The first segment of each `:field` path is set or defined by the class
    """
    cls = getattr(decoder, _class_name(ksy_id))
    source = inspect.getsource(inspect.getmodule(cls))
    fields = decoder.FIELD_REGEX.findall(cls.__doc__ or '')
    for field, path in fields:
        root = re.split(r'[.\[]', path.strip(), maxsplit=1)[0]
        defined = (f'self.{root} = ' in source
                   or f'def {root}(self)' in source)
        assert defined, f'{ksy_id}: field {field} starts at unknown {root}'
