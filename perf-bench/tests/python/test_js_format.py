import os
import shutil
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class JsFormatTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_short_label_removes_model_paths(self):
        script = (
            "import {shortLabel, shortModel, formatWhen, sortCompareKeys} from './perfbench/clients/web/static/js/format.js';"
            "console.log(shortLabel('rdna-10.2-vmm | /mnt/a/Qwen3.8-27B-MTP.gguf'));"
            "console.log(shortModel('/mnt/a/Qwen3.8-27B-MTP.gguf'));"
            "console.log(formatWhen('2026-11-29T14:53:21+03:00'));"
            "const rows=[{test:'b',phase:'p',depth:2,metric:'m'},{test:'a',phase:'p',depth:10,metric:'m'}];"
            "console.log(sortCompareKeys(rows,'depth','asc').map(x=>x.depth).join(','));"
            "console.log(sortCompareKeys(rows,'test','desc').map(x=>x.test).join(','));"
        )
        p = subprocess.run(["node", "--input-type=module", "-e", script],
                           cwd=ROOT, capture_output=True, text=True, timeout=30)
        self.assertEqual(p.returncode, 0, p.stderr)
        lines = p.stdout.strip().splitlines()
        self.assertEqual(lines[0], "rdna-10.2-vmm · Qwen3.8-27B-MTP")
        self.assertEqual(lines[1], "Qwen3.8-27B-MTP")
        self.assertEqual(lines[2], "2026-11-29 14:53:21")
        self.assertEqual(lines[3], "2,10")
        self.assertEqual(lines[4], "b,a")


if __name__ == "__main__":
    unittest.main()
