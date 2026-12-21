# Copyright (C) 2014-2018 Enzien Audio, Ltd.
# Copyright (C) 2023-2026 Wasted Audio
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

import argparse
import json
import shutil
import time
from collections import Counter, OrderedDict
from collections.abc import Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final

import jinja2

from hvcc.generators.copyright import copyright_manager
from hvcc.generators.ir2c.ControlBinop import ControlBinop
from hvcc.generators.ir2c.ControlCast import ControlCast
from hvcc.generators.ir2c.ControlDelay import ControlDelay
from hvcc.generators.ir2c.ControlExpr import ControlExpr
from hvcc.generators.ir2c.ControlIf import ControlIf
from hvcc.generators.ir2c.ControlList import ControlList
from hvcc.generators.ir2c.ControlMessage import ControlMessage
from hvcc.generators.ir2c.ControlPack import ControlPack
from hvcc.generators.ir2c.ControlPrint import ControlPrint
from hvcc.generators.ir2c.ControlRandom import ControlRandom
from hvcc.generators.ir2c.ControlReceive import ControlReceive
from hvcc.generators.ir2c.ControlSend import ControlSend
from hvcc.generators.ir2c.ControlSlice import ControlSlice
from hvcc.generators.ir2c.ControlSwitchcase import ControlSwitchcase
from hvcc.generators.ir2c.ControlSystem import ControlSystem
from hvcc.generators.ir2c.ControlTabhead import ControlTabhead
from hvcc.generators.ir2c.ControlTabread import ControlTabread
from hvcc.generators.ir2c.ControlTabwrite import ControlTabwrite
from hvcc.generators.ir2c.ControlUnop import ControlUnop
from hvcc.generators.ir2c.ControlVar import ControlVar
from hvcc.generators.ir2c.HeavyObject import HeavyObject
from hvcc.generators.ir2c.HeavyTable import HeavyTable
from hvcc.generators.ir2c.PrettyfyC import PrettyfyC
from hvcc.generators.ir2c.SignalBiquad import SignalBiquad
from hvcc.generators.ir2c.SignalConvolution import SignalConvolution
from hvcc.generators.ir2c.SignalCPole import SignalCPole
from hvcc.generators.ir2c.SignalDel1 import SignalDel1
from hvcc.generators.ir2c.SignalEnvelope import SignalEnvelope
from hvcc.generators.ir2c.SignalExpr import SignalExpr
from hvcc.generators.ir2c.SignalFaust import SignalFaust, gen_faust
from hvcc.generators.ir2c.SignalLine import SignalLine
from hvcc.generators.ir2c.SignalLorenz import SignalLorenz
from hvcc.generators.ir2c.SignalMath import SignalMath
from hvcc.generators.ir2c.SignalNam import SignalNam
from hvcc.generators.ir2c.SignalPhasor import SignalPhasor
from hvcc.generators.ir2c.SignalRPole import SignalRPole
from hvcc.generators.ir2c.SignalSamphold import SignalSamphold
from hvcc.generators.ir2c.SignalSample import SignalSample
from hvcc.generators.ir2c.SignalSchmitt import SignalSchmitt
from hvcc.generators.ir2c.SignalTabhead import SignalTabhead
from hvcc.generators.ir2c.SignalTabread import SignalTabread
from hvcc.generators.ir2c.SignalTabwrite import SignalTabwrite
from hvcc.generators.ir2c.SignalVar import SignalVar
from hvcc.types.compiler import CompilerMsg, CompilerNotif, CompilerResp, ExternInfo, NotificationEnum
from hvcc.types.IR import IRGraph

from ..HeavyGenException import HeavyGenException


class ir2c:

    __OBJECT_CLASS_DICT: Final[Mapping[str, type]] = MappingProxyType({
        "__delay": ControlDelay,
        "__if": ControlIf,
        "__print": ControlPrint,
        "__random": ControlRandom,
        "__var": ControlVar,
        "__table": HeavyTable,
        "__cast_b": ControlCast,
        "__cast_f": ControlCast,
        "__cast_s": ControlCast,
        "__expr": ControlExpr,
        "__expr~": SignalExpr,
        "__faustgen2~": SignalFaust,
        "__message": ControlMessage,
        "__system": ControlSystem,
        "__receive": ControlReceive,
        "__switchcase": ControlSwitchcase,
        "__conv~f": SignalConvolution,
        "__biquad~f": SignalBiquad,
        "__biquad_k~f": SignalBiquad,
        "__env~f": SignalEnvelope,
        "__line~f": SignalLine,
        "__list": ControlList,
        "__lorenz~f": SignalLorenz,
        "__nam_nano~f": SignalNam,
        "__nam_feather~f": SignalNam,
        "__nam_lite~f": SignalNam,
        "__nam_standard~f": SignalNam,
        "__del1~f": SignalDel1,
        "__tabread~if": SignalTabread,
        "__tabread~f": SignalTabread,
        "__tabreadu~f": SignalTabread,
        "__tabread_stoppable~f": SignalTabread,
        "__tabhead~f": SignalTabhead,
        "__tabwrite~f": SignalTabwrite,
        "__tabwrite_stoppable~f": SignalTabwrite,
        "__phasor~f": SignalPhasor,
        "__phasor_k~f": SignalPhasor,
        "__sample~f": SignalSample,
        "__samphold~f": SignalSamphold,
        "__schmitt~f": SignalSchmitt,
        "__slice": ControlSlice,
        "__send": ControlSend,
        "__tabhead": ControlTabhead,
        "__tabread": ControlTabread,
        "__tabwrite": ControlTabwrite,
        "__pack": ControlPack,
        "__rpole~f": SignalRPole,
        "__cpole~f": SignalCPole
    })

    # the base set of C files necessary for the patch
    __BASE_FILE_SET: Final[frozenset[str]] = frozenset({
        "HeavyContextInterface.hpp",
        "HeavyContext.hpp", "HeavyContext.cpp",
        "HvHeavy.h", "HvHeavyInternal.h", "HvHeavy.cpp",
        "HvUtils.h", "HvUtils.c", "HvMath.h",
        "HvMessageQueue.h", "HvMessageQueue.c",
        "HvMessagePool.h", "HvMessagePool.c",
        "HvTable.h", "HvTable.c",
        "HvMessage.h", "HvMessage.c",
        "HvLightPipe.h", "HvLightPipe.c"
    })

    # object types that are parsed into HeavyLang/HeavyIR, but have no C
    # implementation yet
    __NOT_IMPLEMENTED: Final[frozenset[str]] = frozenset({
    })

    @classmethod
    def filter_hvhash(cls, x: float | str) -> str:
        """ Return the hash string of an object.
        """
        return HeavyObject.get_hash_string(x)

    @classmethod
    def filter_extern(cls, d: dict) -> dict:
        """ Return a dictionary of objects that are externed.
        """
        return {k: v for k, v in d.items() if v.extern}

    @classmethod
    def get_class(cls, obj_type: str) -> type[HeavyObject]:
        if SignalMath.handles_type(obj_type):
            return SignalMath
        elif ControlBinop.handles_type(obj_type):
            return ControlBinop
        elif ControlUnop.handles_type(obj_type):
            return ControlUnop
        elif SignalVar.handles_type(obj_type):
            return SignalVar
        elif obj_type in ir2c.__OBJECT_CLASS_DICT:
            return ir2c.__OBJECT_CLASS_DICT[obj_type]
        else:
            raise HeavyGenException(f"No class found for object type \"{obj_type}\".")

    @classmethod
    def compile(
        cls,
        hv_ir_path: Path,
        static_dir: Path,
        output_dir: Path,
        externs: ExternInfo,
        copyright: str | None = None,
        nodsp: bool | None = False
    ) -> CompilerResp:
        """ Compiles a HeavyIR file into a C.
            Returns a tuple of compile time in seconds, a notification dictionary,
            and a HeavyIR object counter.
        """

        # keep track of the total compile time
        tick = time.time()

        # establish the jinja environment
        env = jinja2.Environment()
        env.filters["hvhash"] = cls.filter_hvhash
        env.filters["extern"] = cls.filter_extern
        env.loader = jinja2.FileSystemLoader(
            Path(Path(__file__).parent, "templates"))

        # read the hv.ir.json file
        with open(hv_ir_path, "r") as f:
            ir = IRGraph(**json.load(f))

        missing = sorted({o.type for o in ir.objects.values()} & ir2c.__NOT_IMPLEMENTED)
        if missing:
            return CompilerResp(
                stage="ir2c",
                in_dir=hv_ir_path.parent,
                in_file=hv_ir_path,
                notifs=CompilerNotif(
                    has_error=True,
                    errors=[CompilerMsg(
                        enum=NotificationEnum.ERROR_GENERIC,
                        message=f"Object type \"{t}\" is not yet implemented in the C generation stage."
                    ) for t in missing]))

        # the project name to be used as a part of file and function names
        name = ir.name.escaped

        # generate the copyright
        copyright = copyright_manager.get_copyright_for_c(copyright)

        #
        # Parse the hv.ir data structure and generate C-language strings.
        #

        # Reset the obj_eval_functions state
        SignalExpr.obj_eval_functions = {}

        # generate set of header files to include
        include_set = {x for o in ir.objects.values() for x in ir2c.get_class(o.type).get_C_header_set()}

        # generate set of files to add to project
        file_set = {x for o in ir.objects.values() for x in ir2c.get_class(o.type).get_C_file_set()}
        file_set.update(ir2c.__BASE_FILE_SET)

        # generate object definition and initialisation list
        init_list: list = []
        free_list = []
        def_list = []
        decl_list = []
        obj_header_lines = []
        obj_impl_lines = []
        class_header_lines = []
        class_impl_lines = []
        gen_header_files: list[tuple[str, str]] = []
        gen_impl_files: list[tuple[str, str]] = []
        faust_ids: set[str] = set()

        for obj_id in ir.init.order:
            o = ir.objects[obj_id]
            obj_class = ir2c.get_class(o.type)
            init_raw = obj_class.get_C_init(o.type, obj_id, o.args)

            for init in init_raw:
                # render name into Expr inits
                init_render = env.from_string(init).render(name=name)
                init_list.append(init_render)

            def_list.extend(obj_class.get_C_def(o.type, obj_id, o.args))
            free_list.extend(obj_class.get_C_free(o.type, obj_id, o.args))

        impl_list = []
        for x in ir.control.sendMessage:
            obj_id = x.id
            o = ir.objects[obj_id]
            obj_class = ir2c.get_class(o.type)
            impl = obj_class.get_C_impl(
                o.type,
                obj_id,
                x.onMessage,
                ir2c.get_class,
                ir.objects,
                o.args)

            impl_render = []
            for imp in impl:
                # Render name into Expr impls
                imp_render = env.from_string(imp).render(name=name)
                impl_render.append(imp_render)

            impl_list.append("\n".join(PrettyfyC.prettyfy_list(impl_render)))
            decl_list.extend(obj_class.get_C_decl(o.type, obj_id, o.args))

        # generate static table data initialisers
        table_data_list: list = []
        for v in ir.tables.values():
            o = ir.objects[v.id]
            obj_class = ir2c.get_class(o.type)
            table_data_list.extend(obj_class.get_table_data_decl(
                o.type,
                v.id,
                o.args))

        # generate the list of functions to process
        process_list: list = []
        process_classes: set[type[HeavyObject]] = set()
        for y in ir.signal.processOrder:
            obj_id = y.id
            o = ir.objects[obj_id]
            obj_cls = ir2c.get_class(o.type)
            process_classes.add(obj_cls)
            process_list.extend(obj_cls.get_C_process(
                y,
                o.type,
                obj_id,
                o.args))

            # Add Expr~ header and impl lines
            obj_header_lines.extend(obj_cls.get_C_obj_header_code(
                o.type, obj_id, o.args
            ))
            obj_impl_lines.extend(obj_cls.get_C_obj_impl_code(
                o.type, obj_id, o.args
            ))

            is_duplicate_faust = (
                # Make sure we build faust headers and impl only once
                o.type == "__faustgen2~" and o.args["faust_id"] in faust_ids
            )

            if not is_duplicate_faust:
                header = obj_cls.get_C_gen_header_code(o.type, obj_id, o.args)
                if header is not None:
                    gen_header_files.append(header)
                    include_set.add(header[0])

                c_impl = obj_cls.get_C_gen_impl_code(o.type, obj_id, o.args)
                if c_impl is not None:
                    gen_impl_files.append(c_impl)

                if o.type == "__faustgen2~":
                    faust_ids.add(o.args["faust_id"])
                    header = gen_faust(o.args)
                    if header is not None:
                        gen_header_files.append(header)

        # Render name into Expr~ impls
        obj_impl_lines = [env.from_string(line).render(name=name) for line in obj_impl_lines]

        # once for each class
        for prc_cls in process_classes:
            class_header_lines.extend(prc_cls.get_C_class_header_code(
                o.type, o.args
            ))
            class_impl_lines.extend(prc_cls.get_C_class_impl_code(
                o.type, o.args
            ))

        #
        # Load the C-language template files and use the parsed strings to fill them in.
        #

        # make the output directory if necessary
        if not output_dir.exists():
            output_dir.mkdir(parents=True)

        # ensure that send_receive dictionary is alphabetised by the receiver key
        send_receive = OrderedDict(sorted([(k, v) for k, v in ir.control.receivers.items()], key=lambda x: x[0]))

        # write HeavyContext.h
        with open(Path(output_dir, f"Heavy_{name}.hpp"), "w") as f:
            f.write(env.get_template("Heavy_NAME.hpp").render(
                name=name,
                include_set=include_set,
                decl_list=decl_list,
                def_list=def_list,
                signal=ir.signal,
                copyright=copyright,
                externs=externs,
                class_header_lines=class_header_lines,
                obj_header_lines=obj_header_lines))

        # write C++ implementation
        with open(Path(output_dir, f"Heavy_{name}.cpp"), "w") as f:
            f.write(env.get_template("Heavy_NAME.cpp").render(
                name=name,
                signal=ir.signal,
                init_list=init_list,
                free_list=free_list,
                impl_list=impl_list,
                send_receive=send_receive,
                send_table=ir.tables,
                process_list=process_list,
                table_data_list=table_data_list,
                copyright=copyright,
                class_impl_lines=class_impl_lines,
                obj_impl_lines=obj_impl_lines,
                nodsp=nodsp))

        # write C API, hv_NAME.h
        with open(Path(output_dir, f"Heavy_{name}.h"), "w") as f:
            f.write(env.get_template("Heavy_NAME.h").render(
                name=name,
                copyright=copyright,
                externs=externs))

        # write extra headers
        for file, head in gen_header_files:
            with open(Path(output_dir, file), "w") as f:
                f.write(head)

        # write extra implementations
        for file, f_impl in gen_impl_files:
            with open(Path(output_dir, file), "w") as f:
                f.write(f_impl)

        # copy static files to output directory
        for f in file_set:
            try:
                shutil.copy2(
                    src=Path(static_dir, str(f)),
                    dst=Path(output_dir, str(f)))
            except OSError:
                Path.mkdir(Path(output_dir, str(f)).parent, parents=True)
                shutil.copy2(
                    src=Path(static_dir, str(f)),
                    dst=Path(output_dir, str(f)))

        # generate HeavyIR object counter
        ir_counter = Counter([obj.type for obj in ir.objects.values()])

        return CompilerResp(
            stage="ir2c",
            in_dir=hv_ir_path.parent,
            in_file=hv_ir_path,
            out_dir=output_dir,
            compile_time=(time.time() - tick),
            obj_counter=ir_counter
        )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="A Heavy.IR to C-language translator.")
    parser.add_argument(
        "hv_ir_path",
        help="The path to the Heavy.IR file to read.")
    parser.add_argument(
        "--static_dir",
        default="./static",
        help="The path to the static C files.")
    parser.add_argument(
        "--output_dir",
        default="./out",
        help="")
    parser.add_argument(
        "--copyright",
        default=None,
        help="A string indicating the owner of the copyright.")
    parser.add_argument("-v", "--verbose", action="count")
    args = parser.parse_args()

    externs = ExternInfo()

    results = ir2c.compile(
        args.hv_ir_path,
        args.static_dir,
        args.output_dir,
        externs,
        args.copyright)

    if args.verbose:
        print("Total ir2c time: {0:.2f}ms".format(results.compile_time * 1000))


if __name__ == "__main__":
    main()
