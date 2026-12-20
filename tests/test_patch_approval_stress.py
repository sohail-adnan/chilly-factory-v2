import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]/"scripts"/"factory"))
from patch_approval import patch_hash, approval_valid
HEAD="a"*40
DIFF="""diff --git a/x.php b/x.php
index 1111111..2222222 100644
--- a/x.php
+++ b/x.php
@@ -10,3 +10,3 @@ ctx
 keep
-old
+new
"""
REBASED=DIFF.replace("1111111..2222222","3333333..4444444").replace("@@ -10,3 +10,3 @@","@@ -99,3 +99,3 @@")
class TestPatchApprovalStress(unittest.TestCase):
    def test_identical_patch_hash_survives_rebase_offsets(self):
        self.assertEqual(patch_hash(DIFF), patch_hash(REBASED))
    def test_changed_patch_invalidates_approval(self):
        h=patch_hash(DIFF)
        self.assertTrue(approval_valid(h, DIFF, HEAD, HEAD))
        self.assertFalse(approval_valid(h, DIFF.replace("+new","+evil"), HEAD, HEAD))
    def test_omitted_or_mismatched_head_fails_closed(self):
        h=patch_hash(DIFF)
        self.assertFalse(approval_valid(h, DIFF))
        self.assertFalse(approval_valid(h, DIFF, HEAD, "b"*40))
        self.assertFalse(approval_valid("", DIFF, HEAD, HEAD))
    def test_binary_payload_change_invalidates(self):
        b="diff --git a/x.bin b/x.bin\nGIT binary patch\nliteral 3\nabc\n"
        self.assertNotEqual(patch_hash(b), patch_hash(b.replace("abc","xyz")))
if __name__=="__main__": unittest.main()
