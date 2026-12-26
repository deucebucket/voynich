import unittest

from tools import check_determinism as C


def rules(src):
    return [r for _, _, r, _ in C.scan_source(src)]


class DeterminismTest(unittest.TestCase):
    def test_det001(self):
        self.assertEqual(rules("x = hash(s) % 2\n"), ["DET001"])
        self.assertEqual(rules("import hashlib\nx = hashlib.sha1(b'a')\ny = obj.hash(1)\n"), [])
        self.assertEqual(rules("class A:\n    def __hash__(self):\n        return 1\n"), [])
        self.assertEqual(rules("def hash(x):\n    return 1\ny = hash(2)\n"), [])

    def test_det002_positive(self):
        self.assertEqual(rules("import random\nrandom.seed(1)\nrandom.shuffle(list({1, 2}))\n"), ["DET002"])
        self.assertEqual(rules(
            "import random\nrng = random.Random(1)\ns = set(a)\nitems = list(s)\nrng.shuffle(items)\n"), ["DET002"])
        self.assertEqual(rules(
            "import random\nrng = random.Random(1)\nfor x in frozenset(a):\n    rng.random()\n"), ["DET002"])
        self.assertEqual(rules(
            "def f(rng, a):\n    s = {x for x in a}\n    return rng.choice(s)\n"), ["DET002"])
        self.assertEqual(rules(
            "def f(rng, a, b):\n    s = set(a) | set(b)\n    return [x for x in s if rng.random() < .5]\n"), ["DET002"])

    def test_det002_negative(self):
        self.assertEqual(rules(
            "import random\nrng = random.Random(1)\nitems = sorted(set(a))\nrng.shuffle(items)\n"), [])
        self.assertEqual(rules(
            "import random\nrng = random.Random(1)\nfor x in sorted(set(a)):\n    rng.random()\n"), [])
        self.assertEqual(rules("s = set(a)\nfor x in s:\n    print(x)\n"), [])   # no RNG in scope
        self.assertEqual(rules("def f(rng, a):\n    s = set(a)\n    return rng.choice(sorted(s))\n"), [])

    def test_det003(self):
        self.assertEqual(rules("import random\nx = random.random()\n"), ["DET003"])
        self.assertEqual(rules("import random\nrandom.seed(3)\nx = random.random()\n"), [])
        self.assertEqual(rules("import random\nr = random.Random()\n"), ["DET003"])
        self.assertEqual(rules("import random\nr = random.Random(5)\n"), [])
        self.assertEqual(rules("import numpy as np\nr = np.random.default_rng()\n"), ["DET003"])
        self.assertEqual(rules("import numpy as np\nr = np.random.default_rng(7)\n"), [])
        self.assertEqual(rules("import numpy as np\nx = np.random.rand(3)\n"), ["DET003"])
        self.assertEqual(rules("import numpy as np\nnp.random.seed(1)\nx = np.random.rand(3)\n"), [])
        self.assertEqual(rules("from numpy.random import default_rng\nr = default_rng()\n"), ["DET003"])

    def test_suppression(self):
        self.assertEqual(rules("x = hash(s)  # det: ok (cache key only)\n"), [])
        self.assertEqual(rules("import random\nx = random.random()  # det: ok (demo)\n"), [])

    def test_position_and_message(self):
        (line, col, rule, msg), = C.scan_source("\n\nx = hash(s)\n")
        self.assertEqual((line, col, rule), (3, 4, "DET001"))
        self.assertIn("fixhash", msg)

    def test_syntax_error_skipped(self):
        self.assertEqual(C.scan_source("def (:\n"), [])

    def test_default_mode_passes_on_current_tree(self):
        found = C.scan()
        self.assertEqual(found, [], "\n" + "\n".join(f"{r}:{i}:{c} {rl}" for r, i, c, rl, _ in found))


if __name__ == "__main__":
    unittest.main()
