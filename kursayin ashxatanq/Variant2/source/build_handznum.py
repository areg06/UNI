"""Generate Aren's checklist using row 2 of the assignment table."""
from pathlib import Path
import sys

import calc
import model


SOURCE = Path(__file__).resolve().parent
# Both variants use the same checklist renderer.
sys.path.append(str(SOURCE.parents[1] / "Variant1" / "source"))
from handznum import write_checklist


def main():
    notes = {
        "papers": (
            f"Առաջադրանք 2, աղյուսակի 2-րդ տող․ L₁ = {model.DATA['L1']} մմ, "
            f"L₂ = {model.DATA['L2']} մմ, սողնակի ընթացքը՝ {model.DATA['HF']} մմ, "
            f"կռունկի պտտման հաճախությունը՝ {model.DATA['n1']} պտ/րոպե։"
        ),
        "sheet-four": (
            "4-րդ թերթում ընտրիր որևէ դիրք և երկու ելակետային գրաֆիկներով գտիր այն փակ կորի վրա։ "
            "Հետո ուղղաձիգ առանցքի վրա չափիր շոշափողների a և b հատումների հեռավորությունը։"
        ),
    }
    write_checklist(SOURCE.parent / "handznum.html", model, calc, calc.FLYWHEEL, [
        ("TMM_Variant2.html#tables", "Ստուգել արժեքներն աղյուսակներով"),
        ("bacatrutyun.pdf", "Տպել հաշվեբացատրագիրը"),
    ], notes)


if __name__ == "__main__":
    main()
