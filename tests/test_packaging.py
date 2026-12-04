"""The wheel ships its own configs, so `pip install` works outside a checkout."""

import os
import tempfile
import unittest

from .support import ROOT, SRC  # noqa: F401

from privacy_gateway_testgen import cli  # noqa: E402
from privacy_gateway_testgen.config import load_config  # noqa: E402
from privacy_gateway_testgen.v2.config import load_v2_config  # noqa: E402

CONFIGS = (
    "configs/default.json",
    "configs/policy.default.json",
    "configs/v2/default.json",
    "configs/v2/profiles.json",
)


class PackagingTests(unittest.TestCase):
    def test_packaged_configs_are_identical_to_the_checkout(self):
        for relative in CONFIGS:
            with self.subTest(relative=relative):
                checkout = ROOT / relative
                packaged = ROOT / "src" / "privacy_gateway_testgen" / relative
                self.assertTrue(packaged.is_file(), packaged)
                self.assertEqual(checkout.read_bytes(), packaged.read_bytes())

    def test_packaged_configs_load_without_the_checkout(self):
        package_configs = ROOT / "src" / "privacy_gateway_testgen" / "configs"
        config = load_config(str(package_configs / "default.json"))
        self.assertTrue(os.path.isabs(config["_resolved_policy_file"]))
        self.assertTrue(os.path.exists(config["_resolved_policy_file"]))

        v2_config = load_v2_config(str(package_configs / "v2" / "default.json"))
        self.assertTrue(os.path.exists(v2_config["_resolved_policy_file"]))

    def test_defaults_resolve_to_the_package_outside_a_checkout(self):
        original = os.getcwd()
        with tempfile.TemporaryDirectory() as directory:
            os.chdir(directory)
            try:
                for relative in CONFIGS:
                    with self.subTest(relative=relative):
                        self.assertTrue(os.path.isfile(cli._default_config(relative)))
            finally:
                os.chdir(original)
