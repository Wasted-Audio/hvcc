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
from subprocess import CalledProcessError

from faustdoctor.call_faust import call_faust
from jinja2 import Environment, FileSystemLoader

from hvcc.types.IR import IRSignalList

from ..HeavyGenException import HeavyGenException
from .HeavyObject import HeavyObject


class SignalFaust(HeavyObject):

    c_struct = "SignalFaust"
    preamble = "sFaust"

    @classmethod
    def get_C_struct(cls, obj_type: str, args: dict) -> str:
        return f"{cls.c_struct}_{args['faust_id']}"

    @classmethod
    def get_C_file_set(cls) -> set:
        return {"CInterface.h"}

    @classmethod
    def get_C_free(cls, obj_type: str, obj_id: str, args: dict) -> list[str]:
        return [f"{cls.preamble}_{args['faust_id']}_free(&{cls.preamble}_{obj_id});"]

    @classmethod
    def get_C_init(cls, obj_type: str, obj_id: str, args: dict) -> list[str]:
        return [
            f"{cls.preamble}_{args['faust_id']}_init(&{cls.preamble}_{obj_id}, sampleRate);"
        ]

    @classmethod
    def get_C_onMessage(cls, obj_type: str, obj_id: str, inlet_index: int, args: dict) -> list[str]:
        return [
            "{0}_{3}_onMessage(_c, &Context(_c)->{0}_{1}, {2}, m);".format(
                cls.preamble,
                obj_id,
                inlet_index,
                args["faust_id"])
        ]

    @classmethod
    def get_C_process(cls, process_dict: IRSignalList, obj_type: str, obj_id: str, args: dict) -> list[str]:
        a = [f"&sFaust_{process_dict.id}"]
        a += [f"VIf({cls._c_buffer(b)})" for b in process_dict.inputBuffers]
        a += [f"VOf({cls._c_buffer(b)})" for b in process_dict.outputBuffers]
        return [f"__hv_faust_{args['faust_id']}_f({', '.join(a)});"]

    @classmethod
    def get_C_gen_header_code(cls, obj_type: str, obj_id: str, args: dict) -> tuple[str, str]:
        header_name = f"HvFaust_{args['faust_id']}.h"

        env = Environment(keep_trailing_newline=True)
        env.loader = FileSystemLoader(
        Path(__file__).parent / "templates")

        num_control_inlets = 1 if args["version"] == 2 else 0
        header_str = env.get_template("HvFaust.h").render(
            id=args["faust_id"],
            num_inputs=max(0, (args["num_inlets"] - num_control_inlets)),
            num_outputs=max(0, args["num_outlets"] - 1)
        )

        return header_name, header_str

    @classmethod
    def get_C_gen_impl_code(cls, obj_type: str, obj_id: str, args: dict) -> tuple[str, str]:
        impl_name = f"HvFaust_{args['faust_id']}.c"
        env = Environment(keep_trailing_newline=True)
        env.loader = FileSystemLoader(
        Path(__file__).parent / "templates")

        num_control_inlets = 1 if args["version"] == 2 else 0
        impl_str = env.get_template("HvFaust.c").render(
            id=args["faust_id"],
            num_inputs=max(0, (args["num_inlets"] - num_control_inlets)),
            num_outputs=max(0, args["num_outlets"] - 1)
        )

        return impl_name, impl_str


def gen_faust(args: dict) -> tuple[str, str]:
    header_name = f"faust_{args['faust_id']}.h"
    faust_args = [
        "-a", str(Path(__file__).parent / "templates/faust_dsp.h"),
        "-cn", f"fst_{args['faust_id']}_dsp",
        "-single"
    ]

    try:
        result = call_faust(f"{args['faust_patch']}.dsp", faust_args, lang="c")
    except (CalledProcessError, OSError) as e:
        raise HeavyGenException(f"Cannot execute faust {e}")

    header_str = result.source

    return header_name, header_str
