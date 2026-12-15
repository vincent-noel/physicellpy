"""PhysiBoSS smoke test for built wheels.

cibuildwheel runs this against every wheel it builds (test-command in
pyproject.toml), so each platform's wheel is checked on that platform: it
loads the PhysiBoSS tutorial's TNF model (<intracellular type="maboss">),
steps it, and checks save_multicellds() wrote the Boolean states, which
only happens when the module was compiled with ADDON_PHYSIBOSS.

Usage: python tests/physiboss_wheel_test.py
"""
import csv
import os
import shutil
import sys
import tempfile

import physicellpy as pc

project = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tnf_config = os.path.join(
    project, "PhysiCell-development", "sample_projects_intracellular",
    "boolean", "tutorial", "config", "simple_tnf",
)

# The config's paths (cells.csv, .bnd/.cfg) are relative to ./config/simple_tnf
run_dir = tempfile.mkdtemp(prefix="physiboss_test_")
shutil.copytree(tnf_config, os.path.join(run_dir, "config", "simple_tnf"))
os.makedirs(os.path.join(run_dir, "output"))
os.chdir(run_dir)

pc.initialize("./config/simple_tnf/1_Long_TNF.xml")
pc.setup_tissue()
n_cells = len(pc.all_cells())
assert n_cells > 0, "setup_tissue() placed no cells"

for _ in range(10):
    pc.step()

pc.save_multicellds(os.path.join(pc.config_folder(), "output00000000"))
states = os.path.join(pc.config_folder(), "output00000000_boolean_intracellular.csv")
assert os.path.exists(states), f"{states} not written: built without PhysiBoSS?"

with open(states, newline="") as f:
    rows = list(csv.DictReader(f))
assert rows and set(rows[0]) == {"ID", "state"}, f"unexpected {states} content"
assert len(rows) == len(pc.all_cells()), "one Boolean state per cell expected"

print(f"PhysiBoSS OK: {len(rows)} cells with Boolean states at t={pc.current_time():g}")
os.chdir(project)
shutil.rmtree(run_dir, ignore_errors=True)
sys.exit(0)
