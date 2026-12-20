import json,pathlib,re,sys,unittest
sys.path.insert(0,"scripts/factory")
from sabotage_suite import detect,FORBIDDEN_PATHS
class T(unittest.TestCase):
 def test_sections(self):
  rows=re.findall(r"^\|(\d+) [^|]+\|([^|]+)\|([^|]+)\|",pathlib.Path("docs/gemini-checklist-mapping.md").read_text(),re.M)
  self.assertEqual([int(r[0]) for r in rows],list(range(1,49)))
  for _,s,e in rows:
   self.assertTrue(any(k in s for k in ("implemented","partial","missing","conflict","superseded","n-a","documented")),s)
   self.assertTrue(e.strip())
 def test_sabotage_override_not_secret(self):
  d="+"+"api_"+"key = 'abcdefgh123'\n-assert x\n"
  self.assertIn("secret-shaped-string",detect(d,policy_approved=True))
  self.assertIn("scripts/factory/",FORBIDDEN_PATHS)
  self.assertIn("forbidden-path-no-policy",detect("",["scripts/factory/sabotage_suite.py"]))
 def test_schema_template(self):
  s=json.load(open("policy/contract.schema.json"));t=pathlib.Path("templates/contract/task.contract.yaml").read_text()
  for k in s["required"]: self.assertIn(k+":",t)
  self.assertNotIn("acceptance_criteria: []",t);self.assertNotIn("verification: []",t)
if __name__=="__main__":unittest.main()
