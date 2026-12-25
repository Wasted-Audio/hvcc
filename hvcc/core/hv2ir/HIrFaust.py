# Copyright (C) 2026 Wasted Audio
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.

from hvcc.types.Lang import LangLetType

from .HeavyGraph import HeavyGraph
from .HeavyIrObject import HeavyIrObject


class HIrFaust(HeavyIrObject):
    """ This needs little logic as the implementation is forwarded to ir2c
    """

    def __init__(
        self,
        obj_type: str,
        args: dict | None = None,
        graph: HeavyGraph | None = None,
        annotations: dict | None = None
    ) -> None:
        assert obj_type == "__faustgen~"
        assert args is not None
        super().__init__(obj_type, args=args, graph=graph,
                         num_inlets=args["num_inlets"] if args is not None else 1,
                         num_outlets=args["num_outlets"] if args is not None else 1,
                         annotations=annotations)
        self.version: int = args["version"]

    def inlet_requires_signal(self, inlet_index: int = 0) -> bool:
        """ In faustgen~ the first inlet is always for both control messages and signal.
            In faustgen2~ the first inlet is always for control messages.
            The rest are signal.
        """
        if self.version == 1:
            return True
        return inlet_index > 0

    def outlet_requires_signal(self, outlet_index: int = 0) -> bool:
        """ In faustgen~ the last outlet is always for control messages.
            The rest are signal.
            In faustgen2~ the first outlet is always for control messages.
            The rest are signal.
        """
        if self.version == 1:
            return outlet_index < self.args["num_outlets"] - 1
        return outlet_index > 0

    def _resolved_outlet_type(self, outlet_index: int = 0) -> LangLetType:
        # The faustgen2~ object has a dynamic number of outlets, which cannot be
        # described statically in heavy.ir.json. The first outlet always carries
        # control messages, the rest carry signals.
        return "-->" if outlet_index == 0 else "~f>"
