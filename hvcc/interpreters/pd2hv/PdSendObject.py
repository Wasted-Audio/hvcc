# Copyright (C) 2014-2018 Enzien Audio, Ltd.
# Copyright (C) 2023 Wasted Audio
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


from hvcc.types.Heavy import Heavy, HvPos

from .NotificationEnum import NotificationEnum
from .PdObject import PdObject
from .PdRaw import PdRawException, parse_pd_raw_args


class PdSendObject(PdObject):
    def __init__(
        self,
        obj_type: str,
        obj_args: list | None = None,
        pos_x: int = 0,
        pos_y: int = 0
    ) -> None:
        assert obj_type in {"s", "send", "s~", "send~", "throw~"}
        PdObject.__init__(self, obj_type, obj_args, pos_x, pos_y)

        self.__send_name = ""
        self.__extern_type = None
        self.__attributes: dict = {}

        try:
            # send objects don't necessarily need to have a name
            self.__send_name = self.obj_args[0]

            # only extern control rate sends
            if obj_type in {"s", "send"}:
                if self.obj_args[1] == "@hv_param":
                    self.__extern_type = "param"
                elif self.obj_args[1] == "@hv_event":
                    self.__extern_type = "event"
        except IndexError:
            pass

        if self.__extern_type == "param":
            self.__attributes = {
                "min": 0.0,
                "max": 1.0,
                "default": 0.5,
                "type": "float"
            }
            try:
                min_ = float(self.obj_args[2])
                max_ = float(self.obj_args[3])
                default_ = (
                    float(self.obj_args[4])
                    if len(self.obj_args) > 4
                    else min_ + (max_ - min_) / 2
                )
                type_ = str(self.obj_args[5]) if len(self.obj_args) > 5 else "float"
            except IndexError:
                if len(self.obj_args) > 2:
                    self.add_error(
                        f"Parameter {self.__send_name} needs a minimum and a maximum value: "
                        "@hv_param <min> <max> [default] [type]."
                    )
                    self.__extern_type = None
            except ValueError:
                self.add_error(
                    f"Minimum, maximum, and default values for Parameter {self.__send_name} must be numbers."
                )
                self.__extern_type = None
            else:
                self.__attributes.update({
                    "min": min_,
                    "max": max_,
                    "default": default_,
                    "type": type_
                })

                if min_ > max_:
                    self.add_error("Minimum parameter value is greater than the maximum. "
                                   f"Send will not be exported: {min_:g} > {max_:g}")
                    self.__extern_type = None
                elif not (min_ <= default_ <= max_):
                    self.add_error("Default parameter value is not within the valid range. "
                                   f"Send will not be exported: {default_:g} not in [{min_:g}, {max_:g}]")
                    self.__extern_type = None

        if '@raw' in self.obj_args or '@owl' in self.obj_args:  # TODO(dromer): deprecate @owl on next stable release
            try:
                pd_raw_args = parse_pd_raw_args(self.obj_args)
                self.__attributes.update(pd_raw_args)
                self.__extern_type = "param"  # make sure output code is generated
            except PdRawException as e:
                self.add_error(str(e))

    @property
    def attributes(self) -> dict:
        return self.__attributes

    def validate_configuration(self) -> None:
        if len(self.obj_args) == 0:
            self.add_warning(
                f"No name was given to this {self.obj_type} object. "
                "It should have a name to reduce the risk of errors.",
                NotificationEnum.WARNING_USELESS_OBJECT)
        if len(self._inlet_connections.get("0", [])) == 0:
            self.add_warning(
                "This object has no inlet connections. "
                "It does nothing and will be removed.",
                NotificationEnum.WARNING_USELESS_OBJECT)
        if self.obj_type in {"s", "send"} and len(self._inlet_connections.get("1", [])) > 0:
            self.add_error(
                "Connections to the right inlet of a send object "
                "are not supported. A name should be given.",
                NotificationEnum.ERROR_MISSING_REQUIRED_ARGUMENT)

    def to_hv(self) -> Heavy:
        # note: control rate send/receive objects should not modify their name argument
        names = {
            "s": "",
            "send": "",
            "s~": "sndrcv_sig_",
            "send~": "sndrcv_sig_",
            "throw~": "thrwctch_sig_"
        }

        return Heavy(
            type="send",
            args={
                "name": f"{names[self.obj_type]}{self.__send_name}",
                "extern": self.__extern_type,
                "attributes": self.__attributes,
            },
            properties=HvPos(x=self.pos_x, y=self.pos_y),
            annotations={
                "scope": "public"
            }
        )
