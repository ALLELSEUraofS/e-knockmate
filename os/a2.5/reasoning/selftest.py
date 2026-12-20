"""Run with python3 selftest.py; synthetic fixtures only."""
import pathlib
import subprocess
import sys
import unittest
from semantic_board import locate, step, word
from ladder import QuantumLadder, OZCalculativeEngine
from maev import MAEV
from cognitive_vm import VM
from meaning import Meaning, propose, review
from verification import Finding, evaluate, LAYERS, CHECKS
from dialogue import Check, actspeak
from learning import Ledger

MODULES=("semantic_board","ladder","maev","cognitive_vm","meaning","verification","dialogue","learning")

class Tests(unittest.TestCase):
    def test_modules(self):
        root=pathlib.Path(__file__).resolve().parent
        for name in MODULES:
            with self.subTest(module=name):
                result=subprocess.run([sys.executable,str(root/(name+".py"))],capture_output=True,text=True,timeout=20)
                self.assertEqual(result.returncode,0,result.stdout+result.stderr)

    def test_pipeline(self):
        source=Meaning("synthetic observation","fixture","fixture","object","observe","local","none",("観測",),"observation")
        rewrite=propose(source,"synthetic observation","identity")
        self.assertTrue(review(rewrite,"fixture","equivalent")["approved"])
        start=locate("恐怖")[0]
        end=locate("観測")[0]
        vm=VM()
        vm.register("move","TRANSFORM",tuple,tuple,lambda p:step(p,end[0]-start[0],end[1]-start[1]))
        result,trace=vm.execute(start,["move"])
        self.assertEqual(word(result),"観測")
        engine=OZCalculativeEngine(70)
        score=QuantumLadder.convert(engine.from_ratio(1,2),70,566)
        state=MAEV()
        state.update("fixture","object","M",score=score)
        self.assertEqual(state.readings("fixture","object")[0]["score"],283)
        findings=[Finding(k,"pass","synthetic fixture","test") for k in LAYERS+CHECKS]
        self.assertEqual(evaluate(findings)["overall"],"pass")
        self.assertEqual(actspeak(Check("not_applicable","preserved","clear"))["status"],"ready")
        ledger=Ledger(":memory:")
        try:
            key=ledger.record("synthetic",source.original,[start,result])
            self.assertEqual(ledger.candidates(start),[])
            ledger.review(key,"fixture","pass","synthetic review")
            self.assertEqual(ledger.candidates(start),[(end,1)])
            ledger.review(key,"fixture2","fail","synthetic counterexample")
            self.assertEqual(ledger.candidates(start),[])
        finally:
            ledger.close()

if __name__=="__main__":
    unittest.main(verbosity=2)
