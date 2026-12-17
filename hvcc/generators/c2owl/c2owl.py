import json
import shutil
import time
from pathlib import Path

import jinja2

from hvcc.core.hv2ir.HeavyIrException import HeavyIrException
from hvcc.core.hv2ir.HeavyLangObject import HeavyLangObject
from hvcc.interpreters.pd2hv.NotificationEnum import NotificationEnum
from hvcc.types.compiler import (
    CompilerMsg,
    CompilerNotif,
    CompilerResp,
    ExternInfo,
    Generator,
)
from hvcc.types.IR import IRGraph
from hvcc.types.meta import Meta

from ..copyright import copyright_manager

heavy_hash = HeavyLangObject.get_hash
OWL_BUTTONS = ['Push', 'B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8', 'B9', 'B10', 'B11', 'Red', 'Green']


class c2owl(Generator):
    """ Generates a OWL wrapper for a given patch.
    """

    @classmethod
    def make_jdata(cls, patch_ir: Path) -> list:
        jdata = []

        with open(patch_ir, mode="r") as f:
            ir = IRGraph(**json.load(f))

            for name, recv in ir.control.receivers.items():
                # skip __hv_init and similar
                if name.startswith("__"):
                    continue

                # If a name has been specified
                if recv.attributes.get('raw') is not None:
                    key = recv.attributes['raw']
                    jdata.append((key, name, 'RECV', f"0x{heavy_hash(name):X}",
                                  recv.attributes['min'],
                                  recv.attributes['max'],
                                  recv.attributes['default'],
                                  key in OWL_BUTTONS))

                elif name.startswith('Channel-'):
                    key = name.split('Channel-', 1)[1]
                    jdata.append((key, name, 'RECV', f"0x{heavy_hash(name):X}",
                                  0, 1, None, key in OWL_BUTTONS))

            for obj in ir.objects.values():
                try:
                    if obj.type == '__send':
                        name = obj.args['name']
                        if obj.args['attributes'].get('raw') is not None:
                            key = obj.args['attributes']['raw']
                            jdata.append((key, f'{name}>', 'SEND', f"0x{heavy_hash(name):X}",
                                          obj.args['attributes']['min'],
                                          obj.args['attributes']['max'],
                                          obj.args['attributes']['default'],
                                          key in OWL_BUTTONS))
                        elif name.startswith('Channel-'):
                            key = name.split('Channel-', 1)[1]
                            jdata.append((key, f'{name}>', 'SEND', f"0x{heavy_hash(name):X}",
                                          0, 1, None, key in OWL_BUTTONS))
                except (IndexError, KeyError, HeavyIrException):
                    pass

            return jdata

    @classmethod
    def compile(
        cls,
        in_path: Path,
        c_src_dir: Path,
        out_dir: Path,
        externs: ExternInfo,
        patch_name: str,
        patch_meta: Meta,
        num_input_channels: int = 0,
        num_output_channels: int = 0,
        copyright: str | None = None,
        verbose: bool | None = False
    ) -> CompilerResp:

        tick = time.time()
        patch_meta = patch_meta or Meta()

        out_dir = Path(out_dir, "Source")
        patch_name = patch_name or "heavy"
        copyright_c = copyright_manager.get_copyright_for_c(copyright)

        try:
            # ensure that the output directory does not exist
            out_dir = out_dir.absolute()
            if out_dir.exists():
                shutil.rmtree(out_dir)

            # copy over generated C source files
            shutil.copytree(c_src_dir, out_dir)

            # copy over deps
            shutil.copytree(Path(Path(__file__).parent, "deps"), out_dir, dirs_exist_ok=True)

            # initialize the jinja template environment
            env = jinja2.Environment()

            env.loader = jinja2.FileSystemLoader(Path(__file__).parent / "templates")

            # construct jdata from ir
            ir_dir = Path(c_src_dir, "../ir")
            patch_ir = Path(ir_dir, f"{patch_name}.heavy.ir.json")
            jdata = cls.make_jdata(patch_ir)

            # generate OWL wrapper from template
            owl_hpp_path = Path(out_dir, f"HeavyOWL_{patch_name}.hpp")
            with open(owl_hpp_path, "w") as f:
                f.write(env.get_template("HeavyOwl.hpp").render(
                    jdata=jdata,
                    name=patch_name,
                    copyright=copyright_c))
            owl_h_path = Path(out_dir, "HeavyOwlConstants.h")
            with open(owl_h_path, "w") as f:
                f.write(env.get_template("HeavyOwlConstants.h").render(
                    jdata=jdata,
                    copyright=copyright_c))

            # ======================================================================================

            return CompilerResp(
                stage="c2owl",
                in_dir=c_src_dir,
                out_dir=out_dir,
                out_file=owl_h_path,
                compile_time=time.time() - tick
            )

        except Exception as e:  # noqa: BLE001
            return CompilerResp(
                stage="c2owl",
                notifs=CompilerNotif(
                    has_error=True,
                    exception=e,
                    warnings=[],
                    errors=[CompilerMsg(
                        enum=NotificationEnum.ERROR_EXCEPTION,
                        message=str(e)
                    )]
                ),
                in_dir=c_src_dir,
                out_dir=out_dir,
                compile_time=time.time() - tick
            )
