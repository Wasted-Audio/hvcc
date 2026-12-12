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

from tempfile import NamedTemporaryFile

from jinja2 import Environment, FileSystemLoader
from faustdoctor.call_faust import call_faust

from hvcc.types.IR import IRSignalList

from .HeavyObject import HeavyObject


class SignalFaust(HeavyObject):

    c_struct = "SignalFaust"
    preamble = "sFaust"

    @classmethod
    def get_C_struct(cls, obj_type: str, obj_id: str) -> str:
        return f"{cls.c_struct}_{obj_id}"

    @classmethod
    def get_C_free(cls, obj_type: str, obj_id: str, args: dict) -> list[str]:
        return [f"{cls.preamble}_{obj_id}_free()"]

    @classmethod
    def get_C_init(cls, obj_type: str, obj_id: str, args: dict) -> list[str]:
        return [
            f"{cls.preamble}_{obj_id}_init(&{cls.preamble}_{obj_id});"
        ]

    @classmethod
    def get_C_onMessage(cls, obj_type: str, obj_id: str, inlet_index: int, args: dict) -> list[str]:
        return [
            "{0}_{1}_onMessage(_c, &Context(_c)->{0}_{1}, {2}, m);".format(
                cls.preamble,
                obj_id,
                inlet_index)
        ]

    @classmethod
    def get_C_process(cls, process_dict: IRSignalList, obj_type: str, obj_id: str, args: dict) -> list[str]:
        return [
            "__hv_faust_{2}_f(&sFaust_{0}, VIf({1}), &sFaust_{0}_sendMessage);".format(
                obj_id,
                cls._c_buffer(process_dict.inputBuffers[0]),
                obj_id
            )
        ]

    @classmethod
    def get_C_gen_header_code(cls, obj_type: str, obj_id: str, args: dict) -> tuple[str, str] | None:
        header_name = f"HvFaust_{obj_id}.h"

        env = Environment()
        env.loader = FileSystemLoader(
        Path(Path(__file__).parent, "templates"))

        header_str = env.get_template("HvFaust.h").render(
            id=obj_id,
            num_inputs=args["num_inlets"] - 1,
            num_outputs=args["num_outlets"] - 1
        )

        with NamedTemporaryFile("w") as temp:
            temp.write(header_str)
            temp.flush()

            faust_args = [
                "-a", temp.name,
                "-cn", f"_{obj_id}_dsp"
            ]

            result = call_faust(f"{args["faustpatch"]}.dsp", faust_args, lang="c")
            header_str = result.source

            return header_name, header_str

    @classmethod
    def get_C_gen_impl_code(cls, obj_type: str, obj_id: str, args: dict) -> tuple[str, str] | None:
        impl_name = f"HvFaust_{obj_id}.c"
        env = Environment()
        env.loader = FileSystemLoader(
        Path(Path(__file__).parent, "templates"))

        impl_str = env.get_template("HvFaust.c").render(
            id=obj_id,
            num_inputs=args["num_inlets"] - 1,
            num_outputs=args["num_outlets"] - 1
        )

        with NamedTemporaryFile("w") as temp:
            temp.write(impl_str)
            temp.flush()

            faust_args = [
                "-a", temp.name,
                "-cn", f"faust_{obj_id}_dsp"
            ]

            result = call_faust(f"{args["faustpatch"]}.dsp", faust_args, lang="c")
            impl_str = result.source

            return impl_name, impl_str

        # return impl_name, "content"
