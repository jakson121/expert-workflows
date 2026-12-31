"""Read the two required skill fields from YAML nodes, without constructing objects."""

from .upstream.composer import Composer
from .upstream.error import YAMLError
from .upstream.nodes import MappingNode, ScalarNode
from .upstream.parser import Parser
from .upstream.reader import Reader
from .upstream.resolver import Resolver
from .upstream.scanner import Scanner


class _HeaderReader(Reader, Scanner, Parser, Composer, Resolver):
    def __init__(self, text):
        Reader.__init__(self, text)
        Scanner.__init__(self)
        Parser.__init__(self)
        Composer.__init__(self)
        Resolver.__init__(self)


def skill_fields(header):
    """Require an unambiguous top-level name and description, both YAML strings."""
    try:
        document = _HeaderReader(header).get_single_node()
    except (YAMLError, RecursionError, ValueError, OverflowError):
        return {}
    if not isinstance(document, MappingNode) or document.tag != "tag:yaml.org,2002:map":
        return {}
    fields = {}
    for key, value in document.value:
        if not isinstance(key, ScalarNode) or key.value not in ("name", "description"):
            continue
        if (key.tag != "tag:yaml.org,2002:str" or key.value in fields
                or not isinstance(value, ScalarNode) or value.tag != "tag:yaml.org,2002:str"
                or not value.value.strip()):
            return {}
        fields[key.value] = value.value
    return fields
