import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parent
ORIGIN = "https://scalewitharyan.com"


class ApexEnquiryTest(unittest.TestCase):
    def test_release_and_preview(self):
        with tempfile.TemporaryDirectory() as tmp:
            for mode in ("live", "preview"):
                out = Path(tmp) / mode
                cmd = [sys.executable, ROOT / "build_release.py", ORIGIN, out]
                subprocess.run(cmd + (["--preview"] if mode == "preview" else []), check=True)
                self.assertFalse((out / "practitioners.html").exists())
                endpoint = out / "enquiry.php"
                self.assertEqual(endpoint.exists(), mode == "live")
                if endpoint.exists():
                    self.assertEqual(endpoint.read_bytes(), (ROOT / "backend/apex-enquiry.php.in").read_bytes())

    def test_contract_without_mail(self):
        source = (ROOT / "backend/apex-enquiry.php.in").read_text()
        checks = """
$s=['REQUEST_METHOD'=>'POST','HTTPS'=>'on','HTTP_HOST'=>'scalewitharyan.com',
    'HTTP_ORIGIN'=>LP_ORIGIN,'CONTENT_TYPE'=>'application/json','REMOTE_ADDR'=>'192.0.2.1'];
$fields=['email'=>'qa@example.test','visitor'=>'QA','audience'=>'founder','problem'=>'Search',
    'offer'=>'SEO','context'=>'Growth','org'=>'QA','notes'=>'Test','company_url'=>''];
$sent=0;
$send=function($to,$subject,$body,$headers) use (&$sent,$fields) {
    $sent++;
    assert($to==='marketing@scalewitharyan.com' && !str_contains($headers,$fields['email']));
    assert(str_contains(base64_decode($body),'Email: qa@example.test'));
    return true;
};
$yes=fn()=>true;
foreach ([['HTTP_ORIGIN','https://www.scalewitharyan.com',403],['HTTP_ORIGIN','',403],
          ['HTTP_HOST','other.scalewitharyan.com',403],['HTTPS','off',403],
          ['REQUEST_METHOD','GET',405],['CONTENT_TYPE','text/plain',415]] as [$k,$v,$code])
    assert(lpSubmit([$k=>$v]+$s,json_encode($fields),$yes,$send)[0]===$code);
foreach ([['visitor'=>''],['email'=>''],['audience'=>'other'],['company_url'=>'bot'],
          ['bcc'=>'other@example.test'],['notes'=>str_repeat('a',321)]] as $bad)
    assert(lpSubmit($s,json_encode($bad+$fields),$yes,$send)[0]===422);
assert(lpSubmit($s,'{',$yes,$send)[0]===400);
assert(lpSubmit($s,json_encode($fields),fn()=>false,$send)[0]===429 && $sent===0);
assert(lpSubmit($s,json_encode($fields),$yes,fn()=>false)===[503,'mail_unavailable']);
foreach (['founder','institution','fresher'] as $group)
    assert(lpSubmit($s,json_encode(['audience'=>$group]+$fields),$yes,$send)===[202,'accepted']);
assert($sent===3);
$dir=__DIR__.'/limits';
for ($i=0;$i<3;$i++) assert(lpReserve($dir,$s['REMOTE_ADDR'],100));
assert(!lpReserve($dir,$s['REMOTE_ADDR'],101));
assert(!str_contains(file_get_contents($dir.'/limits.json'),$s['REMOTE_ADDR']));
echo 'passed';
"""
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "test.php").write_text(source + checks)
            p = subprocess.run([os.getenv("PHP_BIN", "php"), "-d", "zend.assertions=1",
                                "-d", "assert.exception=1", "-d", "disable_functions=mail",
                                "test.php"], cwd=tmp, capture_output=True, text=True)
            self.assertEqual((p.returncode, p.stdout.strip()), (0, "passed"), p.stderr)
