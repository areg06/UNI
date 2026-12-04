"""Generate Aren's checklist using row 2 of the assignment table."""
from pathlib import Path
import sys

import calc
import model


SOURCE = Path(__file__).resolve().parent
# Reuse the renderer and the geometric solver. All input values come from
# the model and calculation modules imported from this variant above.
sys.path.append(str(SOURCE.parents[1] / "Variant1" / "source"))
from flywheel import build
from handznum import write_checklist


def main():
    rows = [
        dict(j=j, I=moment["I"], Imm=moment["Imm"], DEmm=calc.DE[j],
             DEjoule=calc.DE[j] * calc.MU_A)
        for j, moment in enumerate(calc.IP)
    ]
    delta = 0.05  # Assignment sheet, note 4; common to all rows.
    result = build(rows, calc.MU_I, calc.MU_A, calc.W1, delta, model._pchip_slopes)
    notes = {
        "papers": (
            f"Առաջադրանք 2, աղյուսակի 2-րդ տող․ L₁ = {model.DATA['L1']} մմ, "
            f"L₂ = {model.DATA['L2']} մմ, սողնակի ընթացքը՝ {model.DATA['HF']} մմ, "
            f"կռունկի պտտման հաճախությունը՝ {model.DATA['n1']} պտ/րոպե։"
        ),
        "sheet-four": (
            "Կայքի 4-րդ թերթում կան Iₚ(φ) և ΔT(φ) գրաֆիկները։ "
            "Դրանցով քո օրինակի վրա կառուցիր փակ կորը, տար երկու շոշափողները և չափիր ab-ն։ "
            "Ստորև բերված թվերը հաշվված են 2-րդ տարբերակի համար։"
        ),
    }
    write_checklist(SOURCE.parent / "handznum.html", model, calc, result, [
        ("TMM_Variant2.html#tables", "Ստուգել արժեքներն աղյուսակներով"),
        ("bacatrutyun.html", "Վերանայել կառուցումները"),
    ], notes)


if __name__ == "__main__":
    main()
