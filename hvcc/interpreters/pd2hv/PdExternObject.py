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


from .PdObject import PdObject
from .PdRaw import PdRawException, parse_pd_raw_args


class PdExternObject(PdObject):
    """[s]/[r] objects that may expose a parameter via @hv_param or @raw/@owl."""

    def __init__(self, obj_type, obj_args=None, pos_x=0, pos_y=0) -> None:
        super().__init__(obj_type, obj_args, pos_x, pos_y)
        self._extern_type: str | None = None
        self._attributes: dict = {}

    @property
    def attributes(self) -> dict:
        return self._attributes

    def parse_extern_args(self, name: str) -> None:
        if self._extern_type == "param":
            self._parse_hv_param(name)
        if "@raw" in self.obj_args or "@owl" in self.obj_args:   # TODO(dromer): deprecate @owl
            try:
                self._attributes.update(parse_pd_raw_args(self.obj_args))
                self._extern_type = "param"
            except PdRawException as e:
                self.add_error(str(e))

    def _parse_hv_param(self, name: str) -> None:
        self._attributes = {"min": 0.0, "max": 1.0, "default": 0.5, "type": "float"}
        try:
            min_ = float(self.obj_args[2])
            max_ = float(self.obj_args[3])
            default_ = float(self.obj_args[4]) if len(self.obj_args) > 4 else min_ + (max_ - min_) / 2
            type_ = str(self.obj_args[5]) if len(self.obj_args) > 5 else "float"
        except IndexError:
            if len(self.obj_args) > 2:
                self.add_error(
                    f"Parameter {name} needs a minimum and a maximum value: "
                    "@hv_param <min> <max> [default] [type].")
                self._extern_type = None
            return
        except ValueError:
            self.add_error(
                f"Minimum, maximum, and default values for Parameter {name} must be numbers.")
            self._extern_type = None
            return

        self._attributes.update({"min": min_, "max": max_, "default": default_, "type": type_})
        if min_ > max_:
            self.add_error("Minimum parameter value is greater than the maximum. "
                           f"Parameter {name} will not be exported: {min_:g} > {max_:g}")
            self._extern_type = None
        elif not (min_ <= default_ <= max_):
            self.add_error("Default parameter value is not within the valid range. "
                           f"Parameter {name} will not be exported: {default_:g} not in [{min_:g}, {max_:g}]")
            self._extern_type = None
