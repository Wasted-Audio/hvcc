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

from functools import lru_cache
from pathlib import Path
from subprocess import CalledProcessError

from faustdoctor.call_faust import call_faust

from hvcc.core.hv2ir.HeavyLangObject import HeavyLangObject
from hvcc.types.Heavy import Heavy, HvPos

from .NotificationEnum import NotificationEnum
from .PdObject import PdObject


@lru_cache
def _faust_io_counts(path: str, mtime: float, size: int) -> tuple[int, int]:
    result = call_faust(str(path), ["-cn", "fst_dsp", "-single"], lang="c")
    return (
        int(result.docmd.findtext("inputs", "0")) + 1,
        int(result.docmd.findtext("outputs", "0")) + 1
    )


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
        assert obj_type in ("faustgen~", "faustgen2~")
        self.version: int = 1 if obj_type == "faustgen~" else 2
        obj_type = "faustgen~"
        super().__init__(obj_type, obj_args, pos_x, pos_y)

        if len(self.obj_args) == 0:
            self.add_error("No patch arguments")
        elif len(self.obj_args) > 1:
            self.add_error("Only a single patch argument is allowed")

        self.faust_patch: str = self.obj_args[0] if len(self.obj_args) > 0 else ""
        self.faust_id: int = 0
        self.faust_io_counts: tuple[int, int] | None = None

    def get_inlet_connection_type(self, inlet_index: int) -> str | None:
        """ In both faustgen~ the first inlet is always for both control messages and signal.
            In faustgen2~ the first inlet is always for control messages.
            The rest are signal.
        """
        if self.version == 1:
            return "-~>" if inlet_index == 0 else "~f>"
        return "-->" if inlet_index == 0 else "~f>"

    def get_outlet_connection_type(self, outlet_index: int) -> str | None:
        """ In Faustgen~ the last outlet is always for control messages.
            The rest are signal.
            In faustgen2~ the first outlet is always for control messages.
            The rest are signal.
        """
        if self.version == 1:
            self._resolve_faust_io()
            if self.faust_io_counts is None:
                return "~f>"
            return "~f>" if outlet_index < (self.faust_io_counts[1] - 1) else "-->"
        return "-->" if outlet_index == 0 else "~f>"

    def validate_configuration(self) -> None:
        self._resolve_faust_io()
        if self.faust_io_counts is None:
            return

        for conn_type, connections in self._inlet_connections.items():
            for connect in connections:
                if self.version == 1 and connect.inlet_index == 0:
                    if connect.conn_type not in ("-->", "-~>", "~f>"):
                        self.add_error(f"Inlet {connect.inlet_index} expected type -~> or ~f>, got {connect.conn_type}",
                                       NotificationEnum.ERROR_UNSUPPORTED_CONNECTION)
                        continue
                else:
                    expected = self.get_inlet_connection_type(int(conn_type))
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
            properties=HvPos(x=self.pos_x, y=self.pos_y),
            args={
                "faust_id": self.faust_id,
                "faust_patch": self.faust_patch,
                "version": self.version,
                "num_inlets": (self.faust_io_counts[0] - 1 if self.version == 1
                               else self.faust_io_counts[0]) if self.faust_io_counts else 0,
                "num_outlets": self.faust_io_counts[1] if self.faust_io_counts else 0,
            }
        )

    def _resolve_faust_io(self) -> None:
        if self.faust_io_counts is not None or not self.faust_patch:
            return

        patch = Path(self.faust_patch).expanduser()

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
        self.faust_patch = str(patch)

        # resolve an id for the patch as hvhash
        self.faust_id = HeavyLangObject.get_hash(str(patch))

        try:
            st = dsp_path.stat()
            self.faust_io_counts = _faust_io_counts(str(dsp_path), st.st_mtime, st.st_size)
        except CalledProcessError as e:
            self.add_error(f"Cannot execute faust: {e.stderr or e}")
        except OSError as e:  # FileNotFoundError is a subclass
            self.add_error(f"Cannot execute faust: {e}")

        return
