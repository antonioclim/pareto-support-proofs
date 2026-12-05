"""Regression tests for output ownership; worker stubs are not scientific runs."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import importlib.util
import json
import sys
import unittest
from unittest.mock import patch

RUNNER=Path(__file__).resolve().parents[1]/'reproduction/run_ac3.py'
sys.path.insert(0,str(RUNNER.parent))
spec=importlib.util.spec_from_file_location('ac3_ownership_runner',RUNNER)
runner=importlib.util.module_from_spec(spec)
assert spec is not None and spec.loader is not None
spec.loader.exec_module(runner)


def snapshot(root):
    return {str(p.relative_to(root)):{'kind':'file','sha256':sha256(p.read_bytes()).hexdigest()} if p.is_file() else {'kind':'directory'}
            for p in sorted(root.rglob('*'))}


class RunOwnershipTests(unittest.TestCase):
    def test_existing_run_preserves_entire_tree_and_does_not_start_worker(self):
        with TemporaryDirectory() as tmp:
            base=Path(tmp);out=base/'runs/EXISTING';(out/'nested/empty').mkdir(parents=True)
            (out/'fatal_failure.json').write_text('{"previous":"keep"}\n')
            (out/'nested/scientific_payload.json').write_text('{"value":17}\n')
            before=snapshot(base)
            with patch.object(runner,'BASE',base),patch.object(runner,'_run_owned') as worker:
                with self.assertRaises(FileExistsError):runner.run('EXISTING')
                worker.assert_not_called()
            self.assertEqual(before,snapshot(base))

    def test_invalid_run_ids_make_no_paths(self):
        for invalid in ('','..','../outside','a/b','bad name','é'):
            with self.subTest(invalid=invalid),TemporaryDirectory() as tmp:
                base=Path(tmp);(base/'sentinel.txt').write_text('keep\n');before=snapshot(base)
                with patch.object(runner,'BASE',base),patch.object(runner,'_run_owned') as worker:
                    with self.assertRaises(ValueError):runner.run(invalid)
                    worker.assert_not_called()
                self.assertEqual(before,snapshot(base))

    def test_new_owned_directory_retains_its_own_failure(self):
        with TemporaryDirectory() as tmp:
            base=Path(tmp)
            with patch.object(runner,'BASE',base),patch.object(runner,'_run_owned',side_effect=RuntimeError('controlled worker failure')):
                with self.assertRaisesRegex(RuntimeError,'controlled worker failure'):runner.run('OWNED_FAILURE')
            failure=json.loads((base/'runs/OWNED_FAILURE/fatal_failure.json').read_text())
            self.assertEqual(failure['type'],'RuntimeError')
            self.assertEqual(failure['message'],'controlled worker failure')

    def test_new_owned_directory_can_complete(self):
        with TemporaryDirectory() as tmp:
            base=Path(tmp)
            def worker(run_id,out):
                (out/'ownership_sentinel.txt').write_text(run_id+'\n')
                return 0
            with patch.object(runner,'BASE',base),patch.object(runner,'_run_owned',side_effect=worker):
                self.assertEqual(runner.run('OWNED_SUCCESS'),0)
            self.assertEqual((base/'runs/OWNED_SUCCESS/ownership_sentinel.txt').read_text(),'OWNED_SUCCESS\n')
            self.assertFalse((base/'runs/OWNED_SUCCESS/fatal_failure.json').exists())


if __name__=='__main__':unittest.main()
