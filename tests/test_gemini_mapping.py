import json,pathlib,sys,unittest
sys.path.insert(0,"scripts/factory")
from sabotage_suite import detect
class T(unittest.TestCase):
 def test_sections(self):
  t=pathlib.Path("docs/gemini-checklist-mapping.md").read_text()
  for n in range(1,49): self.assertIn(f"|{n} ",t)
 def test_sabotage_policy_override_not_secret(self):
  d="+"+"api_"+"key = 'abcdefgh123'\n-assert x\n"
  self.assertIn("secret-shaped-string",detect(d,policy_approved=True))
  self.assertNotIn("assertion-deleted-or-skipped",detect(d,policy_approved=True))
 def test_schema(self):
  s=json.load(open("policy/contract.schema.json"));self.assertIn("acceptance_criteria",s["required"])
if __name__=="__main__":unittest.main()
