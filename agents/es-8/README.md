# Boss ES-8 patches

This agent reads the Boss ES-8's patches from an ES-8 Editor export and lists them. For each
patch it shows the name, the loops on at load, the output and the signal chain, including
splits. It is read-only: it never talks to the unit and never writes a file.

This is a first pass (2026-12-04). The chain decoding matched the Editor on patch 02.3. What the
split brackets mean in detail (separate outputs or a mix) is inferred, not yet checked.

| File | What |
|---|---|
| [es8.py](es8.py) | The tool: list every used patch, one bank (`--bank 2`) or one patch decoded with its raw fields (`--show 02.3`). Usage in its docstring |

To get an export, Tim clicks **Librarian → EXPORT** in the ES-8 Editor. The Editor reads the
unit and saves a `.bel` file. `es8.py` reads the newest `.bel` in `~/Downloads` by default. The
file format, the patch naming code and the bank plan are in the
[ES-8 setup](../../data/user-notes/boss-es-8.md).
