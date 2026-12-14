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

from pathlib import Path

from hvcc.core.hv2ir.HeavyLangObject import HeavyLangObject
from hvcc.types.Heavy import Heavy, HvPos

from .NotificationEnum import NotificationEnum
from .PdObject import PdObject


class PdFaustObject(PdObject):
    """
    Limitations (compared to faustgen2~):
    - no recompilation
    - no compile settings arguments
    """

    def __init__(
        self,
        obj_type: str,
        obj_args: list | None = None,
        pos_x: int = 0,
        pos_y: int = 0
    ) -> None:
        assert obj_type == "faustgen2~"
        super().__init__(obj_type, obj_args, pos_x, pos_y)

        if len(self.obj_args) == 0:
            self.add_error("No patch arguments")
        elif len(self.obj_args) > 1:
            self.add_error("Only a single patch argument is allowed")

        self.faustpatch = self.obj_args[0] if len(self.obj_args) > 0 else ""
        self.faust_id = ""

    @staticmethod
    def _num_iolets(connections: dict) -> int:
        """ Returns the number of inlets/outlets needed to hold all connections.
        """
        if len(connections) == 0:
            return 0
        return max(int(index) for index in connections) + 1

    def get_inlet_connection_type(self, inlet_index: int) -> str | None:
        """ In faustgen2~ the first inlet is always for control messages.
            The rest are signal.
        """
        return "-->" if inlet_index == 0 else "~f>"

    def get_outlet_connection_type(self, outlet_index: int) -> str | None:
        """ In faustgen2~ the first outlet is always for control messages.
            The rest are signal.
        """
        return "-->" if outlet_index == 0 else "~f>"

    def validate_configuration(self) -> None:
        if not self.faustpatch:
            # already reported as a missing argument
            return

        patch = Path(self.faustpatch).expanduser()

        if not patch.is_absolute():
            # a relative patch is relative to the Pd file the object lives in,
            assert self.parent_graph is not None
            patch = self.parent_graph.pd_path.parent / patch

        patch = patch.resolve()
        dsp_path = Path(f"{patch}.dsp")

        if not dsp_path.is_file():
            self.add_error(f"Faust patch not found: {dsp_path}")
            return

        # store the resolved absolute path to the Faust patch
        self.faustpatch = str(patch)

        # resolve an id for the patch as hvhash
        self.faust_id = HeavyLangObject.get_hash(str(patch.resolve()))

        for conn_type, connections in self._inlet_connections.items():
            expected = self.get_inlet_connection_type(int(conn_type))
            for connect in connections:
                if connect.conn_type != expected:
                    self.add_error(f"Inlet {connect.inlet_index} expected type {expected}, got {connect.conn_type}",
                                   NotificationEnum.ERROR_UNSUPPORTED_CONNECTION)

        for conn_type, connections in self._outlet_connections.items():
            expected = self.get_outlet_connection_type(int(conn_type))
            for connect in connections:
                if connect.conn_type != expected:
                    self.add_error(f"Outlet {connect.outlet_index} expected type {expected}, got {connect.conn_type}",
                                   NotificationEnum.ERROR_UNSUPPORTED_CONNECTION)

    def to_hv(self) -> Heavy:
        return Heavy(
            type=f"__{self.obj_type}",
            args={
                "faust_id": self.faust_id,
                "faustpatch": self.faustpatch,
                "num_inlets": self._num_iolets(self._inlet_connections),
                "num_outlets": self._num_iolets(self._outlet_connections)
            },
            properties=HvPos(x=self.pos_x, y=self.pos_y)
        )
