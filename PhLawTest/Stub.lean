import PhLaw.Kernel

/-
Hand-written stand-in for a generated module, in the generated form of the
`lean-text-api` contract. `PhLaw` never imports it.
-/
namespace PhLawTest.stub
open PhLaw

def art12 : Article := article "12" [
  version (date! 1932-01-01) "act3815" "Circumstances which exempt from criminal liability."
    (some (text! "The following are exempt from criminal liability:\n1. An imbecile or an insane person.\n2. A person under nine years of age.")),
  version (date! 2006-05-20) "ra9344" "Circumstances which exempt from criminal liability."
    (some (text! "The following are exempt from criminal liability:\n1. An imbecile or an insane person.\n2. A person fifteen years of age or under."))]

def art266A : Article := article "266-A" [
  version (date! 1997-10-22) "ra8353" "Rape: when and how committed."
    (some (text! "\"Rape\" is committed by a man who shall have carnal knowledge of a woman."))]

/-- Repealed in 1950, kept in the list with no text. -/
def art335 : Article := article "335" [
  version (date! 1932-01-01) "act3815" "Rape." (some (text! "When and how rape is committed.")),
  version (date! 1950-01-01) "ra1" "Rape." none]

register_instrument "stub" [art12, art266A, art335]

def sec19 : Provision := provision "art3.sec19" "" (text! "Excessive fines shall not be imposed, nor cruel, degrading or inhuman punishment inflicted.")

register_instrument "stubone" [sec19]

end PhLawTest.stub
