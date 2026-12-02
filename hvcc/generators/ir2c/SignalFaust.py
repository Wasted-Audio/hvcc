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


from hvcc.types.IR import IRSignalList

from .HeavyObject import HeavyObject


class SignalFaust(HeavyObject):

    c_struct = "SignalFaust"
    preamble = "sFaust"

    @classmethod
    def get_C_struct(cls, obj_type: str = "") -> str:
        return ""

    # @classmethod
    # def get_C_header_set(cls) -> set:
    #     return {"HvSignalFaust.h"}

    # @classmethod
    # def get_C_file_set(cls) -> set:
    #     return {"HvSignalFaust.h", "HvSignalFaust.c"}

    # @classmethod
    # def get_C_free(cls, obj_type: str, obj_id: str, args: dict) -> list[str]:
    #     return ["sFaust_free()"]

    @classmethod
    def get_C_init(cls, obj_type: str, obj_id: str, args: dict) -> list[str]:
        return [
            "sFaust_init(&sFaust_{0});".format(obj_id)
        ]

    @classmethod
    def get_C_onMessage(cls, obj_type: str, obj_id: str, inlet_index: int, args: dict) -> list[str]:
        return [
            "{0}_onMessage(_c, &Context(_c)->{0}_{1}, {2}, m);".format(
                cls.preamble,
                obj_id,
                inlet_index)
        ]

    @classmethod
    def get_C_process(cls, process_dict: IRSignalList, obj_type: str, obj_id: str, args: dict) -> list[str]:
        return [
            "__hv_Faust_f(this, &sFaust_{0}, VIf({1}), &sFaust_{0}_sendMessage);".format(
                process_dict.id,
                cls._c_buffer(process_dict.inputBuffers[0])
            )
        ]

    @classmethod
    def get_C_gen_header_code(cls, obj_type: str, obj_id: str, args: dict) -> tuple[str, str] | None:
        header_name = "HvFaust_Something.h"
        header_str = "content"

        return header_name, header_str

    @classmethod
    def get_C_gen_impl_code(cls, obj_type: str, obj_id: str, args: dict) -> tuple[str, str] | None:
        impl_name = "HvFaust_Something.c"
        header_str = "content"

        return impl_name, header_str
