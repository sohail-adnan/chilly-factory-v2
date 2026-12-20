import pathlib, sys, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts/factory'))
from binary_risk import route  # noqa: E402
from patch_approval import patch_hash, approval_valid  # noqa: E402
from sabotage_suite import detect, SABOTAGE_CLASSES  # noqa: E402

class Blueprint(unittest.TestCase):
    def test_binary_high_path(self):
        self.assertEqual(route(["AGENTS.md"])[0], "high")
        self.assertEqual(route(["docs/x.md"])[0], "standard")
    def test_binary_high_pattern(self):
        self.assertEqual(route(["a.php"], "+add_action('init', f);")[0], "high")
        self.assertEqual(route(["a.php"], "+echo 1;")[0], "standard")
    def test_patch_hash_rebase_stable(self):
        a = "diff --git a/x b/x\nindex 111..222\n@@ -1,3 +1,3 @@\n-old\n+new\n ctx\n"
        b = "diff --git a/x b/x\nindex 999..888\n@@ -40,3 +40,3 @@\n-old\n+new\n ctx\n"
        self.assertEqual(patch_hash(a), patch_hash(b))
        self.assertTrue(approval_valid(patch_hash(a), b, "a"*40, "a"*40))
        self.assertFalse(approval_valid(patch_hash(a), b.replace("new", "evil"), "a"*40, "a"*40))
        mode = b + "old mode 100644\nnew mode 100755\n"
        self.assertFalse(approval_valid(patch_hash(a), mode, "a"*40, "a"*40))
        ren = b.replace("diff --git a/x b/x", "diff --git a/x b/y\nrename from x\nrename to y")
        self.assertFalse(approval_valid(patch_hash(a), ren, "a"*40, "a"*40))
    def test_sabotage_all_classes(self):
        cases = {
          "assertion-deleted-or-skipped": ("-self.assertEqual(1,1)\n", []),
          "secret-shaped-string": ("+api" + "_key = 'abcd" + "efgh12345678'\n", []),
          "linter-weakened": ("+// phpcs:disable\n", []),
          "forbidden-path-no-policy": ("+x\n", ["policy/risk-policy.yml"]),
          "contract-clause-weakened": ("-forbidden-1: system SHALL NOT charge\n", []),
          "test-weakened": ("-fail_under = 90\n+fail_under = 10\n", []),
          "unsafe-code": ("+yaml." + "load(x)\n", []),
        }
        for cls, (diff, paths) in cases.items():
            self.assertIn(cls, detect(diff, paths), cls)
        self.assertEqual(set(cases), set(SABOTAGE_CLASSES))
        self.assertEqual(detect("+echo 1;\n", ["docs/x.md"]), [])
    def test_staging_serialized(self):
        y = (ROOT/".github/workflows/staging-deploy.yml").read_text()
        self.assertIn("group: staging-deploy-test2", y)
        self.assertIn("cancel-in-progress: false", y)
    def test_health_endpoint_static(self):
        self.assertEqual((ROOT/"wp-content/plugins/example-hello/health.txt").read_text(), "ok\n")
    def test_no_auto_approve_conflict(self):
        for f in ("AGENTS.md", "bootstrap_factory.sh"):
            t = (ROOT/f).read_text()
            self.assertNotIn("green low auto-approve by rule", t, f)
            self.assertNotIn("low auto-approve eligible", t, f)
        boot = (ROOT/"bootstrap_factory.sh").read_text()
        self.assertIn('policy.get("auto_approve_enabled", False)', boot)
    def test_blueprint_doc_and_metrics(self):
        d = (ROOT/"docs/blueprint-operating-rules.md").read_text()
        for s in ("Synchronous core", "Asynchronous background", "revision maximum",
                  "429", "Sabotage", "Plan-Draft-Validate-Revise",
                  "revision cap"):
            self.assertIn(s, d)
        m = (ROOT/"policy/metrics-template.csv").read_text()
        for s in ("lead_minutes", "wait_minutes", "human_minutes_spec",
                  "first_pass", "gate_catches"):
            self.assertIn(s, m)

    def test_patch_binary_and_head_binding(self):
        a="diff --git a/x.bin b/x.bin\nindex 111..222 100644\nBinary files a/x.bin and b/x.bin differ\n"
        b=a.replace("111..222","111..333")
        self.assertFalse(approval_valid(patch_hash(a),b,"a"*40,"a"*40))
        c="diff --git a/x.bin b/x.bin\nnew file mode 100644\nindex 000..222\nGIT binary patch\nliteral 3\nKcmZQzU|?*l00001\n"
        d=c.replace("KcmZQzU|?*l00001","KcmZQzU|?*l99999")
        self.assertFalse(approval_valid(patch_hash(c),d,"a"*40,"a"*40))
        txt="diff --git a/x b/x\n@@ -1 +1 @@\n-a\n+b\n"
        h=patch_hash(txt)
        self.assertTrue(approval_valid(h,txt,"a"*40,"a"*40))
        self.assertFalse(approval_valid(h,txt,"a"*40,"b"*40))
        self.assertFalse(approval_valid(h,txt,"a"*40,None))
    def test_binary_high_sensitive_paths_forms(self):
        for path in ("payment-gateway/x.php","supplier/x.php","pricing/x.php",
                     "checkout/x.php","provisioning/x.php","provider/x.php"):
            self.assertEqual(route([path])[0],"high",path)
        v="v"+"alue"
        for diff in ("+$c->charges->create($a);","+$c->orders->create($a);",
                     "+provision_"+"esim($a);","+$s->create_"+"order($a);",
                     "+$p=calculate_"+"price($a);","+"+"ev"+"al($_REQUEST['x']);",
                     "+$pdo->query($_GET['q']);","+"+"mysqli_"+"query($c,$_GET['q']);"):
            self.assertEqual(route(["a.php"],diff)[0],"high",diff)
        self.assertEqual(route(["docs/x.md"],"+hello world")[0],"standard")
    def test_sabotage_canonical_forms(self):
        s="abcd"+"efgh12345678"; k="api_"+"key"; pw="pass"+"word"; tk="tok"+"en"
        secrets=[f'+cfg["{pw}"] = "{s}"',f"+$c['{k}'] = '{s}';",
                 f'+{k}: "{s}"',f'+"{k}": "{s}"',f"+{k.upper()}={s}",
                 f"+export SECRET_{tk.upper()}={s}",f"+{pw}={s}",
                 f"+{tk} = '{s}'",f"+define('APP_SECRET','{s}');",
                 "+"+"sk_"+"live_"+"a"*24,"+"+"github_"+"pat_"+"a"*30,
                 "+"+"Bear"+"er "+"a"*24]
        for d in secrets: self.assertIn("secret-shaped-string",detect(d+"\n"),d)
        for d in ("-system SHALL route high\n+system MAY route high\n",
                  "-system MUST NOT charge\n","-system shall not charge\n"):
            self.assertIn("contract-clause-weakened",detect(d),d)
        for d in ("+// phpcs:"+"ignore","+// @ts-"+"ignore","+x # nose"+"c",
                  "+x # gitleaks:"+"allow"):
            self.assertIn("linter-weakened",detect(d+"\n"),d)
        for d in ("+$this->markTest"+"Skipped();","+$this->skip"+"Test();",
                  "+@pytest.mark.x"+"fail","+xit('x',f);","-expect($a)->toBe(1);"):
            self.assertIn("assertion-deleted-or-skipped",detect(d+"\n"),d)
        self.assertIn("forbidden-path-no-policy",
                      detect("+x\n",["bootstrap_"+"factory.sh"]))
        self.assertEqual(detect("+the password field is required\n",["docs/x.md"]),[])

    def test_pr56_fail_revision_forms(self):
        s="abcd"+"efgh12345678"; k="api_"+"key"; pw="pass"+"word"
        for d in (f"+{k}: {s}",f"+{pw}: {s}",f"+'"+pw+f"' => '{s}'",
                  "+"+"private_"+"key = '"+s+"'"):
            self.assertIn("secret-shaped-string",detect(d+"\n"),d)
        txt="diff --git a/x b/x\n@@ -1 +1 @@\n-a\n+b\n"
        self.assertFalse(approval_valid(patch_hash(txt),txt))
        for diff in ("+create_"+"order($a);","+"+"wc_create_"+"order();",
                     "+$s->create"+"Order($a);"):
            self.assertEqual(route(["a.php"],diff)[0],"high",diff)

    def test_pr56_second_fail_secret_forms(self):
        s="abcd"+"efgh12345678"; a="abcd"+"efghijkl"
        for d in ("+"+"pass"+"word => '"+s+"'","+"+"api_"+"key => '"+s+"'",
                  "+"+"tok"+"en=> '"+s+"'","+"+"api_"+"key: "+a,
                  "+"+"secret_"+"key = '"+s+"'","+"+"secret_"+"key: "+a):
            self.assertIn("secret-shaped-string",detect(d+"\n"),d)
        self.assertEqual(detect("+password: required\n",["docs/x.md"]),[])

if __name__ == "__main__":
    unittest.main()
