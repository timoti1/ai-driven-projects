import os
import shutil
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class JsFormatTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_short_label_removes_model_paths(self):
        script = (
            "import {shortLabel, shortModel, formatWhen, sortCompareKeys} from './perfbench/clients/web/static/js/format.js';\n"
            "import {filterRows, pageWindow, uniqueValues, sortRows} from './perfbench/clients/web/static/js/table.js';"
            "console.log(shortLabel('rdna-10.2-vmm | /mnt/a/Qwen3.8-27B-MTP.gguf'));"
            "console.log(shortModel('/mnt/a/Qwen3.8-27B-MTP.gguf'));"
            "console.log(formatWhen('2026-11-29T14:53:21+03:00'));"
            "const rows=[{test:'b',phase:'p',depth:2,metric:'m'},{test:'a',phase:'p',depth:10,metric:'m'}];"
            "console.log(sortCompareKeys(rows,'depth','asc').map(x=>x.depth).join(','));"
            "console.log(sortCompareKeys(rows,'test','desc').map(x=>x.test).join(','));"
            "console.log(filterRows(rows,{test:new Set(['a'])}).length);"
            "console.log(uniqueValues(rows,{key:'test'}).join(','));"
            "console.log(pageWindow(1,10).join(','));"
            "console.log(sortRows(rows,'depth','desc',[{key:'depth',numeric:true}]).map(x=>x.depth).join(','));"
            "import {orderColumns} from './perfbench/clients/web/static/js/table.js';"
            "const cols=[{key:'a'},{key:'b'},{key:'c'},{key:'d'}];"
            "console.log(orderColumns(cols,['c','a']).map(c=>c.key).join(','));"
            "console.log(orderColumns(cols,[]).map(c=>c.key).join(','));"
            "console.log(orderColumns(cols,['x','d','b','a','c']).map(c=>c.key).join(','));"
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
        self.assertEqual(lines[5], "1")
        self.assertEqual(lines[6], "a,b")
        self.assertEqual(lines[7], "1,2,…,10")
        self.assertEqual(lines[8], "10,2")
        self.assertEqual(lines[9], "c,a,b,d")
        self.assertEqual(lines[10], "a,b,c,d")
        self.assertEqual(lines[11], "d,b,a,c")


if __name__ == "__main__":
    unittest.main()
